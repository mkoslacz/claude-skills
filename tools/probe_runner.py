#!/usr/bin/env python3
"""Validate a revert-probe spec against the working tree, then measure it.

A revert probe is the admissible form of an expected effect whose observable is
existence rather than a quantity (`references/review-lifecycle.md`, `## Expected
effects`): delete the fix, confirm the named test fails. The specification is
written by whoever implements a card and executed by whoever integrates the
round, so the payload travels between two agents as text and nothing checked it
against the artifact before it ran.

The measured cost of that gap, from one round of eighteen probes: two specs were
not executable as written — one carried a trailing prose paragraph inside its
payload, one named code and test methods its author had since revised — and four
more were reported unexecutable by a hand-written driver rather than by the
invariant under test. Worse, one probe was *vacuous*: its "new" text was
byte-identical to the text already in the file, so it was green before the fix
and green after, exercising neither rule. It was caught by an adversarial audit,
not by execution, because a probe that changes nothing cannot fail.

So this runner refuses first and measures second. Every refusal below names the
code it emits, and `tests/test_probe_runner.py` compares that list against the
codes the module actually emits, in both directions — because the containment
rule in the next bullet was declared in exactly this docstring and implemented
nowhere for two rounds (`docs/audits/code-review-report-v11.md#CR-08`), and prose
is not a guard:

* the target must exist and be a regular file (`target-missing:`), and must
  resolve to a path under the root (`target-outside-root:`);
* `payload_old` must be present in it **verbatim and exactly once**
  (`payload-absent:`, `payload-ambiguous:`);
* the mutation must change the file's bytes — `payload_new == payload_old`, and
  any payload whose application leaves the file byte-identical, is refused as
  inert (`payload-inert:`), which is the vacuous-probe case above;
* every predicted test name must resolve to a test defined in the repository
  (`predicted-test-unknown:`);
* a probe predicting *no* reddened test must declare itself a green control and
  say what it demonstrates (`undeclared-green-prediction:`).

That last pair is the distinction the card asks for. "Changed nothing the
assertion reads" and "expected to stay green" both end in a green run, so
execution can never separate them. The runner separates them before execution
instead: an inert payload is refused outright, and a legitimately green probe
must say so in its spec. A green result then means the file really did change
and the assertion really did not move — evidence rather than an absence.

Containment is checked on the **resolved** path, on both sides, because the
check has to see what the filesystem will see: a `../` segment, an absolute
`target_path` (which throws the root away entirely), and a symlink anywhere
along the way — at the leaf or at a parent directory — all reach outside a root
that reads as containing them. Resolving the root too is what keeps a
legitimately symlinked or relative root from reading as an escape. This is a
cross-agent trust boundary, not a typo check: the spec is authored by whoever
implements a card and executed by whoever integrates the round.

The `command` of that same spec object crosses that boundary too, and for two
rounds it crossed unchecked: it was handed verbatim to `sh -c` in the root, so
everything the containment rule bought was void one field to the right.
Measured: `echo owned > <tmp>/escaped.txt ; echo ran` returned no refusal and
wrote a file the snapshot/restore does not cover, outside the root
(`docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-06`).
So a command no longer reaches a shell. It is lexed the way a shell lexes —
quoting respected, so `-c "import x; x.y()"` stays one argument — and then
started from that argument list. Two things are refused rather than silently
demoted to literal arguments (`command-refused:`): an unquoted shell operator,
because `> file` as an argument does not do what it reads like; and a first word
that is not one of the test runners a probe legitimately starts, because `rm -rf
~` needs no metacharacter at all and argv alone would still run it.

`&&` is the single named exception, and it is sequencing rather than a shell:
the runner executes each `&&`-separated argument list in turn and stops at the
first non-zero exit. Its measurement is in the tree —
`tests/test_managed_probe_entrypoint_contract.py` drives two live specs that
chain a `-c` write to the checkout and the suite that reads it, and
`reported_test_count` has summed the `Ran N tests` lines of a chained command
since the day it was written. No redirection, pipeline, expansion, substitution
or second statement survives, so the exception costs one operator with no I/O of
its own rather than the whole surface.

Execution refuses after validation too, and those refusals carry codes as well:
a command that may not be started at all (`command-refused:`), one that will not
start (`command-unrunnable:`), one that outlives the bound
(`command-timeout:`), a mutation that cannot be written (`mutation-failed:`), a
payload inert in the bytes on disk rather than in the decoded text
(`payload-inert:` again), and a run that started but never executed the suite —
before the mutation (`baseline-uncollected:`) or under it
(`probed-uncollected:`).

Grouping is a closed explicit route: only top-level
``grouping_route: "candidate-grouped-v3"`` together with a valid
``evidence_plan`` selects grouped execution. An omitted route, including an
otherwise valid legacy plan, remains full-singleton. A statically invalid plan
with valid ordinary probes is selected as full-singleton *before* any checkout
is allocated; malformed or unknown routes are refused. The plan records raw
``raw_assertion_count``, ordered ``selected_assertions``, one or two leading
``pilot_group_ids``, and ordered ``groups``. Each group names one ``probe_id``,
an optional ``pilot_compile_safety`` rationale (required for a pilot), and
``members`` whose ``assertion_id`` and ``predicted_reddened_tests`` directly
union exactly to the Probe prediction. Grouped predictions are full unittest
IDs (``module.Class.test_method``); observations retain those IDs instead of
collapsing them to a lossy method name. Member red sets are batch-wide disjoint
after test-name normalization. Before execution, each group declares a
``command_group_id``, ``planned_baseline_source`` (``measured`` or
``inherited``), ``planned_mutation_actions`` (exactly one), and
``planned_total_actions``; the plan declares their aggregate
``planned_total_actions``. These values are checked against consecutive exact
command+target identity before the first action. A grouped observation that
cannot discriminate every member reports ``group-discrimination-mismatch:``. Any non-match reports
``grouped-fail-stop:`` and every remaining Probe gets a
``grouped-run-skipped:`` row; the same run never executes a singleton fallback.

That last pair is the difference between a result and the absence of one. A set
difference is evidence only when both runs actually executed the suite; when
neither did, the two collapses cancel and the probe reads `mismatch` on a
measurement that never happened. Collection is therefore *proven* rather than
assumed: a run is collected only when its output carries `unittest`'s own
completion line accounting for at least one test the loader did not substitute,
and every other output — including one with nothing in it at all — is
uncollected. Deriving the rule from the round that produced it gave the opposite
default: the two shapes that round happened to print were refused, while a
misspelled interpreter, a shell syntax error, a command killed by a signal and a
runner that is not `unittest` printed no completion line at all and read as
success. Measured: five probes of one round ran against a `python3` lacking a
newly added runtime dependency, so every run reported one synthetic import
failure, `ran=1`, and an empty difference — five mismatches that were not
results. The refusal covers the mutated run too, not only the baseline: a
mutation that breaks the import collapses that side alone, and the difference
then names the collapse instead of the assertion.

A mutation can also shrink what it collects without ever printing a collapse
marker — a deleted test method or a narrowed discovery pattern lowers `Ran N
tests` on its own, so both runs clear `uncollected_reason` and an empty
difference used to read as a passing `green-control`. So the probed count is
compared against the baseline's rather than read alone, and a drop between them
is refused (`collection-shrunk:`), because the loss can hide the very failure
the probe exists to surface.

Proportion is the other half of that same rule, and the direction the derivation
error runs in when it is reversed: `unittest discover` over a tree with one
unimportable module among many announces that collapse and still executes every
other test. So the loader's stand-in is counted and compared against the count
the run itself reported rather than merely looked for — a collapse that does not
account for the run is not a collapse, and refusing one discards a measurement
that was taken.

Nothing here outlives the run. The spec is an input file the caller supplies and
the results go to stdout; no archive, registry, or run history is written. The
tree is restored from a snapshot of the **working tree** taken immediately before
the mutation, never from `HEAD`, because the round under measurement is
uncommitted while its probes run, and the restore is verified byte for byte.

That restore is the runner's whole safety property, and it has to survive every
way a run can end, not just the ordinary one: the invariant is that the runner
never leaves the working tree in a state it created. So the mutation window is
closed on three paths that share one idempotent restore — normal completion, an
exception, and a signal. The mutation itself is written through a temporary file
and `os.replace`, so the target is never observed truncated; the command runs
under `COMMAND_TIMEOUT_SECONDS` and one that exceeds it is killed and the probe
`refused` rather than left holding the tree; and SIGTERM or SIGINT during the
window kills the command **first**, drops any temporary that write left in
flight, restores the snapshot, and only then re-raises, because a command that
writes to the target itself must not be alive to overwrite the restore. Before
the fix that added those three, a wedged command plus a `kill -TERM` left the
target permanently empty, and since the snapshot is of the working tree on an
uncommitted round, `git checkout` was not a recovery.

A *second* signal arriving inside that close is its own member of the class, not
a variation on the first: it used to find the window already flagged closed,
restore the default disposition and kill the process while the restore was still
in flight, which is the same permanent destruction one signal deeper. So the
window carries two flags — closing and closed — and a signal that lands between
them is recorded and delivered by the frame it interrupted, after the tree is
back the way it was found.

No probe may end the run by raising, either. Each one is measured inside a
wrapper that turns an escaping exception into a verdict (`probe-raised:`), so the
results table is printed however the run ends — the measured failure was a
`PermissionError` out of a restore, which discarded every already-measured
result before `report` ran and named no file
(`docs/audits/code-review-report-v11.md#CR-10`). The wrapper then compares the
target against the bytes the runner found: if they match, the tree survived and
the run continues; if they do not, the verdict is `restore-failed`, the reason
names the path left mutated (`tree-left-mutated:`), and every remaining probe is
reported `abandoned` (`run-abandoned:`) rather than measured — a measurement
taken against a tree the runner changed is not a measurement of the round.

Reddened tests are reported as a set *difference* against a baseline run of the
same command, so a tree carrying known failures reports what this probe broke
rather than a raw total, and a scoped command (one module rather than the suite)
is measured against its own baseline.

Consecutive probes in one spec that share a command **and** a target reuse
that baseline instead of re-measuring it: a batch of N such probes costs
N + 1 runs of the command rather than 2N, because the second and later
baselines are provably the same question asked again — the command has not
changed, the target has not changed, and the probe immediately before this
one had its own restore independently verified byte-for-byte, so the tree is
back exactly where that baseline found it. Any one of those three failing —
a different command, a different target, or a restore this runner did not
itself confirm — forces a fresh baseline rather than trusting the carried
one. Every result names which happened in `baseline_source`
(`"measured"` or `"inherited"`), printed in the table `report` prints, so a
reused baseline is never invisible in the evidence it helps produce
(`docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`).

Spec format — JSON, one object with a `probes` list:

    {"probes": [{
        "probe_id": "PROBE-1",
        "card": "IMPL-3",
        "target_path": "references/finding_guard.py",
        "payload_old": "    if x:\\n        return 1\\n",
        "payload_new": "",
        "command": "python3 -m unittest tests.test_finding_guard",
        "predicted_reddened_tests": ["test_something"]
    }]}

`payload_new: ""` deletes the payload. `card` is optional provenance. A probe
predicting an empty set adds `"green_control": "<what it demonstrates>"`.

Usage:

    python3 tools/probe_runner.py --spec probes.json [--root .] [--validate-only]
                                 [--timeout 900]

Exit code 0 only when every probe was executable and matched its prediction.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import contextlib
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
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath
from types import FrameType
from typing import Any, NoReturn

REQUIRED_FIELDS = (
    "probe_id",
    "target_path",
    "payload_old",
    "payload_new",
    "command",
    "predicted_reddened_tests",
)
FULL_SINGLETON_ROUTE = "full-singleton"
"""The retained no-grouping route and the default when no route is supplied."""

CANDIDATE_GROUPED_ROUTE = "candidate-grouped-v3"
"""The only explicit V3 grouping arm; it is not a global default selector."""

GROUPING_SELECTION_SCHEMA_VERSION = 1
GROUPED_PROBE_EVIDENCE_ADAPTER = "grouped-probe-managed-fixture-v3"
"""Closed semantic reader for the deterministic D2 grouped-probe fixture."""

GROUPED_PROBE_PROJECTION_SCHEMA = "grouped-managed-probe-projection-v3"
GROUPED_PROBE_FIXTURE_ID = "default-optimization-admission-v3/grouped"
GROUPED_PROBE_FIXTURE_RELATIVE_ROOT = (
    "tests/fixtures/default-optimization-admission-v3/grouped"
)
GROUPED_PROBE_TARGET_PATH = f"{GROUPED_PROBE_FIXTURE_RELATIVE_ROOT}/target.txt"
GROUPED_PROBE_SUITE_PATH = f"{GROUPED_PROBE_FIXTURE_RELATIVE_ROOT}/grouped_suite.py"
GROUPED_PROBE_CONTROL_SPEC_PATH = f"{GROUPED_PROBE_FIXTURE_RELATIVE_ROOT}/control.json"
GROUPED_PROBE_CANDIDATE_SPEC_PATH = (
    f"{GROUPED_PROBE_FIXTURE_RELATIVE_ROOT}/candidate.json"
)
GROUPED_PROBE_SEED_MANIFEST_PATH = (
    "tests/fixtures/default-optimization-admission-v3/seeds/grouped.json"
)
"""The one checked-in seed descriptor for the managed grouped-probe fixture."""

GROUPED_PROBE_SEED_SCHEMA = "optimization-shadow-seed-v3"
GROUPED_PROBE_FIXTURE_DESCRIPTOR_SCHEMA = "grouped-probe-fixture-descriptor-v3"
GROUPED_PROBE_FIXTURE_BINDING_SCHEMA = "grouped-probe-fixture-binding-v3"
GROUPED_PROBE_TRUST_BOUNDARY = "prospective-b0-report-head"
"""Authority that this local fixture reader deliberately does not possess.

The reader can prove a temporary checkout is a byte-exact instance of the
closed fixture.  It cannot itself prove that its commit is the B0 report head
accepted by an independent verifier, so it never upgrades that local proof to
an admission decision.
"""

GROUPED_PROBE_FIXTURE_STATIC_PATHS = (
    GROUPED_PROBE_CONTROL_SPEC_PATH,
    GROUPED_PROBE_CANDIDATE_SPEC_PATH,
    GROUPED_PROBE_SUITE_PATH,
)
_GIT_OBJECT_SHA = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_GROUPED_PROBE_EXPECTED_ASSERTIONS = (
    ("assert-alpha", ("fake.Grouped.test_alpha",)),
    ("assert-beta", ("fake.Grouped.test_beta",)),
    ("assert-gamma", ("fake.Grouped.test_gamma",)),
)
GROUPED_PROBE_BASE_TARGET_BYTES = b"ALPHA\nBETA\nGAMMA\n"
_GROUPED_PROBE_EXPECTED_RAN = "3"
_MAX_GROUPED_FIXTURE_FILE_BYTES = 128 * 1024
# These values are intentionally code-owned rather than recomputed from a
# caller-selected root.  A fixture edit is a protocol edit: it must update this
# descriptor in the same reviewed change as the new frozen fixture bytes.
_GROUPED_PROBE_CANONICAL_FILE_SHA256 = {
    GROUPED_PROBE_TARGET_PATH: "b4b1a7d3857b4ff81d5c42b52628560bdb5bd37aee65c98bfe06906fb71a14fa",
    GROUPED_PROBE_CONTROL_SPEC_PATH: "71cd6a75bdcf1699ff77b400efb849724ebd0ab1d3be9069bdda541d0f01e7ac",
    GROUPED_PROBE_CANDIDATE_SPEC_PATH: "ecd9bae614399ecf0521ecd9230fdd8beade54c99723dd9173177dd95fa4382f",
    GROUPED_PROBE_SUITE_PATH: "12714867c12171e643977745f83793463664bcecc143656ba24fce712a1bcc43",
}
_GROUPED_PROBE_CANONICAL_SEED_SHA256 = (
    "7afd8cf75974fe8d346dce0948d2b6aa90f9ae2c48c3568dd396ef6f0ea5bc89"
)
_GROUPED_PROBE_CANONICAL_STAGED_TARGET_SHA256 = (
    "0a1e0ede21f0cf96ff64fe1fbf0e8d463321cc4f2703919c3a7a3a8ce841811c"
)
# Two fields are legitimately empty and must not read as missing: `payload_new`
# is empty whenever the probe deletes its payload, and an empty prediction is how
# a declared green control says it expects nothing to redden.
NON_EMPTY_FIELDS = ("probe_id", "target_path", "payload_old", "command")
FAILING_TEST = re.compile(r"^(?:FAIL|ERROR):\s+(\S+)(?:\s+\(([\w.]+)\))?")
CANONICAL_TEST_ID = re.compile(r"^(?:[A-Za-z_]\w*\.){2,}test_\w+$")
TEST_DEFINITION = re.compile(r"^\s*def (test_\w+)\s*\(")
RAN_TESTS = re.compile(r"^Ran (\d+) tests?", re.MULTILINE)
# The loader's stand-in for a module it could not import. Anchored to the report
# line rather than searched loose, so a test whose own output mentions the class
# does not read as a collapse of the run that printed it — and counted rather
# than merely found, because one stand-in among hundreds of real tests is not a
# collapsed run.
COLLECTION_FAILURE = re.compile(
    r"^(?:FAIL|ERROR):\s+\S+\s+\(unittest\.loader\._FailedTest", re.MULTILINE
)

COMMAND_PUNCTUATION = "();<>|&"
"""The characters `shlex` lexes as shell operators rather than as word text.

`shlex`'s own default for `punctuation_chars=True`, named here so the rule below
reads against a constant rather than against a `True` whose meaning lives in
another library's documentation. Quoting still wins: `-c "a; b"` is one
argument, and only an *unquoted* operator becomes a token of its own.
"""

COMMAND_SEPARATOR = "&&"
"""The one shell operator a probe command may carry — see the module docstring."""

ALLOWED_COMMAND_NAMES = frozenset({"python", "node", "npm", "npx", "pytest"})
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
    """A pure, pre-allocation route choice bound to the exact spec bytes.

    The caller can compare this compact echo with the child JSON without trusting
    a top-level `evidence_plan` key or a worker's interpretation of it.  The
    digest intentionally covers only the stable selection fields: it is not a
    lifecycle receipt and it never persists outside the emitted evidence.
    """

    requested_route: str | None
    selected_route: str
    reason: str
    input_sha256: str
    evidence_plan_sha256: str | None

    def as_dict(self) -> dict[str, Any]:
        payload = {
            "schema_version": GROUPING_SELECTION_SCHEMA_VERSION,
            "requested_route": self.requested_route,
            "selected_route": self.selected_route,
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


@dataclass
class Spec:
    probes: list[Probe] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    evidence_plan: EvidencePlan | None = None
    plan_errors: list[str] = field(default_factory=list)
    grouping_route: str | None = None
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
        return not self.spec.errors and all(
            result.verdict in accepted for result in self.results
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
    previous_key: tuple[str, str] | None = None
    previous_command_group = ""
    command_groups_seen: set[str] = set()
    computed_total_actions = 0
    for group in groups:
        probe = probe_by_id.get(group.probe_id)
        if probe is None:
            previous_key = None
            previous_command_group = ""
            continue
        key = (probe.command, probe.target_path)
        expected_source = "inherited" if key == previous_key else "measured"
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
        previous_key = key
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

    if spec.errors:
        selection = GroupingSelection(
            requested_route=spec.grouping_route,
            selected_route="refused",
            reason="invalid-or-unknown-grouping-route-or-probe",
            input_sha256=input_sha256,
            evidence_plan_sha256=evidence_plan_sha256,
        )
    elif spec.grouping_requested:
        selection = GroupingSelection(
            requested_route=CANDIDATE_GROUPED_ROUTE,
            selected_route=CANDIDATE_GROUPED_ROUTE,
            reason="valid-attributable-evidence-plan",
            input_sha256=input_sha256,
            evidence_plan_sha256=evidence_plan_sha256,
        )
    elif spec.grouping_route == CANDIDATE_GROUPED_ROUTE:
        selection = GroupingSelection(
            requested_route=CANDIDATE_GROUPED_ROUTE,
            selected_route=FULL_SINGLETON_ROUTE,
            reason="candidate-plan-invalid-before-allocation",
            input_sha256=input_sha256,
            evidence_plan_sha256=evidence_plan_sha256,
        )
    else:
        selection = GroupingSelection(
            requested_route=None,
            selected_route=FULL_SINGLETON_ROUTE,
            reason="default-route-omitted",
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
    route_raw = raw.get("grouping_route")
    if "grouping_route" not in raw:
        spec.grouping_route = None
    elif isinstance(route_raw, str):
        spec.grouping_route = route_raw
        if route_raw != CANDIDATE_GROUPED_ROUTE:
            spec.errors.append(
                f"{source}: grouping_route must be exactly "
                f"{CANDIDATE_GROUPED_ROUTE!r} when supplied"
            )
    else:
        spec.errors.append(
            f"{source}: grouping_route must be exactly "
            f"{CANDIDATE_GROUPED_ROUTE!r} when supplied"
        )
    candidate_requested = spec.grouping_route == CANDIDATE_GROUPED_ROUTE
    candidate_plan_errors: list[str] = []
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
        if candidate_requested:
            string_fields = (
                "probe_id",
                "target_path",
                "payload_old",
                "payload_new",
                "command",
            )
            if any(not isinstance(item[name], str) for name in string_fields):
                candidate_plan_errors.append(
                    f"probe {index}: grouped Probe identity, target, payload, and "
                    "command fields must be strings"
                )
            if any(not CANONICAL_TEST_ID.fullmatch(name) for name in predicted):
                candidate_plan_errors.append(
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
                canonical_predictions=False,
            )
        )
    if candidate_requested and not spec.errors:
        plan_errors = list(candidate_plan_errors)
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
            # An invalid static plan is not an execution failure.  The caller can
            # select an ordinary full-singleton batch before any checkout exists;
            # a runtime grouped mismatch remains fail-stop below.
            spec.plan_errors.extend(plan_errors)
    spec.selection = _selection_from_spec(spec, data)
    return spec


def select_grouping_route(data: bytes, source: str | Path) -> dict[str, Any]:
    """Choose the closed grouping route without touching a checkout or command.

    This is deliberately exported for ``scratch_workspace``.  It is the one
    source of the pre-allocation choice and the child emits the exact same JSON
    object, including the digest, after its pinned source has been materialised.
    """
    return parse_spec_bytes(data, source).selection


def validate_spec_bytes(data: bytes, source: str | Path) -> tuple[str, ...]:
    """Return schema/JSON refusals for managed preallocation without executing a probe."""
    return tuple(parse_spec_bytes(data, source).errors)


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
    """The bare method name of a test id, however the id was written.

    `unittest` prints `FAIL: test_x (module.Class.test_x)` and a ledger may
    record either form. Legacy singleton specs retain this last-segment
    comparison for compatibility; grouped plans use ``failing_test_identities``
    and compare the complete canonical IDs instead.
    """
    return test.rsplit(".", 1)[-1].strip()


def test_inventory(root: Path) -> set[str]:
    """Every `test_*` method defined under `root/tests`, or an empty set.

    An empty inventory disables the predicted-name check rather than failing
    every probe: a repository laying its tests out differently must still be
    able to run one.
    """
    directory = root / "tests"
    if not directory.is_dir():
        return set()
    names: set[str] = set()
    for path in sorted(directory.rglob("*.py")):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        names.update(
            match.group(1)
            for line in text.splitlines()
            if (match := TEST_DEFINITION.match(line))
        )
    return names


def failing_test_identities(output: str) -> set[str]:
    """The fullest IDs ``unittest`` reported, retaining module and class."""
    found: set[str] = set()
    for line in output.splitlines():
        match = FAILING_TEST.match(line.strip())
        if match:
            found.add((match.group(2) or match.group(1)).strip())
    return found


def failing_tests(output: str) -> set[str]:
    """Legacy bare method names reported as FAIL or ERROR in ``output``."""
    return {method_name(name) for name in failing_test_identities(output)}


def _probe_failures(probe: Probe, output: str) -> set[str]:
    """Use canonical IDs for grouped opt-in and historical names for legacy specs."""
    if probe.canonical_predictions:
        return failing_test_identities(output)
    return failing_tests(output)


def reported_test_count(output: str) -> int | None:
    """How many tests the run reported executing, or `None` if it never said.

    `None` is not zero, and the distinction is the whole of `IV-04`: zero is a
    run that reached the loader and selected nothing, while `None` is output
    that says nothing about a suite at all. A command may report more than once
    — two chained `unittest` invocations do — so the counts are summed rather
    than read off the first line, and `ran_count` reads the same number this
    function does, because "how many tests ran" must have one answer.
    """
    counts = RAN_TESTS.findall(output)
    if not counts:
        return None
    return sum(int(count) for count in counts)


def uncollected_reason(output: str) -> str:
    """Empty when the run demonstrably executed the suite, the reason when not.

    A set difference is evidence only when both runs actually executed the
    suite, so collection is proven and never assumed: the default here is
    refusal, and the only way out of it is the positive evidence `unittest`
    prints when it finishes — a `Ran N tests` line accounting for at least one
    test the loader did not substitute.

    Three outputs fail to carry that evidence. The first is the general case and
    the other two are sub-cases of it, recognised only so the refusal can say
    something more useful than "nothing here reports that a suite ran":

    * no completion line at all — an interpreter that does not exist, a shell
      syntax error, a command killed by a signal, a runner that is not
      `unittest`, or no output whatsoever.
    * `Ran 0 tests` — the module or pattern matched nothing at all.
    * every test the run reported was the loader's stand-in for a module that
      raised while being imported.

    That last one is a *proportion*, not the presence of a string. `unittest
    discover` over a tree with one unimportable module among many reports that
    collapse and still runs every other test, and refusing that run would
    discard a measurement that was taken (`IV-10`). Comparing against the count
    the run itself reported needs no knowledge of how large the suite should be.

    This recognises what `unittest` prints. Another runner announces its own
    completion, and its own collection failures, in its own words: this function
    reads that as uncollected rather than guessing, which is the honest answer
    for a runner whose predicted test names must resolve under `tests/` anyway.
    """
    ran = reported_test_count(output)
    if ran is None:
        return (
            "the command printed no `Ran N tests` line, so nothing in its output "
            "reports that a suite ran at all — an absent interpreter, a shell "
            "error, a killed process and a non-`unittest` runner all reach here"
        )
    if ran == 0:
        return "the command selected no tests at all"
    collapsed = len(COLLECTION_FAILURE.findall(output))
    if collapsed >= ran:
        return (
            f"the suite failed to import rather than running — all {ran} of the "
            "tests it reported were the loader's stand-in for a module that raised"
        )
    return ""


def ran_count(output: str) -> str:
    count = reported_test_count(output)
    return "?" if count is None else str(count)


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


def command_argv(command: str) -> tuple[str, tuple[tuple[str, ...], ...]]:
    """The argument lists `command` names, or the refusal that stops it running.

    Exactly one of the two is ever non-empty. The refusal is what `validate`
    reports and what `_run` returns instead of starting anything; the argument
    lists are what `_run` starts, in order, stopping at the first non-zero exit
    (`&&`). Both come from one function because a command admitted by one rule
    and executed by another is the shape that produced `IV-06`: the containment
    the docstring declared was checked in one place and the command was started
    in another, with nothing in between.
    """
    lexer = shlex.shlex(command, posix=True, punctuation_chars=COMMAND_PUNCTUATION)
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError as error:
        return (
            f"command-refused: {command!r} cannot be read as an argument list "
            f"({error}); the runner starts a command without a shell, so a command "
            "it cannot lex is one it cannot run",
            (),
        )
    segments: list[list[str]] = [[]]
    for token in tokens:
        if token == COMMAND_SEPARATOR:
            segments.append([])
            continue
        if _SHELL_OPERATOR.match(token):
            return (
                f"command-refused: {command!r} carries the shell operator {token!r}, "
                "and the runner starts a command without a shell — a redirection, a "
                "pipeline or a second statement would become a literal argument "
                f"rather than doing what it reads like. Only {COMMAND_SEPARATOR!r} "
                "is sequenced; quote an operator that is meant as text",
                (),
            )
        segments[-1].append(token)
    for segment in segments:
        if not segment:
            return (
                f"command-refused: {command!r} has an empty command; every "
                f"{COMMAND_SEPARATOR!r} segment must name a program to run",
                (),
            )
        if _runner_name(segment[0]) not in ALLOWED_COMMAND_NAMES:
            return (
                f"command-refused: {segment[0]!r} is not one of the test runners a "
                f"probe may start ({', '.join(sorted(ALLOWED_COMMAND_NAMES))}); a "
                "probe measures a suite, and every other program a spec can name "
                "would run here with the integrator's own privileges",
                (),
            )
    return "", tuple(tuple(segment) for segment in segments)


def command_refusal(command: str) -> str:
    """Empty when `command` may be started, the refusal reason otherwise."""
    return command_argv(command)[0]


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
    probe: Probe, content: str, inventory: set[str]
) -> list[str]:
    """Pure semantic checks shared by filesystem execution and virtual preflight."""
    reasons: list[str] = []
    # Asked first, and asked here rather than only at execution, for the reason
    # the DoD names: a spec whose command may not be started must be refused by
    # `--validate-only` too, before a snapshot is taken or a byte is written.
    # This is also the one check the virtual preflight can make about the
    # command — it needs no filesystem, only the spec.
    inadmissible = command_refusal(probe.command)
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
    unknown = sorted(
        name
        for name in probe.predicted
        if inventory and method_name(name) not in inventory
    )
    if unknown:
        reasons.append(
            f"predicted-test-unknown: {', '.join(unknown)} names no test defined "
            "under tests/; the prediction describes code that has since been revised"
        )
    if not probe.predicted and not probe.green_control:
        reasons.append(
            "undeclared-green-prediction: a probe predicting no reddened test must "
            "declare `green_control` and say what staying green demonstrates; "
            "otherwise a green run cannot be told from a probe that missed"
        )
    return reasons


def _virtual_inventory(files: Mapping[str, tuple[str, bytes]]) -> set[str]:
    names: set[str] = set()
    for path, (kind, data) in files.items():
        relative = Path(path)
        if (
            kind != "regular"
            or not relative.parts
            or relative.parts[0] != "tests"
            or relative.suffix != ".py"
        ):
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        names.update(
            match.group(1)
            for line in text.splitlines()
            if (match := TEST_DEFINITION.match(line))
        )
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
            for reason in validate_probe_content(probe, content, inventory)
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

    def track(self, process: subprocess.Popen[str]) -> None:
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
        carried is not None
        and carried.command == probe.command
        and carried.target_path == probe.target_path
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
    if not result.restore_verified:
        return None
    return _CarriedBaseline(
        command=probe.command,
        target_path=probe.target_path,
        count=int(result.baseline_ran),
        failing=frozenset(result.baseline),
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
    inadmissible = command_refusal(probe.command)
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
        )
    run = windowed.run
    assert run is not None  # no refusal means the mutated run happened
    baseline_count = windowed.baseline_count
    baseline = windowed.baseline
    baseline_source = windowed.baseline_source
    return _measured(
        probe,
        run,
        baseline,
        baseline_count,
        baseline_source,
        windowed.baseline_actions,
        windowed.mutation_actions,
        windowed.baseline_duration_seconds,
        windowed.mutation_duration_seconds,
    )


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
    if reusable:
        assert carried is not None  # `_reuse_eligible` just confirmed this
        baseline_count = carried.count
        baseline = set(carried.failing)
        baseline_source = "inherited"
        baseline_actions = 0
        baseline_duration_seconds = 0.0
    else:
        baseline_run = _run(probe.command, root, timeout, window)
        baseline_actions = 1
        baseline_duration_seconds = baseline_run.duration_seconds
        if baseline_run.error:
            return _Windowed(
                refusal=f"{baseline_run.error}; this was the baseline run",
                clean_tail=f", so {probe.target_path} carries no probe mutation",
                baseline_actions=baseline_actions,
                baseline_duration_seconds=baseline_duration_seconds,
            )
        uncollected = uncollected_reason(baseline_run.output)
        if uncollected:
            return _Windowed(
                refusal=(
                    f"baseline-uncollected: {uncollected}, so this command cannot "
                    "ground a set difference"
                ),
                clean_tail=f"; {probe.target_path} carries no probe mutation",
                baseline_actions=baseline_actions,
                baseline_duration_seconds=baseline_duration_seconds,
            )
        measured_count = reported_test_count(baseline_run.output)
        # `uncollected_reason` above already returned "" for this output, which
        # only happens once `reported_test_count` came back neither `None` nor
        # zero — carried forward so the probed run below has something to be
        # measured against, per `LCR-12`.
        assert measured_count is not None
        baseline_count = measured_count
        baseline = _probe_failures(probe, baseline_run.output)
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
        )
    run = _run(probe.command, root, timeout, window)
    return _Windowed(
        run=run,
        baseline=frozenset(baseline),
        baseline_count=baseline_count,
        baseline_source=baseline_source,
        baseline_actions=baseline_actions,
        mutation_actions=1,
        baseline_duration_seconds=baseline_duration_seconds,
        mutation_duration_seconds=run.duration_seconds,
    )


def _measured(
    probe: Probe,
    run: Run,
    baseline: frozenset[str],
    baseline_count: int,
    baseline_source: str,
    baseline_actions: int,
    mutation_actions: int,
    baseline_duration_seconds: float,
    mutation_duration_seconds: float,
) -> Result:
    """The verdict for a probe whose restore `measure` has just confirmed.

    Reached only after the read-back came back clean, which is what makes every
    `was restored byte-for-byte` below a measured statement rather than a claim.
    Every return carries `restore_verified=True` and the baseline this probe
    used — measured fresh or inherited, `baseline_source` says which — whatever
    this probe's own mutated run turns out to report. `_carry_forward` is what
    turns that into the next probe's option to reuse it; this function only ever
    reports its own truth.
    """
    baseline_ran_str = str(baseline_count)
    baseline_tuple = tuple(sorted(baseline))
    if run.error:
        return Result(
            probe.probe_id,
            "refused",
            (f"{run.error}; {probe.target_path} was restored byte-for-byte",),
            baseline=baseline_tuple,
            baseline_ran=baseline_ran_str,
            baseline_source=baseline_source,
            restore_verified=True,
            baseline_actions=baseline_actions,
            mutation_actions=mutation_actions,
            baseline_duration_seconds=baseline_duration_seconds,
            mutation_duration_seconds=mutation_duration_seconds,
        )
    uncollected = uncollected_reason(run.output)
    if uncollected:
        return Result(
            probe.probe_id,
            "refused",
            (
                f"probed-uncollected: under the mutation {uncollected}, so the "
                "difference would name that collapse rather than the assertion; "
                f"{probe.target_path} was restored byte-for-byte",
            ),
            baseline=baseline_tuple,
            baseline_ran=baseline_ran_str,
            baseline_source=baseline_source,
            restore_verified=True,
            baseline_actions=baseline_actions,
            mutation_actions=mutation_actions,
            baseline_duration_seconds=baseline_duration_seconds,
            mutation_duration_seconds=mutation_duration_seconds,
        )
    probed_count = reported_test_count(run.output)
    # Same proof as the baseline's `assert` above, taken on this output instead.
    assert probed_count is not None
    if probed_count < baseline_count:
        return Result(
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
            ran=ran_count(run.output),
            baseline_ran=baseline_ran_str,
            baseline=baseline_tuple,
            baseline_source=baseline_source,
            restore_verified=True,
            baseline_actions=baseline_actions,
            mutation_actions=mutation_actions,
            baseline_duration_seconds=baseline_duration_seconds,
            mutation_duration_seconds=mutation_duration_seconds,
        )
    probed = _probe_failures(probe, run.output)
    reddened = tuple(sorted(probed - baseline))
    healed = tuple(sorted(baseline - probed))
    predicted = (
        set(probe.predicted)
        if probe.canonical_predictions
        else {method_name(name) for name in probe.predicted}
    )
    if predicted:
        verdict = "match" if set(reddened) == predicted else "mismatch"
    else:
        verdict = "green-control" if not reddened else "mismatch"
    return Result(
        probe_id=probe.probe_id,
        verdict=verdict,
        reddened=reddened,
        healed=healed,
        baseline=baseline_tuple,
        ran=ran_count(run.output),
        baseline_ran=baseline_ran_str,
        baseline_source=baseline_source,
        restore_verified=True,
        baseline_actions=baseline_actions,
        mutation_actions=mutation_actions,
        baseline_duration_seconds=baseline_duration_seconds,
        mutation_duration_seconds=mutation_duration_seconds,
    )


def _run(
    command: str,
    root: Path,
    timeout: float = COMMAND_TIMEOUT_SECONDS,
    window: _MutationWindow | None = None,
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
    refusal, segments = command_argv(command)
    if refusal:
        return Run("", refusal)
    started = time.monotonic()

    def finished(output: str, error: str = "") -> Run:
        return Run(output, error, time.monotonic() - started)

    deadline = time.monotonic() + timeout
    outputs: list[str] = []
    for argv in segments:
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
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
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
            outputs.append(f"{stdout}\n{stderr}")
            return finished(
                "\n".join(outputs),
                f"command-timeout: {command!r} did not finish within the "
                f"{timeout:g}s bound and was killed, so no measurement was taken",
            )
        finally:
            if window is not None:
                window.release()
        outputs.append(f"{stdout}\n{stderr}")
        # `&&`, and the only place a segment's exit status is read at all: a
        # chain whose first half failed never ran its second, so the output the
        # caller classifies must not contain the second half's completion line.
        if process.returncode != 0:
            break
    return finished("\n".join(outputs))


def _terminate(process: subprocess.Popen[str]) -> tuple[str, str]:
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
        return "", ""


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
                "run a full-singleton plan separately — no automatic fallback "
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
    if spec.grouping_requested and spec.evidence_plan is None:
        results.extend(
            Result(
                probe.probe_id,
                "skipped",
                (
                    "grouped-run-skipped: evidence_plan validation failed before "
                    "execution; run a corrected plan or a separate full-singleton "
                    "plan — no automatic fallback was executed",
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
                    "full-singleton plan only in a separate run — no automatic "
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
    """Build the full-singleton pre-run action plan before any command executes."""
    previous: tuple[str, str] | None = None
    command_group_number = 0
    command_group_id = ""
    groups: list[EvidenceGroup] = []
    for probe in probes:
        current = (probe.command, probe.target_path)
        baseline_source = "inherited" if current == previous else "measured"
        if current != previous:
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
        previous = current
    return groups


def _result_payload(result: Result) -> dict[str, Any]:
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
        "baseline_source": result.baseline_source,
        "restore_verified": result.restore_verified,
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
        formula = "full-singleton (legacy spec; raw A unavailable)"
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
        "mode": "grouped" if grouping_requested else "full-singleton",
        "errors": list(spec.errors),
        "plan_errors": list(spec.plan_errors),
        "selection": spec.selection,
        "plan": {
            "valid": grouped_plan_valid if grouping_requested else True,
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
            "recommendation": "full-singleton" if fail_stop else None,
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


class GroupedProbeEvidenceRefused(ValueError):
    """A closed grouped-probe fixture fact could not be independently read."""


@dataclass(frozen=True)
class GroupedProbeFixtureBinding:
    """A local, verifier-owned checkout binding for the grouped fixture.

    This records what the reader can establish on its own: the exact Git
    checkout, canonical seed, and code-owned fixture descriptor.  It is not an
    admission credential.  A later B0 verifier must bind it to the accepted
    prospective report head before a selector can consider the mechanism.
    """

    route: str
    head: str
    head_tree: str
    index_tree: str
    seed_sha256: str
    seed_entries_sha256: str
    fixture_descriptor_sha256: str
    fixture_binding_sha256: str


def _refuse_grouped_probe_evidence(message: str) -> NoReturn:
    raise GroupedProbeEvidenceRefused(f"grouped probe evidence: {message}")


def _grouped_fixture_canonical_json(value: object, label: str) -> bytes:
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        _refuse_grouped_probe_evidence(f"{label} is not canonical JSON: {error}")


def _grouped_fixture_mapping(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, Mapping):
        _refuse_grouped_probe_evidence(f"{label} must be an object")
    result = dict(value)
    if any(type(key) is not str for key in result):
        _refuse_grouped_probe_evidence(f"{label} contains a non-string key")
    return result


def _grouped_fixture_sha(value: object, label: str, *, git_object: bool = False) -> str:
    pattern = _GIT_OBJECT_SHA if git_object else _SHA256
    if type(value) is not str or not pattern.fullmatch(value):
        kind = "Git object SHA" if git_object else "SHA-256"
        _refuse_grouped_probe_evidence(f"{label} must be an exact lowercase {kind}")
    return value


def _read_grouped_fixture_bytes(root: Path, relative: str, label: str) -> bytes:
    """Read a fixed fixture file under one real root without following links.

    The adapter is deliberately read-only: the protected verifier owns the
    actual managed-probe execution.  Descriptor-relative reads still make the
    fixture comparison meaningful if a caller tries to redirect one component
    through a symlink while the evidence is being parsed.
    """

    pure = PurePosixPath(relative)
    if (
        pure.is_absolute()
        or not pure.parts
        or any(part in {"", ".", ".."} for part in pure.parts)
    ):
        _refuse_grouped_probe_evidence(f"{label} has an unsafe fixture path")
    try:
        resolved_root = root.resolve(strict=True)
        root_metadata = resolved_root.lstat()
    except OSError as error:
        _refuse_grouped_probe_evidence(f"{label} root is unavailable: {error}")
    if stat.S_ISLNK(root_metadata.st_mode) or not stat.S_ISDIR(root_metadata.st_mode):
        _refuse_grouped_probe_evidence(f"{label} root is not a real directory")

    directory_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    opened_directories: list[int] = []
    file_descriptor: int | None = None
    try:
        descriptor = os.open(resolved_root, directory_flags | nofollow)
        opened_directories.append(descriptor)
        for part in pure.parts[:-1]:
            next_descriptor = os.open(
                part, directory_flags | nofollow, dir_fd=descriptor
            )
            metadata = os.fstat(next_descriptor)
            if not stat.S_ISDIR(metadata.st_mode):
                os.close(next_descriptor)
                _refuse_grouped_probe_evidence(
                    f"{label} parent is not a real directory: {relative}"
                )
            opened_directories.append(next_descriptor)
            descriptor = next_descriptor
        file_descriptor = os.open(pure.name, os.O_RDONLY | nofollow, dir_fd=descriptor)
        before = os.fstat(file_descriptor)
        if not stat.S_ISREG(before.st_mode):
            _refuse_grouped_probe_evidence(
                f"{label} is not a regular fixture file: {relative}"
            )
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(file_descriptor, 64 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > _MAX_GROUPED_FIXTURE_FILE_BYTES:
                _refuse_grouped_probe_evidence(
                    f"{label} exceeds the closed fixture byte bound: {relative}"
                )
            chunks.append(chunk)
        after = os.fstat(file_descriptor)
        before_identity = (
            before.st_dev,
            before.st_ino,
            before.st_size,
            before.st_mtime_ns,
            before.st_ctime_ns,
        )
        after_identity = (
            after.st_dev,
            after.st_ino,
            after.st_size,
            after.st_mtime_ns,
            after.st_ctime_ns,
        )
        if before_identity != after_identity:
            _refuse_grouped_probe_evidence(
                f"{label} changed while being read: {relative}"
            )
        return b"".join(chunks)
    except GroupedProbeEvidenceRefused:
        raise
    except OSError as error:
        _refuse_grouped_probe_evidence(f"{label} cannot read {relative}: {error}")
    finally:
        if file_descriptor is not None:
            with contextlib.suppress(OSError):
                os.close(file_descriptor)
        for opened in reversed(opened_directories):
            with contextlib.suppress(OSError):
                os.close(opened)


def _grouped_fixture_source_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _grouped_fixture_seed_bytes(seed_entries: object) -> bytes:
    if type(seed_entries) is not list or len(seed_entries) != 1:
        _refuse_grouped_probe_evidence(
            "seed_entries must be the one closed grouped fixture replacement"
        )
    entry = _grouped_fixture_mapping(seed_entries[0], "seed_entries[0]")
    required = {
        "path",
        "action",
        "expected_base_sha256",
        "staged_b64",
        "staged_sha256",
    }
    if set(entry) != required:
        _refuse_grouped_probe_evidence("seed_entries[0] has an open schema")
    if entry["path"] != GROUPED_PROBE_TARGET_PATH or entry["action"] != "replace":
        _refuse_grouped_probe_evidence(
            "seed_entries[0] does not replace the fixed grouped target"
        )
    encoded = entry["staged_b64"]
    if type(encoded) is not str:
        _refuse_grouped_probe_evidence("seed_entries[0].staged_b64 must be text")
    try:
        staged = base64.b64decode(encoded.encode("ascii"), validate=True)
    except (UnicodeEncodeError, binascii.Error, ValueError) as error:
        _refuse_grouped_probe_evidence(
            f"seed_entries[0].staged_b64 is not strict base64: {error}"
        )
    if base64.b64encode(staged).decode("ascii") != encoded:
        _refuse_grouped_probe_evidence(
            "seed_entries[0].staged_b64 is not canonical base64"
        )
    declared_staged_sha = _grouped_fixture_sha(
        entry["staged_sha256"], "seed_entries[0].staged_sha256"
    )
    if hashlib.sha256(staged).hexdigest() != declared_staged_sha:
        _refuse_grouped_probe_evidence(
            "seed_entries[0].staged_sha256 does not bind staged_b64"
        )
    return staged


def _fixture_groups(spec: Spec) -> tuple[EvidenceGroup, ...]:
    if spec.evidence_plan is not None:
        return spec.evidence_plan.groups
    return tuple(_legacy_planned_groups(spec.probes))


def _validate_grouped_fixture_spec(spec: Spec, route: str, source: str) -> None:
    if spec.errors or spec.plan_errors:
        _refuse_grouped_probe_evidence(f"{source} fixture spec is not executable")
    if spec.selection.get("selected_route") != route:
        _refuse_grouped_probe_evidence(f"{source} fixture spec selected another route")
    if (route == CANDIDATE_GROUPED_ROUTE) != spec.grouping_requested:
        _refuse_grouped_probe_evidence(f"{source} fixture grouping selection is open")
    expected_command = f"python3 {GROUPED_PROBE_SUITE_PATH}"
    if any(
        probe.target_path != GROUPED_PROBE_TARGET_PATH
        or probe.command != expected_command
        for probe in spec.probes
    ):
        _refuse_grouped_probe_evidence(f"{source} fixture probes lost their fixed root")
    observed_assertions = tuple(
        (member.assertion_id, member.predicted)
        for group in _fixture_groups(spec)
        for member in group.members
    )
    if observed_assertions != _GROUPED_PROBE_EXPECTED_ASSERTIONS:
        _refuse_grouped_probe_evidence(
            f"{source} fixture assertion semantics differ from the closed contract"
        )


def _expected_grouped_fixture_payload(spec: Spec) -> dict[str, Any]:
    """Materialize the deterministic result shape without executing a command."""

    probe_by_id = {probe.probe_id: probe for probe in spec.probes}
    results: list[Result] = []
    for group in _fixture_groups(spec):
        probe = probe_by_id.get(group.probe_id)
        if probe is None:
            _refuse_grouped_probe_evidence("fixed fixture group has no Probe")
        reddened = (
            probe.predicted
            if spec.grouping_requested
            else tuple(method_name(name) for name in probe.predicted)
        )
        results.append(
            Result(
                probe_id=probe.probe_id,
                verdict="match",
                reddened=reddened,
                ran=_GROUPED_PROBE_EXPECTED_RAN,
                baseline_ran=_GROUPED_PROBE_EXPECTED_RAN,
                baseline_source=group.planned_baseline_source,
                restore_verified=True,
                baseline_actions=int(group.planned_baseline_source == "measured"),
                mutation_actions=1,
            )
        )
    return BatchEvidence(spec, tuple(results), 0.0, 0.0).as_dict()


def _finite_fixture_duration(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        _refuse_grouped_probe_evidence(f"{label} must be a finite number")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric < 0:
        _refuse_grouped_probe_evidence(f"{label} must be a non-negative finite number")
    return numeric


def _validate_fixture_duration(value: object, label: str, *, batch: bool) -> None:
    duration = _grouped_fixture_mapping(value, label)
    expected = (
        {
            "clock",
            "started_seconds",
            "ended_seconds",
            "total_seconds",
            "baseline_seconds",
            "mutation_seconds",
        }
        if batch
        else {"clock", "baseline_seconds", "mutation_seconds", "total_seconds"}
    )
    if set(duration) != expected or duration.get("clock") != "time.monotonic":
        _refuse_grouped_probe_evidence(f"{label} has an open duration schema")
    baseline = _finite_fixture_duration(
        duration["baseline_seconds"], f"{label}.baseline"
    )
    mutation = _finite_fixture_duration(
        duration["mutation_seconds"], f"{label}.mutation"
    )
    total = _finite_fixture_duration(duration["total_seconds"], f"{label}.total")
    if not batch and not math.isclose(
        total, baseline + mutation, rel_tol=1e-9, abs_tol=1e-9
    ):
        _refuse_grouped_probe_evidence(f"{label}.total does not bind its phases")
    if batch:
        started = _finite_fixture_duration(
            duration["started_seconds"], f"{label}.started"
        )
        ended = _finite_fixture_duration(duration["ended_seconds"], f"{label}.ended")
        if ended < started or not math.isclose(
            total, ended - started, rel_tol=1e-9, abs_tol=1e-9
        ):
            _refuse_grouped_probe_evidence(f"{label}.total does not bind its interval")
        if total + 1e-9 < baseline + mutation:
            _refuse_grouped_probe_evidence(f"{label}.total is shorter than its phases")


def _stable_grouped_fixture_payload(
    payload: Mapping[str, object], expected: Mapping[str, object]
) -> dict[str, object]:
    """Remove only monotonic timestamps after validating their closed shape."""

    data = _grouped_fixture_mapping(payload, "stdout")
    if set(data) != set(expected):
        _refuse_grouped_probe_evidence("stdout has an open probe-runner schema")
    _validate_fixture_duration(data["duration"], "stdout.duration", batch=True)
    raw_results = data["results"]
    expected_results = expected.get("results")
    if type(raw_results) is not list or type(expected_results) is not list:
        _refuse_grouped_probe_evidence("stdout.results has an invalid type")
    if len(raw_results) != len(expected_results):
        _refuse_grouped_probe_evidence("stdout.results has an unexpected count")
    stable_results: list[dict[str, object]] = []
    for index, (raw_result, expected_result) in enumerate(
        zip(raw_results, expected_results, strict=True)
    ):
        row = _grouped_fixture_mapping(raw_result, f"stdout.results[{index}]")
        expected_row = _grouped_fixture_mapping(
            expected_result, f"expected.results[{index}]"
        )
        if set(row) != set(expected_row):
            _refuse_grouped_probe_evidence(
                f"stdout.results[{index}] has an open result schema"
            )
        _validate_fixture_duration(
            row["duration"], f"stdout.results[{index}].duration", batch=False
        )
        stable_results.append(
            {name: value for name, value in row.items() if name != "duration"}
        )
    return {
        name: (stable_results if name == "results" else value)
        for name, value in data.items()
        if name != "duration"
    }


def _grouped_fixture_command_actions(payload: Mapping[str, object]) -> int:
    results = payload.get("results")
    if type(results) is not list:
        _refuse_grouped_probe_evidence("stdout.results has an invalid type")
    actions = 0
    for index, raw_result in enumerate(results):
        result = _grouped_fixture_mapping(raw_result, f"stdout.results[{index}]")
        action_row = _grouped_fixture_mapping(
            result.get("actions"), f"stdout.results[{index}].actions"
        )
        if set(action_row) != {"baseline", "mutation", "total"}:
            _refuse_grouped_probe_evidence(
                f"stdout.results[{index}].actions has an open schema"
            )
        values: dict[str, int] = {}
        for name in ("baseline", "mutation", "total"):
            value = action_row[name]
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                _refuse_grouped_probe_evidence(
                    f"stdout.results[{index}].actions.{name} is not a count"
                )
            values[name] = value
        if values["total"] != values["baseline"] + values["mutation"]:
            _refuse_grouped_probe_evidence(
                f"stdout.results[{index}].actions.total is inconsistent"
            )
        actions += values["total"]
    counters = _grouped_fixture_mapping(payload.get("counters"), "stdout.counters")
    economics = _grouped_fixture_mapping(payload.get("economics"), "stdout.economics")
    if counters.get("command_actions") != actions:
        _refuse_grouped_probe_evidence("stdout counters do not bind result actions")
    if economics.get("observed_command_actions") != actions:
        _refuse_grouped_probe_evidence("stdout economics do not bind result actions")
    return actions


def _grouped_fixture_assertion_projection(
    payload: Mapping[str, object],
) -> list[dict[str, object]]:
    groups = payload.get("groups")
    if type(groups) is not list:
        _refuse_grouped_probe_evidence("stdout.groups has an invalid type")
    assertions: list[dict[str, object]] = []
    for index, raw_group in enumerate(groups):
        group = _grouped_fixture_mapping(raw_group, f"stdout.groups[{index}]")
        members = group.get("members")
        observed = group.get("observed_reddened_tests")
        if type(members) is not list or type(observed) is not list:
            _refuse_grouped_probe_evidence(
                f"stdout.groups[{index}] has malformed member observations"
            )
        if any(type(value) is not str for value in observed):
            _refuse_grouped_probe_evidence(
                f"stdout.groups[{index}].observed_reddened_tests is not text"
            )
        observed_methods = {method_name(value) for value in observed}
        for member_index, raw_member in enumerate(members):
            member = _grouped_fixture_mapping(
                raw_member, f"stdout.groups[{index}].members[{member_index}]"
            )
            assertion_id = member.get("assertion_id")
            predicted = member.get("predicted_reddened_tests")
            if (
                type(assertion_id) is not str
                or type(predicted) is not list
                or any(type(value) is not str for value in predicted)
            ):
                _refuse_grouped_probe_evidence(
                    f"stdout.groups[{index}].members[{member_index}] is malformed"
                )
            normalized_observed = [
                prediction
                for prediction in predicted
                if method_name(prediction) in observed_methods
            ]
            assertions.append(
                {
                    "assertion_id": assertion_id,
                    "predicted_reddened_tests": list(predicted),
                    "observed_reddened_tests": normalized_observed,
                    "verdict": group.get("verdict"),
                    "restore_verified": group.get("restore_verified"),
                }
            )
    expected = [
        {
            "assertion_id": assertion_id,
            "predicted_reddened_tests": list(predicted),
            "observed_reddened_tests": list(predicted),
            "verdict": "match",
            "restore_verified": True,
        }
        for assertion_id, predicted in _GROUPED_PROBE_EXPECTED_ASSERTIONS
    ]
    if _grouped_fixture_canonical_json(
        assertions, "assertions"
    ) != _grouped_fixture_canonical_json(expected, "expected assertions"):
        _refuse_grouped_probe_evidence(
            "stdout assertions do not match the fixed managed-probe outcome"
        )
    return assertions


def _grouped_fixture_git_environment() -> dict[str, str]:
    """Drop environment-level Git redirects before inspecting a checkout."""

    environment = dict(os.environ)
    for name in (
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_CONFIG",
        "GIT_CONFIG_GLOBAL",
        "GIT_CONFIG_SYSTEM",
    ):
        environment.pop(name, None)
    return environment


def _grouped_fixture_git_bytes(root: Path, *args: str, label: str) -> bytes:
    """Run one closed Git read against the verifier-selected checkout."""

    try:
        completed = subprocess.run(
            [
                "git",
                "-c",
                f"core.hooksPath={os.devnull}",
                "-C",
                str(root),
                *args,
            ],
            check=False,
            capture_output=True,
            env=_grouped_fixture_git_environment(),
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        _refuse_grouped_probe_evidence(
            f"cannot read {label} from the grouped fixture checkout: {error}"
        )
    if completed.returncode != 0:
        _refuse_grouped_probe_evidence(
            f"cannot read {label} from the grouped fixture checkout"
        )
    return completed.stdout


def _grouped_fixture_git_text(root: Path, *args: str, label: str) -> str:
    """Read one ASCII Git identity field without consulting caller-provided IDs."""

    raw = _grouped_fixture_git_bytes(root, *args, label=label)
    try:
        return raw.decode("ascii", errors="strict").strip()
    except UnicodeDecodeError:
        _refuse_grouped_probe_evidence(
            f"{label} from the grouped fixture checkout is not ASCII"
        )


def _grouped_fixture_checkout_root(root: Path) -> Path:
    """Resolve one physical Git worktree whose top-level is exactly ``root``."""

    if not isinstance(root, Path):
        _refuse_grouped_probe_evidence("root must be a trusted Path")
    try:
        root_metadata = root.lstat()
        resolved = root.resolve(strict=True)
        resolved_metadata = resolved.lstat()
    except OSError as error:
        _refuse_grouped_probe_evidence(f"fixture root is unavailable: {error}")
    if (
        stat.S_ISLNK(root_metadata.st_mode)
        or stat.S_ISLNK(resolved_metadata.st_mode)
        or not stat.S_ISDIR(resolved_metadata.st_mode)
    ):
        _refuse_grouped_probe_evidence("fixture root is not a physical directory")
    top_level = _grouped_fixture_git_text(
        resolved,
        "rev-parse",
        "--show-toplevel",
        label="Git worktree root",
    )
    try:
        if Path(top_level).resolve(strict=True) != resolved:
            _refuse_grouped_probe_evidence(
                "fixture root is not the Git worktree top-level"
            )
    except OSError as error:
        _refuse_grouped_probe_evidence(f"Git worktree root is unavailable: {error}")
    return resolved


def _grouped_fixture_seed_descriptor(
    root: Path, seed_sha256: str, seed_entries: object
) -> tuple[bytes, list[object], bytes]:
    """Accept only the code-owned, canonical grouped seed manifest."""

    source_root = _grouped_fixture_source_root()
    source_raw = _read_grouped_fixture_bytes(
        source_root, GROUPED_PROBE_SEED_MANIFEST_PATH, "trusted seed manifest"
    )
    target_raw = _read_grouped_fixture_bytes(
        root, GROUPED_PROBE_SEED_MANIFEST_PATH, "target seed manifest"
    )
    if hashlib.sha256(source_raw).hexdigest() != _GROUPED_PROBE_CANONICAL_SEED_SHA256:
        _refuse_grouped_probe_evidence(
            "trusted grouped seed manifest differs from the code-owned descriptor"
        )
    if target_raw != source_raw:
        _refuse_grouped_probe_evidence(
            "target grouped seed manifest differs from the trusted descriptor"
        )
    try:
        parsed = json.loads(source_raw.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        _refuse_grouped_probe_evidence(
            f"trusted grouped seed manifest is not canonical JSON: {error}"
        )
    if (
        type(parsed) is not dict
        or set(parsed) != {"schema", "entries"}
        or parsed.get("schema") != GROUPED_PROBE_SEED_SCHEMA
        or _grouped_fixture_canonical_json(parsed, "trusted seed manifest")
        != source_raw
    ):
        _refuse_grouped_probe_evidence(
            "trusted grouped seed manifest has an open schema"
        )
    canonical_entries = parsed.get("entries")
    if type(canonical_entries) is not list:
        _refuse_grouped_probe_evidence(
            "trusted grouped seed manifest entries are malformed"
        )
    if seed_sha256 != _GROUPED_PROBE_CANONICAL_SEED_SHA256:
        _refuse_grouped_probe_evidence(
            "seed_sha256 does not match the canonical grouped seed manifest"
        )
    if seed_entries != canonical_entries:
        _refuse_grouped_probe_evidence(
            "seed_entries do not match the canonical grouped seed manifest"
        )
    staged_target = _grouped_fixture_seed_bytes(canonical_entries)
    if (
        hashlib.sha256(staged_target).hexdigest()
        != _GROUPED_PROBE_CANONICAL_STAGED_TARGET_SHA256
    ):
        _refuse_grouped_probe_evidence(
            "canonical grouped staged target differs from the code-owned descriptor"
        )
    return staged_target, canonical_entries, source_raw


def _grouped_fixture_source_files() -> dict[str, bytes]:
    """Read and hash-check the immutable fixture bytes the tool owns."""

    source_root = _grouped_fixture_source_root()
    files: dict[str, bytes] = {}
    for path in (GROUPED_PROBE_TARGET_PATH, *GROUPED_PROBE_FIXTURE_STATIC_PATHS):
        data = _read_grouped_fixture_bytes(source_root, path, "trusted fixture")
        if (
            hashlib.sha256(data).hexdigest()
            != _GROUPED_PROBE_CANONICAL_FILE_SHA256[path]
        ):
            _refuse_grouped_probe_evidence(
                f"trusted fixture differs from the code-owned descriptor: {path}"
            )
        files[path] = data
    if files[GROUPED_PROBE_TARGET_PATH] != GROUPED_PROBE_BASE_TARGET_BYTES:
        _refuse_grouped_probe_evidence(
            "trusted grouped target differs from the closed base bytes"
        )
    return files


def _grouped_fixture_descriptor_sha256() -> str:
    """Digest the code-owned fixture descriptor, never a caller root inventory."""

    return hashlib.sha256(
        _grouped_fixture_canonical_json(
            {
                "files": _GROUPED_PROBE_CANONICAL_FILE_SHA256,
                "schema": GROUPED_PROBE_FIXTURE_DESCRIPTOR_SCHEMA,
                "seed_sha256": _GROUPED_PROBE_CANONICAL_SEED_SHA256,
                "staged_target_sha256": _GROUPED_PROBE_CANONICAL_STAGED_TARGET_SHA256,
            },
            "code-owned grouped fixture descriptor",
        )
    ).hexdigest()


def _grouped_fixture_assert_checkout(
    root: Path,
    *,
    head: str,
    head_tree: str,
    index_tree: str,
    staged_target: bytes,
    source_files: Mapping[str, bytes],
    seed_raw: bytes,
) -> None:
    """Prove this Git worktree contains only the closed staged replacement."""

    actual_head = _grouped_fixture_git_text(
        root,
        "rev-parse",
        "--verify",
        "--end-of-options",
        "HEAD^{commit}",
        label="HEAD",
    )
    actual_head_tree = _grouped_fixture_git_text(
        root,
        "rev-parse",
        "--verify",
        "--end-of-options",
        "HEAD^{tree}",
        label="HEAD tree",
    )
    actual_index_tree = _grouped_fixture_git_text(
        root, "write-tree", label="index tree"
    )
    if (
        actual_head != head
        or actual_head_tree != head_tree
        or actual_index_tree != index_tree
        or actual_index_tree == actual_head_tree
    ):
        _refuse_grouped_probe_evidence(
            "fixture checkout does not match its bound HEAD, tree, and index"
        )
    expected_status = f"M  {GROUPED_PROBE_TARGET_PATH}\0".encode()
    actual_status = _grouped_fixture_git_bytes(
        root,
        "status",
        "--porcelain=v1",
        "-z",
        "--untracked-files=all",
        "--ignored=matching",
        label="worktree status",
    )
    if actual_status != expected_status:
        _refuse_grouped_probe_evidence(
            "fixture checkout has changes beyond the one staged grouped seed"
        )

    target_base = _grouped_fixture_git_bytes(
        root,
        "show",
        "--end-of-options",
        f"HEAD:{GROUPED_PROBE_TARGET_PATH}",
        label="HEAD grouped target",
    )
    target_index = _grouped_fixture_git_bytes(
        root,
        "show",
        "--end-of-options",
        f":{GROUPED_PROBE_TARGET_PATH}",
        label="index grouped target",
    )
    target_worktree = _read_grouped_fixture_bytes(
        root, GROUPED_PROBE_TARGET_PATH, "target fixture"
    )
    if (
        target_base != GROUPED_PROBE_BASE_TARGET_BYTES
        or target_index != staged_target
        or target_worktree != staged_target
    ):
        _refuse_grouped_probe_evidence(
            "target root does not carry exactly the staged grouped seed bytes"
        )

    tracked_static = {
        **{
            path: data
            for path, data in source_files.items()
            if path != GROUPED_PROBE_TARGET_PATH
        },
        GROUPED_PROBE_SEED_MANIFEST_PATH: seed_raw,
    }
    for path, expected in tracked_static.items():
        base = _grouped_fixture_git_bytes(
            root,
            "show",
            "--end-of-options",
            f"HEAD:{path}",
            label=f"HEAD fixture {path}",
        )
        indexed = _grouped_fixture_git_bytes(
            root,
            "show",
            "--end-of-options",
            f":{path}",
            label=f"index fixture {path}",
        )
        worktree = _read_grouped_fixture_bytes(root, path, "target fixture")
        if base != expected or indexed != expected or worktree != expected:
            _refuse_grouped_probe_evidence(
                f"fixture checkout does not bind static bytes at {path}"
            )


def grouped_probe_fixture_binding(
    *,
    root: Path,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object,
) -> GroupedProbeFixtureBinding:
    """Derive a closed local binding for a verifier-owned grouped fixture checkout.

    The function executes no probe and accepts no caller-authored Git identity:
    it derives all three identities from ``root`` and requires one, and only
    one, staged replacement.  Its result intentionally remains a local
    capability.  The prospective B0/report-head authority sits above this
    module, so callers must not interpret it as a default-admission verdict.
    """

    if route not in {FULL_SINGLETON_ROUTE, CANDIDATE_GROUPED_ROUTE}:
        _refuse_grouped_probe_evidence("route is not a closed grouped-probe arm")
    _grouped_fixture_sha(head, "head", git_object=True)
    _grouped_fixture_sha(head_tree, "head_tree", git_object=True)
    _grouped_fixture_sha(index_tree, "index_tree", git_object=True)
    _grouped_fixture_sha(seed_sha256, "seed_sha256")
    if head_tree == index_tree:
        _refuse_grouped_probe_evidence("index_tree must differ after the staged seed")
    checkout = _grouped_fixture_checkout_root(root)
    staged_target, canonical_entries, seed_raw = _grouped_fixture_seed_descriptor(
        checkout, seed_sha256, seed_entries
    )
    source_files = _grouped_fixture_source_files()
    _grouped_fixture_assert_checkout(
        checkout,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        staged_target=staged_target,
        source_files=source_files,
        seed_raw=seed_raw,
    )
    control = parse_spec_bytes(
        source_files[GROUPED_PROBE_CONTROL_SPEC_PATH], GROUPED_PROBE_CONTROL_SPEC_PATH
    )
    candidate = parse_spec_bytes(
        source_files[GROUPED_PROBE_CANDIDATE_SPEC_PATH],
        GROUPED_PROBE_CANDIDATE_SPEC_PATH,
    )
    _validate_grouped_fixture_spec(control, FULL_SINGLETON_ROUTE, "control")
    _validate_grouped_fixture_spec(candidate, CANDIDATE_GROUPED_ROUTE, "candidate")
    seed_entries_sha256 = hashlib.sha256(
        _grouped_fixture_canonical_json(canonical_entries, "canonical seed entries")
    ).hexdigest()
    descriptor_sha256 = _grouped_fixture_descriptor_sha256()
    # A fixture reader may spend time parsing the two specs.  Repeat the Git
    # binding immediately before returning so a later mutation cannot be
    # represented by an earlier, pre-parse checkout observation.
    _grouped_fixture_assert_checkout(
        checkout,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        staged_target=staged_target,
        source_files=source_files,
        seed_raw=seed_raw,
    )
    binding_sha256 = hashlib.sha256(
        _grouped_fixture_canonical_json(
            {
                "fixture_descriptor_sha256": descriptor_sha256,
                "head": head,
                "head_tree": head_tree,
                "index_tree": index_tree,
                "schema": GROUPED_PROBE_FIXTURE_BINDING_SCHEMA,
                "seed_entries_sha256": seed_entries_sha256,
                "seed_sha256": seed_sha256,
            },
            "grouped fixture binding",
        )
    ).hexdigest()
    return GroupedProbeFixtureBinding(
        route=route,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries_sha256=seed_entries_sha256,
        fixture_descriptor_sha256=descriptor_sha256,
        fixture_binding_sha256=binding_sha256,
    )


def extract_shadow_grouped_probe_evidence(
    payload: Mapping[str, object],
    *,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object,
    root: Path,
) -> Mapping[str, object]:
    """Derive local D2 grouping facts without running a command or mutating a tree.

    The fresh protected verifier executes the one managed probe.  This adapter
    only verifies that its stdout describes the fixed, seeded fixture and
    derives the semantic assertion result plus command actions from that output.
    It deliberately never accepts a caller-authored semantic JSON or economics
    counter as the primary value.  It also deliberately returns
    ``admission_ready: false``: a local Git binding cannot prove that its HEAD
    is the independently accepted prospective B0/report head.
    """

    fixture_binding = grouped_probe_fixture_binding(
        route=route,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries=seed_entries,
        root=root,
    )
    source_files = _grouped_fixture_source_files()
    spec = parse_spec_bytes(
        source_files[
            (
                GROUPED_PROBE_CONTROL_SPEC_PATH
                if route == FULL_SINGLETON_ROUTE
                else GROUPED_PROBE_CANDIDATE_SPEC_PATH
            )
        ],
        (
            GROUPED_PROBE_CONTROL_SPEC_PATH
            if route == FULL_SINGLETON_ROUTE
            else GROUPED_PROBE_CANDIDATE_SPEC_PATH
        ),
    )
    _validate_grouped_fixture_spec(
        spec,
        route,
        "control" if route == FULL_SINGLETON_ROUTE else "candidate",
    )
    expected = _expected_grouped_fixture_payload(spec)
    stable_actual = _stable_grouped_fixture_payload(payload, expected)
    stable_expected = _stable_grouped_fixture_payload(expected, expected)
    if _grouped_fixture_canonical_json(
        stable_actual, "stdout stable receipt"
    ) != _grouped_fixture_canonical_json(stable_expected, "expected stable receipt"):
        _refuse_grouped_probe_evidence(
            "stdout does not match the fixed seeded managed-probe receipt"
        )
    command_actions = _grouped_fixture_command_actions(stable_actual)
    assertions = _grouped_fixture_assertion_projection(stable_actual)
    binding = {
        "fixture_binding_sha256": fixture_binding.fixture_binding_sha256,
        "fixture_descriptor_sha256": fixture_binding.fixture_descriptor_sha256,
        "head": fixture_binding.head,
        "head_tree": fixture_binding.head_tree,
        "index_tree": fixture_binding.index_tree,
        "seed_entries_sha256": fixture_binding.seed_entries_sha256,
        "seed_sha256": fixture_binding.seed_sha256,
        "staged_target_sha256": _GROUPED_PROBE_CANONICAL_STAGED_TARGET_SHA256,
        "trust_boundary": GROUPED_PROBE_TRUST_BOUNDARY,
    }
    return {
        "projection": {
            "schema": GROUPED_PROBE_PROJECTION_SCHEMA,
            "fixture": GROUPED_PROBE_FIXTURE_ID,
            "binding": binding,
            "assertions": assertions,
            "success": True,
        },
        "command_actions": command_actions,
        "admission_ready": False,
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
    spec = load_spec(args.spec)
    batch = execute_with_evidence(spec, root, args.validate_only, args.timeout)
    if args.json:
        print(json.dumps(batch.as_dict(), sort_keys=True, separators=(",", ":")))
    else:
        report(list(batch.results), spec)
    return 0 if batch.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
