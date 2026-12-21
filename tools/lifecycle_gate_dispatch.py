#!/usr/bin/env python3
"""Execute only closed gate IDs derived from the staged index.

The planner lives in ``references/finding_guard.py``.  This module never reads
Markdown and never parses the planner's stdout: it consumes the in-process plan
object, validates the complete ID set, then runs frozen argv tuples with
``shell=False``.

Foreign-repository contract: A gate whose subject the target does not have is
skipped by name with its reason, never refused. A gate the target owns is its
own declared gate or a named non-pass, never another repository's PASS.
"""

from __future__ import annotations

import argparse
import ast
import functools
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath
from types import MappingProxyType, ModuleType
from typing import Any, Protocol

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import gate_depth, host_gate_lock, round_evidence
from tools.worker_terminal_record import FULL_SHA, canonical_json


ROOT = Path(__file__).resolve().parents[1]
_TARGET_ROOT = "<target-root>"


def _load_guard() -> ModuleType:
    """Load the planner once; its enum is the dispatcher input boundary."""

    source = ROOT / "references" / "finding_guard.py"
    spec = importlib.util.spec_from_file_location(
        "_lifecycle_gate_finding_guard", source
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load staged gate planner from {source}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


_GUARD_MODULE = _load_guard()
GateId = _GUARD_MODULE.GateId
StagedRole = _GUARD_MODULE.StagedRole
derive_staged_gate_plan = _GUARD_MODULE.derive_staged_gate_plan

# The five roles a lifecycle artifact resolves to. `documentation`, `executable`,
# `unknown` and `ambiguous` are deliberately absent: they are not lifecycle
# positions, and a round that edits a skill beside its own report is ordinary work.
LIFECYCLE_ROLES = frozenset(
    {
        StagedRole.SOURCE,
        StagedRole.GUIDE_PACKAGE,
        StagedRole.IMPLEMENTATION,
        StagedRole.VERIFICATION,
        StagedRole.OUTCOME_DECISION_MERGE,
    }
)

OPTIMIZATION_OBSERVER_SCHEMA = "optimization-observer-v3"
OPTIMIZATION_OBSERVER_PREFIX = f"{OPTIMIZATION_OBSERVER_SCHEMA} "

# The gate-scope selector a reader module reads to know which declared class this
# gate asked for. Held as literals here rather than imported, because a
# toolkit-owned executable must never import a `tests` package;
# `tests/test_lifecycle_gate_dispatch.py` asserts these against the reader's own
# vocabulary, so the two cannot drift apart silently.
GATE_SCOPE_ENVIRONMENT = "LIFECYCLE_GATE_SCOPE"
STAGED_ARTIFACT_SCOPE = "staged-artifact"
# OP-01 (`…-0559-guards-that-look-alive.md`): the staged subject the report reader
# narrows its corpus sweeps to. The value is this dispatcher's own validated staged
# set — the paths the planner already refused foreign, untracked and unstaged work
# out of — serialised as JSON, never anything a caller supplied. It is bound at the
# same seam that substitutes `_TARGET_ROOT` into `argv`, and only there.
STAGED_SUBJECT_ENVIRONMENT = "LIFECYCLE_GATE_STAGED_PATHS"
# Toolkit-owned readers execute from the toolkit so they import the reviewed reader
# code, but their lifecycle subject may live in another repository.  Bind that
# distinct artifact root beside the already validated staged subject.
ARTIFACT_TARGET_ROOT_ENVIRONMENT = "LIFECYCLE_GATE_TARGET_ROOT"
# A consumer repository's own integration gate. The toolkit suite below gates this
# checkout only; another repository names its gate in a committed declaration,
# read from HEAD so a staged edit can never authorize itself, and that argv runs
# only for an invocation that opted in to project-supplied execution.
INTEGRATION_GATE_DECLARATION = ".plumbrule/integration-gate.json"
INTEGRATION_GATE_SCHEMA = "plumbrule-integration-gate-v1"
PROJECT_GATE_ENVIRONMENT = "PLUMBRULE_ALLOW_PROJECT_GATE"
#: `start-impl`'s project-execution opt-in for a target's recorded commands. It is
#: the same consent, so a target's own code runs under either spelling.
PACKAGE_SCRIPTS_ENVIRONMENT = "REFRESH_ALLOW_PACKAGE_SCRIPTS"
CONSENT_HINT = (
    "pass --allow-project-gate or --allow-package-scripts, or set "
    f"{PROJECT_GATE_ENVIRONMENT}=1 or {PACKAGE_SCRIPTS_ENVIRONMENT}=1"
)
# LCR-25 (`docs/audits/latest-changes-review-20261004-0902.md#LCR-25`): the toolkit
# version is one fact in three copies, and `tests/test_version_consistency.py` is its
# reader. Held as literals here for the reason `GATE_SCOPE_ENVIRONMENT` is — a
# toolkit-owned executable never imports a `tests` package — and
# `tests/test_lifecycle_gate_dispatch.py` asserts these against that module's own
# patterns and labels, so the two readers cannot drift apart silently.
CHANGELOG_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\] - ", re.MULTILINE)
CLAUDE_CURRENT_VERSION = re.compile(r"^- Version: `(\d+\.\d+\.\d+)`\.$", re.MULTILINE)
VERSION_COPIES = (
    ("version.txt", "version.txt", None),
    ("CHANGELOG.md (newest entry)", "CHANGELOG.md", CHANGELOG_HEADING),
    ("CLAUDE.md (Current state)", "CLAUDE.md", CLAUDE_CURRENT_VERSION),
)


def project_execution_consent() -> str | None:
    """The opt-in admitting a target repository's own code here, or ``None``.

    One consent covers every consumer gate that executes the target's code — a
    declared Python gate, `npm ci` with its lifecycle scripts, the target's audit
    checker and its package scripts — so the operator never approves it twice.
    """

    if os.environ.get(PROJECT_GATE_ENVIRONMENT) == "1":
        return PROJECT_GATE_ENVIRONMENT
    value = os.environ.get(PACKAGE_SCRIPTS_ENVIRONMENT, "").strip().casefold()
    if value in {"1", "true", "yes"}:
        return PACKAGE_SCRIPTS_ENVIRONMENT
    return None


class GatePlan(Protocol):
    disposition: str
    gates: tuple[Any, ...]
    evidence: tuple[Any, ...]
    reasons: tuple[str, ...]
    route: Any

    @property
    def executable(self) -> bool: ...


@dataclass(frozen=True)
class GateCommand:
    argv: tuple[str, ...]
    # These are separate ownership boundaries. ``executable_root`` identifies
    # where the frozen command itself comes from; ``cwd`` identifies the tree
    # whose files a relative command is allowed to inspect. Toolkit-owned
    # readers must never import a target's ``tests`` package; target
    # integrations must never accidentally inspect the installed toolkit.
    cwd: str
    workdir: str = "."
    executable_root: str = str(ROOT)
    # Frozen, code-owned environment overlay. It is part of this table for the
    # same reason `argv` is: it selects what the launched reader runs, and no
    # caller may supply it. Nothing is read from the target tree here.
    env: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class ExecutedGateTranscript:
    """Closed evidence for the fixed command prefix that actually ran.

    ``gate_ids`` and ``argv_sha256`` deliberately stop with the last launched
    command. The complete planned sequence remains on ``plan.gates`` and in
    the separately emitted plan JSON; mixing it into execution evidence would
    falsely claim that fail-stop commands ran.
    """

    gate_ids: tuple[Any, ...]
    argv_sha256: tuple[str, ...]
    launched: int
    exit_codes: tuple[int, ...]


_PYTHON = sys.executable
_SELF = str(ROOT / "tools" / "lifecycle_gate_dispatch.py")
_GUARD = str(ROOT / "references" / "finding_guard.py")
GATE_COMMANDS = MappingProxyType(
    {
        GateId.LOSSLESS: GateCommand(
            (
                _PYTHON,
                _GUARD,
                "check",
                "--root",
                _TARGET_ROOT,
                "--base",
                "HEAD",
            ),
            "toolkit",
        ),
        # OP-01 (`…-0800-gate-readers-run-whole.md`): every reader carries the selector, not just
        # the one split first. The selector is a *question* ("which declared class does this gate
        # want?") and a module that answers nothing runs whole in both gates, so adding it is
        # inert until the module declares, which let the mechanism land in one wave and the six
        # splits proceed in parallel. It also makes the staged-subject binding derivable: a
        # command that asks the question can have its sweeps narrowed.
        #
        # IMPL-5 (round-12 package): split by reader class so neither shard bounds the whole-tree
        # wall clock on its own; `unittest` accepts multiple module names in one invocation, so
        # both shards run under this one gate.
        GateId.FINDING_READER: GateCommand(
            (
                _PYTHON,
                "-m",
                "unittest",
                "tests.test_finding_guard",
                "tests.test_finding_guard_2",
            ),
            "toolkit",
            env=((GATE_SCOPE_ENVIRONMENT, STAGED_ARTIFACT_SCOPE),),
        ),
        GateId.FALSIFIABILITY_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_falsifiable_card_contract"),
            "toolkit",
            env=((GATE_SCOPE_ENVIRONMENT, STAGED_ARTIFACT_SCOPE),),
        ),
        GateId.GOAL_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_goal_loop_contract"),
            "toolkit",
            env=((GATE_SCOPE_ENVIRONMENT, STAGED_ARTIFACT_SCOPE),),
        ),
        GateId.LIGHTWEIGHT_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_lightweight_contract"),
            "toolkit",
            env=((GATE_SCOPE_ENVIRONMENT, STAGED_ARTIFACT_SCOPE),),
        ),
        # OP-02, decided as "keep all three, and say why".
        # `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-02` measured this
        # module running three times for one staged artifact (864 s, 1,508 s and 1,711 s): the
        # authoring agent's self-check, this staged-role gate and the whole-tree gate in
        # `tools/concurrent_test_run.py`.
        #
        # This gate reads neither of the other verdicts and adds no cache, because reuse is
        # forbidden: `references/protected-delivery-evidence.md` `## Whole-block evidence reuse`
        # closes with this gate's exact exception ("Each verifier still stages only its own report
        # and independently runs that report's derived reader; that gate is never reused") and
        # reruns a block on any "live or time-sensitive input", which the index is. The passes
        # also read different subjects: the self-check an editable, usually unstaged report; this
        # gate the exact stage-0 blob; the whole-tree gate a tree after the wave integrates every
        # other worker's commits. "Same verdict on one unchanged tree" was a round in which
        # nothing moved, not a property to assume.
        #
        # What was cut is the cost of a pass, not the number of passes: OP-01 memoises the corpus
        # history walk in `tests/test_report_content_contract.py`, and OP-01 of
        # `…-1405-staged-gate-runs-whole-modules.md` cut it again here. Each test declares which
        # gate runs it; the selector asks for the per-artifact class (the only one that can say
        # anything about a newly staged file) and corpus sweeps and reader-mutation controls stay
        # on the whole-tree gate. A test declaring nothing runs in BOTH, never neither. Measured
        # at `c466267`: 252 tests, 151.4 s, of which 78 account for 126.3 s of the 135.9 s
        # per-test time; this selection runs 192 of them in 18.2 s.
        #
        # IMPL-5 (round-12 package): same split as FINDING_READER above;
        # `docs/audits/pragmatic-review-report-v73.md#CR-01` split `_2` once more by whole
        # TestCase into `_3`, and every test still runs once under this one gate.
        GateId.REPORT_READER: GateCommand(
            (
                _PYTHON,
                "-m",
                "unittest",
                "tests.test_report_content_contract",
                "tests.test_report_content_contract_2",
                "tests.test_report_content_contract_3",
            ),
            "toolkit",
            env=((GATE_SCOPE_ENVIRONMENT, STAGED_ARTIFACT_SCOPE),),
        ),
        GateId.REVIEW_CYCLE_READER: GateCommand(
            (
                _PYTHON,
                "-m",
                "unittest",
                "tests.test_review_cycle_change_brief_contract",
            ),
            "toolkit",
            env=((GATE_SCOPE_ENVIRONMENT, STAGED_ARTIFACT_SCOPE),),
        ),
        # OP-03 (round-14 package, `F-56`): a staged guide was admitted without running the one
        # reader that reconciles a card's `#### Scope` against its `**Gate reader:**` field, so
        # the defect reached a committed, unrepairable artifact. The reader joins the gate
        # `StagedRole.GUIDE_PACKAGE` selects as a second WHOLE MODULE beside the runtime reader
        # (round 12's shard shape). A qualified `Class.test` target was measured and rejected:
        # every derivation over this table (`_markdown_reader_modules`, `gate_reader_modules`)
        # imports a module name read out of `argv`, and a class path is not importable. The
        # module's own declared gate classes, not a narrower `argv`, keep it off an unrelated
        # staged role.
        GateId.RUNTIME_READER: GateCommand(
            (
                _PYTHON,
                "-m",
                "unittest",
                "tests.test_runtime_execution_contract",
                "tests.test_gate_reader_scope_contract",
            ),
            "toolkit",
            env=((GATE_SCOPE_ENVIRONMENT, STAGED_ARTIFACT_SCOPE),),
        ),
        GateId.PYTHON_INTEGRATION: GateCommand(
            (_PYTHON, _SELF, "--internal-python-integration", "--root", _TARGET_ROOT),
            "target",
        ),
        GateId.SHELL_INTEGRATION: GateCommand(
            (_PYTHON, _SELF, "--internal-shell-integration", "--root", _TARGET_ROOT),
            "target",
        ),
        GateId.NODE_INTEGRATION: GateCommand(
            (_PYTHON, _SELF, "--internal-node-integration", "--root", _TARGET_ROOT),
            "target",
        ),
    }
)


class DispatchRefused(RuntimeError):
    pass


Run = Callable[..., Any]


def _staged_subject_json(staged_paths: Sequence[str]) -> str:
    """Serialise the validated staged set for the report reader, or refuse.

    The planner has already rejected foreign, untracked and unstaged paths, so this
    only re-asserts the shape the reader is willing to parse: relative, non-escaping
    POSIX paths. A path that fails it ends the dispatch rather than being dropped —
    a silently shortened subject would narrow a sweep onto less than was staged.
    """

    for path in staged_paths:
        pure = PurePosixPath(path)
        if (
            not path
            or path != path.strip()
            or "\\" in path
            or pure.is_absolute()
            or ".." in pure.parts
            or "." in pure.parts
        ):
            raise DispatchRefused(f"staged subject path is not safe to bind: {path!r}")
    return json.dumps(sorted(set(staged_paths)), separators=(",", ":"))


def consumer_core_plan(plan: Any, target_root: Path) -> Any:
    """Narrow a consumer repository's lifecycle gates to `GateId.LOSSLESS`.

    Consumer repositories should validate staged lifecycle integrity through
    `finding_guard.py check` without running the toolkit's self-audit unittest
    reader suites. Toolkit self-development (``target_root == ROOT``) stays
    untouched; non-lifecycle integration gates are preserved alongside
    `GateId.LOSSLESS` while redundant reader gates are dropped.
    """

    if not plan.executable or target_root.resolve() == ROOT.resolve():
        return plan
    reader_gates = {
        GateId.FINDING_READER,
        GateId.FALSIFIABILITY_READER,
        GateId.GOAL_READER,
        GateId.LIGHTWEIGHT_READER,
        GateId.REPORT_READER,
        GateId.REVIEW_CYCLE_READER,
        GateId.RUNTIME_READER,
    }
    if GateId.LOSSLESS not in plan.gates:
        return plan
    narrowed = tuple(gate for gate in plan.gates if gate not in reader_gates)
    if narrowed == plan.gates or not narrowed:
        return plan
    return replace(plan, gates=narrowed)


def _with_staged_source_proxy_reader(plan: Any) -> Any:
    """Add the staged source sweep that runs ``proxy_reading_defects``.

    The planner's role map stays the source of the ordinary gate set. Source
    reports also need the falsifiability reader, though, because that reader's
    staged test is the only caller that checks each report row's proxy reading.
    Enriching the executable plan here keeps the check prospective and leaves
    the committed planner contract unchanged.
    """

    if (
        not plan.executable
        or GateId.FALSIFIABILITY_READER in plan.gates
        or not any(item.role.value == StagedRole.SOURCE.value for item in plan.evidence)
    ):
        return plan
    gates = list(plan.gates)
    insert_at = next(
        (index for index, gate in enumerate(gates) if gate is GateId.REPORT_READER),
        len(gates),
    )
    gates.insert(insert_at, GateId.FALSIFIABILITY_READER)
    return replace(plan, gates=tuple(gates))


def commands_for_gate_ids(
    gates: Iterable[Any],
    target_root: Path | None = None,
    staged_paths: Sequence[str] = (),
) -> tuple[GateCommand, ...]:
    """Validate and bind the whole set before returning any command.

    The table is closed and toolkit-owned. ``target_root`` and ``staged_paths`` are the only
    values substituted into it, and only for commands that explicitly receive target or staged
    identity; the defaults keep the in-process API usable without a staged repository.

    ``staged_paths`` reaches every command that **declares the scope selector**, through `env`,
    not `argv`: `_argv_sha256` digests `argv` alone, so the executed-gate transcript is unchanged
    by this binding and by the six selector overlays beside it, deliberately.

    OP-01 (`…-0800-gate-readers-run-whole.md`): the binding used to read ``if gate is
    GateId.REPORT_READER``, a named exception that made the seventh reader special. It is derived
    now: a command asking which declared class the gate wants can have its sweeps narrowed to the
    staged subject. No gate is named, so deleting a gate's name cannot change which commands are
    bound.
    """

    resolved: list[Any] = []
    for gate in gates:
        if type(gate) is not GateId:
            raise DispatchRefused(f"gate ID is not a closed GateId: {gate!r}")
        if gate in resolved:
            raise DispatchRefused(f"duplicate gate ID {gate.value!r}")
        resolved.append(gate)
    if not resolved:
        raise DispatchRefused("missing gate IDs")
    missing = [gate.value for gate in resolved if gate not in GATE_COMMANDS]
    if missing:
        raise DispatchRefused("unmapped gate ID(s): " + ", ".join(missing))
    target = (target_root or Path.cwd()).resolve()
    subject = _staged_subject_json(staged_paths) if staged_paths else None
    bound: list[GateCommand] = []
    for gate in resolved:
        command = GATE_COMMANDS[gate]
        argv = tuple(
            str(target) if part == _TARGET_ROOT else part for part in command.argv
        )
        env = command.env
        if target_root is not None and any(
            name == GATE_SCOPE_ENVIRONMENT for name, _ in env
        ):
            env = env + ((ARTIFACT_TARGET_ROOT_ENVIRONMENT, str(target)),)
        if subject is not None and any(
            name == GATE_SCOPE_ENVIRONMENT for name, _ in env
        ):
            env = env + ((STAGED_SUBJECT_ENVIRONMENT, subject),)
        bound.append(
            GateCommand(
                argv,
                command.cwd,
                command.workdir,
                command.executable_root,
                env,
            )
        )
    return tuple(bound)


def _argv_sha256(command: GateCommand) -> str:
    """Digest a closed argv tuple without ever turning it into a shell string."""

    encoded = json.dumps(list(command.argv), separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def executed_gate_transcript(
    plan: GatePlan, results: Sequence[Any], target_root: Path | None = None
) -> ExecutedGateTranscript:
    """Bind executed, fixed commands to their ordered IDs and exit statuses.

    This is intentionally unavailable for ``gate-plan``.  It is evidence for a
    prospective shadow only after ``dispatch_plan`` returned its subprocess
    results; it does not decide admission or a default route.
    """

    if not plan.executable:
        detail = "; ".join(plan.reasons) or plan.disposition
        raise DispatchRefused(f"cannot transcribe refused staged gate plan: {detail}")
    commands = commands_for_gate_ids(plan.gates, target_root)
    if plan.gates[0] is not GateId.LOSSLESS:
        raise DispatchRefused(
            "executed gate transcript must start with mandatory lossless"
        )
    if not results or len(results) > len(commands):
        raise DispatchRefused("executed gate results do not match the closed plan")
    try:
        exit_codes = tuple(int(result.returncode) for result in results)
    except (AttributeError, TypeError, ValueError) as error:
        raise DispatchRefused(
            "executed gate result has no integer return code"
        ) from error
    if any(code != 0 for code in exit_codes[:-1]):
        raise DispatchRefused(
            "executed gate transcript continued after a failing command"
        )
    if len(results) < len(commands) and exit_codes[-1] == 0:
        raise DispatchRefused(
            "executed gate transcript stopped before a successful plan ended"
        )
    executed_gates = tuple(plan.gates[: len(results)])
    return ExecutedGateTranscript(
        gate_ids=executed_gates,
        # Hash the frozen installed-toolkit command templates. The target root
        # is runtime identity substituted into argv at launch, but is not
        # repeated in the observer schema; the parser can therefore verify the
        # hashes without guessing the target path from its own cwd.
        argv_sha256=tuple(_argv_sha256(GATE_COMMANDS[gate]) for gate in executed_gates),
        launched=len(results),
        exit_codes=exit_codes,
    )


def _executed_gate_observer_line(transcript: ExecutedGateTranscript) -> str:
    """Return the one tagged observation emitted after actual dispatch only."""

    payload = {
        "argv_sha256": list(transcript.argv_sha256),
        "component": "lifecycle-gate-dispatch",
        "exit_codes": list(transcript.exit_codes),
        "gate_ids": [str(gate) for gate in transcript.gate_ids],
        "launched": transcript.launched,
        "schema": OPTIMIZATION_OBSERVER_SCHEMA,
    }
    return OPTIMIZATION_OBSERVER_PREFIX + json.dumps(
        payload, separators=(",", ":"), sort_keys=True
    )


def parse_executed_gate_observer_line(line: str) -> ExecutedGateTranscript:
    """Validate one exact V3 observer line against the code-owned argv table."""

    if not line.startswith(OPTIMIZATION_OBSERVER_PREFIX):
        raise DispatchRefused("not an optimization-observer-v3 line")
    payload_text = line[len(OPTIMIZATION_OBSERVER_PREFIX) :]
    try:
        payload = json.loads(payload_text)
    except json.JSONDecodeError as error:
        raise DispatchRefused("optimization observer JSON is malformed") from error
    expected_keys = {
        "argv_sha256",
        "component",
        "exit_codes",
        "gate_ids",
        "launched",
        "schema",
    }
    if (
        type(payload) is not dict
        or set(payload) != expected_keys
        or payload.get("schema") != OPTIMIZATION_OBSERVER_SCHEMA
        or payload.get("component") != "lifecycle-gate-dispatch"
        or payload_text != json.dumps(payload, separators=(",", ":"), sort_keys=True)
    ):
        raise DispatchRefused(
            "optimization observer line is not the exact closed schema"
        )
    raw_ids = payload["gate_ids"]
    if type(raw_ids) is not list:
        raise DispatchRefused("optimization observer gate_ids are malformed")
    try:
        gates = tuple(GateId(value) for value in raw_ids)
    except (TypeError, ValueError) as error:
        raise DispatchRefused(
            "optimization observer names a non-closed GateId"
        ) from error
    if len(gates) != len(set(gates)) or not gates:
        raise DispatchRefused("optimization observer GateIds are empty or duplicate")
    if gates[0] is not GateId.LOSSLESS:
        raise DispatchRefused(
            "optimization observer must start with mandatory lossless"
        )
    expected_hashes = tuple(_argv_sha256(GATE_COMMANDS[gate]) for gate in gates)
    raw_hashes = payload["argv_sha256"]
    if (
        type(raw_hashes) is not list
        or tuple(raw_hashes) != expected_hashes
        or any(type(digest) is not str for digest in raw_hashes)
    ):
        raise DispatchRefused(
            "optimization observer argv hashes do not bind closed commands"
        )
    launched = payload["launched"]
    raw_exit_codes = payload["exit_codes"]
    if (
        type(launched) is not int
        or launched != len(gates)
        or type(raw_exit_codes) is not list
        or len(raw_exit_codes) != launched
        or any(type(code) is not int for code in raw_exit_codes)
    ):
        raise DispatchRefused(
            "optimization observer launch or exit facts are malformed"
        )
    exit_codes = tuple(raw_exit_codes)
    if any(code != 0 for code in exit_codes[:-1]):
        raise DispatchRefused(
            "optimization observer exit facts contradict fail-stop dispatch"
        )
    return ExecutedGateTranscript(gates, expected_hashes, launched, exit_codes)


def _physical_output_lines(output: str) -> Iterable[str]:
    """Yield CRLF, CR, or LF process-output records with terminators intact."""

    start = 0
    index = 0
    while index < len(output):
        if output[index] == "\r":
            end = index + 1
            if end < len(output) and output[end] == "\n":
                end += 1
            yield output[start:end]
            start = end
            index = end
        elif output[index] == "\n":
            end = index + 1
            yield output[start:end]
            start = end
            index = end
        else:
            index += 1
    if start < len(output):
        yield output[start:]


def split_executed_gate_observer_output(
    output: str,
) -> tuple[str, ExecutedGateTranscript]:
    """Strip exactly one canonical dispatcher observer record from stdout.

    Everything other than the one record stays byte-for-byte intact, including
    its original line ending. A tagged lookalike is not ordinary output: it is
    refused so a collector cannot hide a malformed or duplicate observation.
    """

    retained: list[str] = []
    transcripts: list[ExecutedGateTranscript] = []
    for line in _physical_output_lines(output):
        body = line.rstrip("\r\n")
        if not body.startswith(OPTIMIZATION_OBSERVER_PREFIX):
            retained.append(line)
            continue
        try:
            transcripts.append(parse_executed_gate_observer_line(body))
        except DispatchRefused as error:
            raise DispatchRefused(
                "optimization observer output contains a malformed tagged line"
            ) from error
    if len(transcripts) != 1:
        raise DispatchRefused(
            "expected exactly one canonical optimization-observer-v3 line; "
            f"found {len(transcripts)}"
        )
    return "".join(retained), transcripts[0]


def _held_run(argv: Sequence[str], **options: Any) -> subprocess.CompletedProcess[Any]:
    """`subprocess.run`'s shape, through `host_gate_lock.spawn`, for a holder's gate.

    `subprocess.run` answers a stop by killing its child at once; a holder must
    end its gate first, within `host_gate_lock.STOP_GRACE_SECONDS`.
    """

    options.pop("check", None)
    options.pop("shell", None)
    return subprocess.CompletedProcess(
        list(argv), host_gate_lock.spawn(argv, **options)
    )


def _plan_run(argv: Sequence[str], **options: Any) -> subprocess.CompletedProcess[Any]:
    """`_held_run` for a plan command, which may itself be a holder.

    `subprocess.run` would kill an integration holder 0.25 s after a Ctrl-C,
    releasing its lock while its gate still stops; the longer launcher grace
    lets that holder end its gate first.
    """

    options.pop("check", None)
    options.pop("shell", None)
    return subprocess.CompletedProcess(
        list(argv),
        host_gate_lock.spawn(
            argv, grace=host_gate_lock.LAUNCHER_GRACE_SECONDS, **options
        ),
    )


def _gate_cwd(command: GateCommand, root: Path) -> Path:
    if command.executable_root != str(ROOT):
        raise DispatchRefused(
            "gate command executable is not owned by the installed toolkit"
        )
    if command.cwd not in {"toolkit", "target"}:
        raise DispatchRefused(f"gate command has unknown cwd owner: {command.cwd}")
    base = ROOT if command.cwd == "toolkit" else root
    return (base / command.workdir).resolve()


def _reader_batch_key(command: GateCommand) -> tuple[Any, ...] | None:
    """What a staged-artifact reader shares with its neighbours, else ``None``.

    Only an `argv[0] -m unittest MODULE...` command that asks for the
    staged-artifact class and runs from the toolkit can share a child: the
    bound environment and working directory are the whole of what one child
    can hold in common.
    """

    if (
        command.cwd == "toolkit"
        and dict(command.env).get(GATE_SCOPE_ENVIRONMENT) == STAGED_ARTIFACT_SCOPE
        and command.argv[1:3] == ("-m", "unittest")
        and len(command.argv) > 3
    ):
        return (command.argv[0], command.workdir, command.env)
    return None


def _batch_statuses(status_file: Path, gates: int) -> list[int]:
    """The statuses the child reported, or ``[]`` for anything but a clean list."""

    try:
        reported = json.loads(status_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if (
        not isinstance(reported, list)
        or len(reported) > gates
        or not all(type(value) is int for value in reported)
    ):
        return []
    # The child stops at its first failure, so nothing reported after one counts.
    for index, value in enumerate(reported):
        if value:
            return reported[: index + 1]
    return reported


_RAN_LINE = rb"(?m)^Ran [^\r\n]*\btests?[^\r\n]*"


def _captured_bytes(value: Any) -> bytes:
    return value if isinstance(value, bytes) else b""


def _read_capture(stream: Any) -> bytes:
    stream.flush()
    stream.seek(0)
    return bytes(stream.read())


def _captured_call(
    runner: Run, argv: Sequence[str], **options: Any
) -> subprocess.CompletedProcess[Any]:
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            result = runner(argv, stdout=out, stderr=err, **options)
        except subprocess.TimeoutExpired as error:
            error.__dict__["captured_output"] = (_read_capture(out), _read_capture(err))
            raise
        return subprocess.CompletedProcess(
            argv, result.returncode, _read_capture(out), _read_capture(err)
        )


def _run_reader_batch(
    group: Sequence[GateCommand], root: Path, runner: Run
) -> list[subprocess.CompletedProcess[Any]]:
    """Run consecutive staged-artifact readers in one child interpreter.

    The child reports one status per gate it ran in a file this parent names,
    never on a stream a reader writes to. A gate the child was running when it
    ended without a status never reads as 0.
    """

    first = group[0]
    with tempfile.TemporaryDirectory(prefix="plumbrule-reader-batch-") as scratch:
        status_file = Path(scratch) / "statuses.json"
        argv = (
            first.argv[0],
            _SELF,
            "--internal-reader-batch",
            str(status_file),
            *(",".join(command.argv[3:]) for command in group),
        )
        child = runner(
            argv,
            cwd=_gate_cwd(first, root),
            shell=False,
            check=False,
            env={**os.environ, **dict(first.env)},
        )
        statuses = _batch_statuses(status_file, len(group))
    child_status = int(child.returncode)
    if len(statuses) < len(group) and not (statuses and statuses[-1]):
        statuses.append(child_status or 1)
    elif len(statuses) == len(group) and not statuses[-1] and child_status:
        statuses[-1] = child_status
    results: list[subprocess.CompletedProcess[Any]] = [
        subprocess.CompletedProcess(command.argv, status)
        for command, status in zip(group, statuses, strict=False)
    ]
    if isinstance(getattr(child, "stdout", None), bytes):
        ran = re.findall(_RAN_LINE, child.stdout + child.stderr)
        for result, line in zip(results, ran, strict=False):
            result.stdout = line
        for result in results:
            if result.returncode:
                result.stdout, result.stderr = child.stdout, child.stderr
                break
    return results


def _run_fixed(
    commands: Sequence[GateCommand],
    root: Path,
    runner: Run = subprocess.run,
    *,
    capture_output: bool = False,
) -> tuple[Any, ...]:
    # Only this module's own process runners batch: an injected runner receives
    # one call per command, exactly as it was written to.
    batching = any(runner is default for default in _BATCHING_RUNNERS)
    if capture_output and batching:
        runner = functools.partial(_captured_call, runner)
    if batching:
        for command in commands:
            _gate_cwd(command, root)
    results: list[Any] = []
    index = 0
    while index < len(commands):
        end = index + 1
        key = _reader_batch_key(commands[index]) if batching else None
        while key is not None and end < len(commands):
            if _reader_batch_key(commands[end]) != key:
                break
            end += 1
        if end - index > 1:
            results.extend(_run_reader_batch(commands[index:end], root, runner))
        else:
            command = commands[index]
            cwd = _gate_cwd(command, root)
            if command.env:
                result = runner(
                    command.argv,
                    cwd=cwd,
                    shell=False,
                    check=False,
                    env={**os.environ, **dict(command.env)},
                )
            else:
                result = runner(command.argv, cwd=cwd, shell=False, check=False)
            results.append(result)
        index = end
        if int(results[-1].returncode) != 0:
            break
    return tuple(results)


def mixed_lifecycle_roles(plan: GatePlan) -> tuple[tuple[str, str], ...]:
    """`(path, role)` for every staged lifecycle artifact when roles are mixed.

    IV-21 (`…-1818-…-2044.md`): `16aa807` carries one `docs/audits/` source report
    beside a `docs/impl-guides/` implementation report of a different lineage, in
    one commit, against CLAUDE.md's own "staging no unrelated work". That
    convention had no reader. Cardinality is not the defect — two artifacts of the
    same role are one round's work — so this reports only role mixing, and an
    empty tuple whenever the staged set resolves to at most one lifecycle role.
    """

    named = tuple(
        (item.path, item.role.value)
        for item in plan.evidence
        if item.role in LIFECYCLE_ROLES
    )
    if len({role for _, role in named}) < 2:
        return ()
    return tuple(sorted(named))


def dispatch_plan(
    root: Path,
    plan: GatePlan,
    runner: Run = _plan_run,
    *,
    capture_output: bool = False,
) -> tuple[Any, ...]:
    """Run a directly derived plan; refused evidence starts no subprocess."""

    if not plan.executable:
        detail = "; ".join(plan.reasons) or plan.disposition
        raise DispatchRefused(f"staged gate plan refused: {detail}")
    mixed = mixed_lifecycle_roles(plan)
    if mixed:
        raise DispatchRefused(
            "staged set mixes lifecycle roles: "
            + ", ".join(f"{path} -> {role}" for path, role in mixed)
        )
    commands = commands_for_gate_ids(
        plan.gates, root, tuple(item.path for item in plan.evidence)
    )
    return _run_fixed(
        commands,
        root.resolve(),
        runner,
        capture_output=capture_output or _CAPTURE_EXECUTION,
    )


def dispatch_staged(
    root: Path,
    requested_paths: Sequence[str] | None = None,
    runner: Run = subprocess.run,
) -> tuple[GatePlan, tuple[Any, ...]]:
    plan = _with_staged_source_proxy_reader(
        derive_staged_gate_plan(root, requested_paths)
    )
    return plan, dispatch_plan(root, plan, runner)


def _emit_execution(
    plan: GatePlan, results: Sequence[Any], failure: BaseException | None = None
) -> None:
    output = getattr(failure, "captured_output", ())
    for gate, result in zip(plan.gates, results, strict=False):
        streams = [
            _captured_bytes(getattr(result, k, None)) for k in ("stdout", "stderr")
        ]
        if result.returncode:
            output = streams
            break
        ran = re.search(_RAN_LINE, b"".join(streams))
        print(f"{gate.value}: {ran.group().decode()}" if ran else gate.value)
    for stream, value in zip((sys.stdout, sys.stderr), output, strict=False):
        if value:
            stream.flush()
            stream.buffer.write(value)
            stream.flush()


_PYTHON_BLOCK = (
    GateCommand(
        (
            _PYTHON,
            str(ROOT / "tools" / "concurrent_test_run.py"),
        ),
        "toolkit",
    ),
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "report",
            "--include=references/finding_guard.py",
            "--fail-under=91",
        ),
        "toolkit",
    ),
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "report",
            "--include=tools/*",
            "--fail-under=83",
        ),
        "toolkit",
    ),
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "report",
            "--include=references/scratch_workspace.py",
            "--fail-under=83",
        ),
        "toolkit",
    ),
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "report",
            "--include=references/review-cycle-phase-contract.py",
            "--fail-under=85",
        ),
        "toolkit",
    ),
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "report",
            "--include=references/learning_report_guard.py",
            "--fail-under=95",
        ),
        "toolkit",
    ),
    GateCommand((_PYTHON, str(ROOT / "tools" / "skill_payload_budget.py")), "toolkit"),
    GateCommand((_PYTHON, "-m", "ruff", "format", "--check", "."), "toolkit"),
    GateCommand((_PYTHON, "-m", "ruff", "check", "."), "toolkit"),
    GateCommand((_PYTHON, "-m", "mypy"), "toolkit"),
)


def _internal_python(root: Path) -> int:
    # `_PYTHON_BLOCK` is this checkout's own suite: every command in it runs with
    # the toolkit as its cwd, so for any other root it would return the toolkit's
    # PASS — measured at ~20 minutes for Asystent's a714ccd, which then committed
    # past the cancelled run. Ownership is decided by resolved path alone.
    if root.resolve() == ROOT:
        return host_gate_lock.call(
            f"the toolkit's Python integration block in {ROOT}",
            lambda: _python_block_status(root),
        )
    return _consumer_python(root)


def _python_block_status(root: Path) -> int:
    results = _run_fixed(_PYTHON_BLOCK, root, _held_run)
    if not results:
        return 1
    status = int(results[-1].returncode)
    if status < 0:
        print(
            f"python integration stopped: {' '.join(results[-1].args)} was "
            f"terminated by signal {-status}",
            file=sys.stderr,
        )
        return 128 - status
    return status


def _consumer_python(root: Path) -> int:
    """Gate a consumer's executable and unknown paths with what it owns.

    Retained evidence programs are validated without being executed; every other
    such path belongs to the consumer's own declared gate. Never the toolkit suite,
    and never exit 0 unless every partition passed.
    """

    plan = derive_staged_gate_plan(root)
    entries, status_errors = _GUARD_MODULE._staged_status(root)
    reasons = (*plan.reasons, *status_errors)
    if not plan.executable or reasons:
        detail = "; ".join(reasons) or plan.disposition
        print(
            f"python integration refused: cannot derive the staged subject of {root}: "
            f"{detail}",
            file=sys.stderr,
        )
        return 2
    programs: list[str] = []
    gated: set[str] = set()
    for item in plan.evidence:
        if item.role not in (
            StagedRole.EXECUTABLE,
            StagedRole.UNKNOWN,
        ) or _GUARD_MODULE._lifecycle_path(item.path):
            continue
        if (
            item.role is StagedRole.EXECUTABLE
            and item.change != "deleted"
            and _GUARD_MODULE._EVIDENCE_TREE_PATH.fullmatch(item.path)
        ):
            programs.append(item.path)
        else:
            gated.add(item.path)
    for entry in entries:
        source = entry.source_path
        if (
            entry.index not in (" ", "?")
            and source is not None
            and not _GUARD_MODULE._lifecycle_path(source)
            and _GUARD_MODULE._fallback_role(source)
            in (StagedRole.EXECUTABLE, StagedRole.UNKNOWN)
        ):
            gated.add(source)
    valid = [_validate_retained_program(root, path) for path in programs]
    if not all(valid):
        return 2
    if gated:
        return _run_declared_gate(root, sorted(gated))
    if not programs:
        print(
            f"python integration skipped: {root} stages no executable or unknown path"
        )
    return 0


def _retained_program_kind(path: str, content: str) -> str:
    """``python``, ``shell``, or the unvalidated kind a non-pass names."""

    suffixes = [suffix.casefold() for suffix in PurePosixPath(path).suffixes[-2:]]
    if ".py" in suffixes:
        return "python"
    if ".sh" in suffixes or ".bash" in suffixes:
        return "shell"
    if any(suffix in _GUARD_MODULE._PROGRAM_TEXT_SUFFIXES for suffix in suffixes):
        # The name already says which program this is (`probe.ts.txt`); bytes
        # that also happen to parse as Python do not make it a Python program.
        return "".join(suffixes)
    first = content.lstrip("\ufeff").partition("\n")[0]
    if first.startswith("#!"):
        names = [PurePosixPath(word).name for word in first[2:].split()[:2]]
        if names[:1] == ["env"]:
            names = names[1:]
        interpreter = names[0] if names else ""
        if interpreter in {"sh", "bash"}:
            return "shell"
        if interpreter.startswith("python"):
            return "python"
        return f"#!{interpreter}"
    # The planner's own shell reading comes first: `set -eu` also parses as the
    # Python expression `set - eu`, and compiling it would validate nothing.
    if _GUARD_MODULE._shell_script(content):
        return "shell"
    try:
        ast.parse(content)
    except (SyntaxError, ValueError, RecursionError):
        pass
    else:
        if _GUARD_MODULE._retained_script(content):
            return "python"
    return "".join(suffixes) or "without a suffix"


def _validate_retained_program(root: Path, path: str) -> bool:
    """Compile or ``bash -n`` one staged retained program; never execute it."""

    content, error = _GUARD_MODULE._index_text(root, path)
    if error or content is None:
        print(
            f"retained program invalid: {path}: {error or 'staged blob unreadable'}",
            file=sys.stderr,
        )
        return False
    kind = _retained_program_kind(path, content)
    if kind == "python":
        try:
            compile(content, path, "exec", dont_inherit=True)
        except SyntaxError as failure:
            print(
                f"retained program invalid: {path}: python compile failed at line "
                f"{failure.lineno}: {failure.msg}",
                file=sys.stderr,
            )
            return False
        except (ValueError, RecursionError, MemoryError) as failure:
            print(
                f"retained program invalid: {path}: python compile failed: {failure}",
                file=sys.stderr,
            )
            return False
        print(f"retained program valid: {path} (python compile)")
        return True
    if kind == "shell":
        # `-n` reads without executing; the startup-file surface is closed too.
        environment = {
            name: value
            for name, value in os.environ.items()
            if name not in {"BASH_ENV", "ENV"}
        }
        try:
            checked = subprocess.run(
                ("bash", "--noprofile", "--norc", "-n"),
                input=content.encode("utf-8"),
                cwd=root,
                env=environment,
                capture_output=True,
                check=False,
                shell=False,
                timeout=60,
            )
        except (OSError, subprocess.TimeoutExpired) as failure:
            print(
                f"retained program invalid: {path}: bash -n did not finish: {failure}",
                file=sys.stderr,
            )
            return False
        if checked.returncode:
            print(
                f"retained program invalid: {path}: bash -n exited {checked.returncode}",
                file=sys.stderr,
            )
            detail = checked.stderr.decode("utf-8", "replace").strip()
            if detail:
                print(detail, file=sys.stderr)
            return False
        print(f"retained program valid: {path} (bash -n)")
        return True
    print(
        f"retained program not validated: {path}: no validator for retained "
        f"program kind {kind!r}",
        file=sys.stderr,
    )
    return False


def _declared_integration_gate(root: Path) -> tuple[str, ...] | None:
    """The argv a consumer commits in its declaration at HEAD, or ``None``.

    Only HEAD's tree is read — never the index or the worktree — so a staged edit
    of the declaration cannot authorize the commit it rides in. A read failure is
    ``DispatchRefused``; a malformed declaration is ``ValueError`` naming why.
    """

    git = _GUARD_MODULE._git
    head = git(root, "rev-parse", "--verify", "--quiet", "HEAD")
    if isinstance(head, str):
        raise DispatchRefused(head)
    if head.returncode:
        return None
    listed = git(root, "ls-tree", "-z", "HEAD", "--", INTEGRATION_GATE_DECLARATION)
    if isinstance(listed, str):
        raise DispatchRefused(listed)
    if listed.returncode:
        raise DispatchRefused(f"cannot list HEAD: {listed.stderr.strip()}")
    records = [record for record in listed.stdout.split("\0") if record]
    if not records:
        return None
    fields = records[0].partition("\t")[0].split()
    if (
        len(records) != 1
        or len(fields) != 3
        or fields[1] != "blob"
        or fields[0] not in {"100644", "100755"}
    ):
        raise ValueError("the declaration is not committed as a regular file")
    shown = git(root, "cat-file", "blob", fields[2])
    if isinstance(shown, str):
        raise DispatchRefused(shown)
    if shown.returncode:
        raise DispatchRefused(f"cannot read the declaration: {shown.stderr.strip()}")
    try:
        data = json.loads(
            shown.stdout,
            object_pairs_hook=round_evidence._unique_json_object,
            parse_constant=round_evidence._refuse_constant,
        )
    except (ValueError, RecursionError) as error:
        raise ValueError(f"the declaration is not JSON: {error}") from error
    if not isinstance(data, dict) or set(data) != {"schema", "argv", "reason"}:
        raise ValueError(
            "the declaration must be an object of exactly schema, argv and reason"
        )
    if data["schema"] != INTEGRATION_GATE_SCHEMA:
        raise ValueError(f"schema must be {INTEGRATION_GATE_SCHEMA}")
    argv = data["argv"]
    if (
        not isinstance(argv, list)
        or not argv
        or not all(isinstance(part, str) and part and "\0" not in part for part in argv)
    ):
        raise ValueError("argv must be a non-empty list of non-empty strings")
    if not isinstance(data["reason"], str) or not data["reason"].strip():
        raise ValueError("reason must be a non-empty string")
    return tuple(argv)


def _run_declared_gate(root: Path, paths: Sequence[str]) -> int:
    subject = ", ".join(paths)
    try:
        argv = _declared_integration_gate(root)
    except DispatchRefused as error:
        print(
            f"python integration refused: cannot read {INTEGRATION_GATE_DECLARATION} "
            f"at HEAD: {error}",
            file=sys.stderr,
        )
        return 2
    except ValueError as error:
        print(
            f"python integration refused: {INTEGRATION_GATE_DECLARATION} at HEAD is "
            f"malformed: {error}",
            file=sys.stderr,
        )
        return 2
    if argv is None:
        print(
            f"python integration not gated: {root} commits no "
            f"{INTEGRATION_GATE_DECLARATION} at HEAD for {subject}; the toolkit suite "
            "never gates another repository, and bytes gated elsewhere commit through "
            "--commit-index",
            file=sys.stderr,
        )
        return 2
    declared = json.dumps(list(argv))
    if project_execution_consent() is None:
        print(
            f"python integration not gated: {root} declares {declared} in "
            f"{INTEGRATION_GATE_DECLARATION}, but this invocation did not opt in to "
            f"project execution; {CONSENT_HINT}",
            file=sys.stderr,
        )
        return 2
    print(
        f"python integration: running the declared gate {declared} in {root} "
        f"for {subject}",
        flush=True,
    )
    return host_gate_lock.call(
        f"the declared gate {declared} in {root}",
        lambda: _declared_gate_status(root, argv, declared),
    )


def _declared_gate_status(root: Path, argv: Sequence[str], declared: str) -> int:
    try:
        result = _held_run(argv, cwd=root)
    except (OSError, ValueError) as error:
        print(
            f"python integration refused: the declared gate {declared} could not "
            f"start: {error}",
            file=sys.stderr,
        )
        return 2
    status = int(result.returncode)
    if status == 0:
        return 0
    outcome = (
        f"exited {status}" if status > 0 else f"was terminated by signal {-status}"
    )
    print(
        f"python integration failed: the declared gate {declared} {outcome}",
        file=sys.stderr,
    )
    return status if status > 0 else 2


def _tracked_shell_paths(root: Path) -> tuple[tuple[str, ...], str | None]:
    listed = subprocess.run(
        (
            "git",
            "-c",
            "core.fsmonitor=false",
            "-c",
            f"core.hooksPath={os.devnull}",
            "-C",
            str(root),
            "ls-files",
            "-z",
            "--",
            "*.sh",
        ),
        check=False,
        capture_output=True,
        shell=False,
    )
    if listed.returncode:
        return (), listed.stderr.decode("utf-8", "replace").strip()
    return tuple(os.fsdecode(path) for path in listed.stdout.split(b"\0") if path), None


def _internal_shell(root: Path) -> int:
    paths, error = _tracked_shell_paths(root)
    if error:
        print(f"shell integration refused: {error}", file=sys.stderr)
        return 1
    if not paths:
        return 0
    result = subprocess.run(
        ("shellcheck", "--severity=error", "--", *paths),
        cwd=root,
        check=False,
        shell=False,
    )
    return int(result.returncode)


def _node_project_root(root: Path) -> Path | None:
    """Return the target root when it contains the Node gate's subject.

    Existence is the only admission check here. A malformed manifest still reaches
    ``npm ci`` and fails as a Node gate result instead of being mistaken for an
    absent project.
    """

    return root if (root / "package.json").is_file() else None


def _npm_audit(root: Path) -> int:
    # `root` is the target repository this dispatch runs against — sometimes this
    # toolkit's own tree, sometimes an external one — never a fixed subdirectory of
    # it. This used to hardcode `design-prototype/tools`, the one Node project this
    # toolkit's own tree happened to carry; that subproject moved to its own
    # repository in round 13
    # (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`), so
    # the hardcoded path could never again resolve to a real Node project in any
    # target this dispatcher runs against. A target repository's own Node project
    # lives at its own root, the same convention `npm ci`/`npm test` already assume.
    node_root = root
    with tempfile.TemporaryDirectory(prefix="lifecycle-gate-audit-") as directory:
        evidence = Path(directory)
        raw = evidence / "audit.raw.json"
        stderr_path = evidence / "audit.stderr.log"
        status_path = evidence / "audit.status"
        normalized = evidence / "audit.normalized.json"
        with raw.open("wb") as stdout, stderr_path.open("wb") as stderr:
            audit = subprocess.run(
                ("npm", "audit", "--json"),
                cwd=node_root,
                stdout=stdout,
                stderr=stderr,
                check=False,
                shell=False,
            )
        status_path.write_text(f"{audit.returncode}\n", encoding="utf-8")
        policy = subprocess.run(
            (
                "node",
                "quality/check-npm-audit.js",
                str(raw),
                "--stderr",
                str(stderr_path),
                "--exit-status",
                str(status_path),
                "--normalized-output",
                str(normalized),
            ),
            cwd=node_root,
            check=False,
            shell=False,
        )
    return int(policy.returncode)


def _node_outcome(step: str, status: int) -> int:
    """A Node step's status as this gate's result: a failure is never a pass."""

    if status == 0:
        return 0
    outcome = (
        f"exited {status}" if status > 0 else f"was terminated by signal {-status}"
    )
    print(f"node integration failed: {step} {outcome}", file=sys.stderr)
    return status if status > 0 else 2


def _internal_node(root: Path) -> int:
    # Same target-root convention as `_npm_audit` above, and the same reason: the
    # one Node project this toolkit's own tree used to carry left it in round 13
    # (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`).
    node_project = _node_project_root(root)
    if node_project is None:
        print("node integration skipped: target root has no package.json")
        return 0
    # `npm ci` runs the target's lifecycle scripts, the audit policy is the
    # target's own `quality/check-npm-audit.js`, and every `npm run` is a
    # package script: all of it is the project's code, admitted like Python's.
    consent = project_execution_consent()
    if consent is None:
        print(
            f"node integration not gated: {root} carries package.json, whose "
            "install scripts, audit checker and package scripts are the project's "
            f"own code, and this invocation did not opt in to project execution; "
            f"{CONSENT_HINT}",
            file=sys.stderr,
        )
        return 2
    print(
        f"node integration: running the project's own install, audit checker and "
        f"scripts in {root} ({consent})",
        flush=True,
    )
    return host_gate_lock.call(
        f"the Node integration block in {node_project}",
        lambda: _node_block_status(node_project),
    )


def _node_block_status(node_project: Path) -> int:
    node_root = "."
    try:
        setup = _run_fixed(
            (GateCommand(("npm", "ci"), "target", node_root),), node_project, _held_run
        )
        if not setup:
            return _node_outcome("npm ci", 1)
        if setup[-1].returncode:
            return _node_outcome("npm ci", int(setup[-1].returncode))
        audit_status = _npm_audit(node_project)
        if audit_status:
            return _node_outcome("the audit policy", audit_status)
        commands = tuple(
            GateCommand(("npm", "run", script), "target", node_root)
            for script in ("test", "test:coverage", "format:check", "lint")
        )
        results = _run_fixed(commands, node_project, _held_run)
    except OSError as error:
        print(
            f"node integration refused: a step could not start: {error}",
            file=sys.stderr,
        )
        return 2
    if not results:
        return _node_outcome("npm run", 1)
    last = " ".join(commands[min(len(results), len(commands)) - 1].argv)
    return _node_outcome(last, int(results[-1].returncode))


def _plan_json(
    plan: GatePlan,
    *,
    capture_path: Path | None = None,
    resolved_commit: str | None = None,
) -> str:
    if (capture_path is None) != (resolved_commit is None):
        raise DispatchRefused(
            "capture path and resolved commit must be recorded together"
        )
    payload = {
        "disposition": plan.disposition,
        "gates": [gate.value for gate in plan.gates],
        "paths": [
            {
                "path": evidence.path,
                "change": evidence.change,
                "role": evidence.role.value,
                "parse_shape": evidence.parse_shape,
                "reason": evidence.reason,
                "blob": evidence.blob,
            }
            for evidence in plan.evidence
        ],
        "reasons": list(plan.reasons),
    }
    if capture_path is not None and resolved_commit is not None:
        payload["capture_path"] = str(capture_path.resolve())
        payload["resolved_commit"] = resolved_commit
    return json.dumps(payload, sort_keys=True)


def staged_paths_match_dispatch(
    root: Path, admitted_paths: Iterable[str]
) -> frozenset[str]:
    """Refuse a staged index that carries more than the dispatcher's admission.

    OP-02 (`…-1112-round-21-package.md`): `F-94` froze a superseded guide because it stayed staged
    across two unrelated invocations and a later `git commit` swept it in; nothing read the index
    against what the dispatcher had admitted, so the rule stayed prose in `CLAUDE.md` and
    `references/review-lifecycle.md`.

    ``admitted_paths`` is the exact subject a caller is about to commit under. This re-reads the
    index directly, independently of any computed plan, so it also catches a path staged by an
    earlier, separate invocation. Sibling of `tests/gate_scope.py`'s `staged_subject_paths`: both
    refuse a set they did not derive and name every offending path rather than a count. An empty
    index is never a surplus; a path in both sets is ordinary admitted work.
    """

    entries, errors = _GUARD_MODULE._staged_status(root)
    if errors:
        raise DispatchRefused("cannot read staged index: " + "; ".join(errors))
    staged: set[str] = set()
    for entry in entries:
        if entry.index in (" ", "?"):
            continue
        staged.add(entry.path)
        if entry.source_path is not None:
            staged.add(entry.source_path)
    if not staged:
        return frozenset()
    surplus = sorted(staged - set(admitted_paths))
    if surplus:
        raise DispatchRefused(
            "staged set exceeds the dispatcher's admitted subject; surplus "
            "path(s): " + ", ".join(surplus)
        )
    return frozenset(staged)


def _commit_gated_plan(
    root: Path,
    plan: GatePlan,
    paths: Sequence[str],
    message_file: Path,
    capture_base: str,
    capture_output: Path,
    capture_owner: str = "orchestrator:integration",
    *,
    consumer_core: bool = False,
) -> int:
    """Re-read, commit, then capture the integration writer in-process.

    `capture_owner` names the writer the post-commit capture is taken under. It
    defaults to the wave's own integration owner, so an ordinary dispatch behaves
    exactly as it did before the option existed; `round_close.py report` passes a
    distinct owner because a round takes both captures and `collect_receipts`
    refuses the second as a duplicate when they share one name (`OP-02`).
    """
    if not FULL_SHA.fullmatch(capture_base):
        raise DispatchRefused("--capture-base must be a full lowercase SHA")
    # OP-05 (`…-1336-round-10-boundary-package.md`): a stale capture file from a
    # refused attempt used to be discovered only after the commit, via the
    # exclusive `open(..., "x")` below, leaving the commit standing without its
    # capture (`F-32`). Refuse before the commit instead, so a bad
    # `--capture-output` costs nothing.
    if capture_output.exists():
        raise DispatchRefused(f"CAPTURE_OUTPUT_EXISTS: {capture_output}")
    if not capture_output.parent.is_dir():
        raise DispatchRefused(f"CAPTURE_OUTPUT_PARENT_MISSING: {capture_output}")
    after = _with_staged_source_proxy_reader(derive_staged_gate_plan(root, paths))
    if consumer_core:
        after = consumer_core_plan(after, root)
    if not after.executable:
        raise DispatchRefused("commit subject changed: " + "; ".join(after.reasons))
    before_blobs = [(item.path, item.blob) for item in plan.evidence]
    after_blobs = [(item.path, item.blob) for item in after.evidence]
    if (after.disposition, after.gates, after_blobs) != (
        plan.disposition,
        plan.gates,
        before_blobs,
    ):
        raise DispatchRefused(
            "commit subject changed: "
            f"disposition {plan.disposition!r} -> {after.disposition!r}; "
            f"gates {plan.gates!r} -> {after.gates!r}; "
            f"path/blob {before_blobs!r} -> {after_blobs!r}"
        )
    staged_entries, status_errors = _GUARD_MODULE._staged_status(root)
    if status_errors:
        raise DispatchRefused("cannot read staged index: " + "; ".join(status_errors))
    admitted_paths = tuple(item.path for item in plan.evidence) + tuple(
        entry.source_path
        for entry in staged_entries
        if entry.index not in (" ", "?") and entry.source_path is not None
    )
    staged_paths_match_dispatch(root, admitted_paths)
    # Every planned gate exited 0 before this call, so the commit records them.
    # `--commit-index` never reaches this line, its gated forms included.
    receipt = round_evidence.staged_gate_receipt(
        [gate.value for gate in after.gates],
        [
            (
                item.path,
                "D" if item.change == "deleted" else item.change,
                item.blob,
                item.role.value,
            )
            for item in after.evidence
        ],
    )
    result = _GUARD_MODULE._git(
        root,
        "commit",
        "-F",
        str(message_file.resolve()),
        "--trailer",
        f"{round_evidence.STAGED_GATE_RECEIPT_TRAILER}: {receipt}",
    )
    if isinstance(result, str):
        raise DispatchRefused(result)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    if result.returncode:
        return int(result.returncode)
    head = _GUARD_MODULE._git(root, "rev-parse", "HEAD")
    if isinstance(head, str):
        raise DispatchRefused(head)
    if head.returncode:
        print(head.stderr, end="", file=sys.stderr)
        return int(head.returncode)
    committed_head = head.stdout.strip()
    try:
        if capture_owner == "orchestrator:integration":
            from tools import round_close

            capture_owner = round_close.integration_capture_owner_for_commit(
                committed_head
            )
        snapshot = round_evidence.capture(
            root,
            capture_base,
            integration_owner=capture_owner,
        )
        observed_head = snapshot.get("observed_head")
        if observed_head != committed_head:
            raise round_evidence.RoundEvidenceError(
                "observed_head mismatch: "
                f"committed {committed_head}, captured {observed_head!r}"
            )
        resolved_commit = round_evidence.resolve_produced_commit(
            root, snapshot, committed_head
        )
        capture_path = capture_output.resolve()
        capture_json = canonical_json(snapshot)
        with capture_path.open("x", encoding="utf-8") as stream:
            stream.write(capture_json)
    except (OSError, TypeError, ValueError) as error:
        print(f"dispatcher commit succeeded: {committed_head}", file=sys.stderr)
        raise DispatchRefused(f"capture failed after commit: {error}") from error
    print(
        _plan_json(
            plan,
            capture_path=capture_path,
            resolved_commit=resolved_commit,
        )
    )
    print(committed_head)
    return int(result.returncode)


def staged_index_paths(root: Path) -> list[str]:
    """Every path the index currently holds a staged change for, renames on both sides."""

    entries, errors = _GUARD_MODULE._staged_status(root)
    if errors:
        raise DispatchRefused("cannot read staged index: " + "; ".join(errors))
    paths: set[str] = set()
    for entry in entries:
        if entry.index in (" ", "?"):
            continue
        paths.add(entry.path)
        if entry.source_path is not None:
            paths.add(entry.source_path)
    return sorted(paths)


def _version_copies(root: Path, revision: str) -> dict[str, str | None]:
    """Each version copy as `revision` holds it (``""`` is the index), else ``None``.

    Read through ``cat-file blob``, never ``show``: ``show`` runs a target's
    configured textconv program, and the copy is only ever compared as text.
    """

    copies: dict[str, str | None] = {}
    for label, path, pattern in VERSION_COPIES:
        blob = _GUARD_MODULE._git(root, "cat-file", "blob", f"{revision}:./{path}")
        if isinstance(blob, str):
            raise DispatchRefused(blob)
        if blob.returncode:
            copies[label] = None
        elif pattern is None:
            copies[label] = blob.stdout.strip() or None
        else:
            match = pattern.search(blob.stdout)
            copies[label] = match.group(1) if match else None
    return copies


def refuse_disagreeing_version_copies(root: Path, staged: Sequence[str]) -> None:
    """Refuse an index whose version copies disagree, naming each copy's value.

    LCR-25: five consecutive 15.4.0 commits reached `main` with `CLAUDE.md`'s
    `Current state` behind `version.txt` and the changelog, because the hook
    admitted a staged bump and the dispatcher's two admitted routes never see it.
    The index is what would be committed, so it is read, not the working tree.
    Nothing is checked unless one of the three copies is staged. The convention
    belongs to a repository whose `HEAD` already carries all three readably; any
    other repository is skipped, never refused. Within one that does, a copy the
    index no longer carries readably is a disagreement, not a skip.
    """

    if not {path for _, path, _ in VERSION_COPIES} & set(staged):
        return
    if None in _version_copies(root, "HEAD").values():
        return
    copies = _version_copies(root, "")
    if None not in copies.values() and len(set(copies.values())) == 1:
        return
    raise DispatchRefused(
        "VERSION_COPIES_DISAGREE: "
        + ", ".join(
            f"{label} {version or '<absent or unreadable>'}"
            for label, version in copies.items()
        )
    )


def _declared_index(
    root: Path, message_file: Path, declared_paths: Sequence[str]
) -> list[str]:
    """The staged set when it is exactly the declared one and a message exists."""

    if not message_file.is_file():
        raise DispatchRefused(f"COMMIT_MESSAGE_MISSING: {message_file}")
    declared = sorted(set(declared_paths))
    if not declared:
        raise DispatchRefused(
            "COMMIT_DECLARED_EMPTY: declare the staged paths to commit"
        )
    staged = staged_index_paths(root)
    if staged != declared:
        raise DispatchRefused(
            f"COMMIT_INDEX_MISMATCH: the index holds {staged!r}, not the declared "
            f"{declared!r}"
        )
    return staged


def admitted_commit(
    root: Path,
    message_file: Path,
    *,
    declared_paths: Sequence[str],
    trailer: str | None = None,
) -> str:
    """Commit exactly the declared staged set with hooks disabled, or refuse.

    OP-02 (`docs/audits/operator-findings-20260910-0900-flow-enforcement.md`): the
    toolkit's own commit routes — a writer's verbatim producing commit, the
    integrator's staged bytes, the final wave's commit step — must neither reach
    `hooks/pre-commit`, which refuses an ordinary commit of a gated role, nor bypass
    it unchecked. This is the one checked route: the caller declares the exact path
    set it claims to commit, the index is read back and must equal that set, and only
    then is the commit made through the guard's own Git, whose `core.hooksPath`
    override is structural. `git commit --no-verify` declares nothing and records
    nothing; the returned HEAD is what the round record binds. The route runs no
    gate and never reaches `hooks/pre-commit`, so it also refuses a staged set
    whose version copies disagree. ``trailer`` is the one the inline form of
    `gated_commit` appends; every other caller passes none.
    """

    root = root.resolve()
    staged = _declared_index(root, message_file, declared_paths)
    refuse_disagreeing_version_copies(root, staged)
    trailers = () if trailer is None else ("--trailer", trailer)
    result = _GUARD_MODULE._git(
        root, "commit", "-F", str(message_file.resolve()), *trailers
    )
    if isinstance(result, str):
        raise DispatchRefused(result)
    if result.returncode:
        raise DispatchRefused(
            f"COMMIT_REFUSED: exit {result.returncode}: {result.stderr.strip()}"
        )
    head = _GUARD_MODULE._git(root, "rev-parse", "HEAD")
    if isinstance(head, str):
        raise DispatchRefused(head)
    if head.returncode:
        raise DispatchRefused(f"cannot read HEAD after commit: {head.stderr.strip()}")
    return str(head.stdout).strip()


#: A targeted test module runs whole: a selector inherited from a calling gate
#: would narrow it onto that gate's subject instead.
_GATE_SELECTORS = (
    GATE_SCOPE_ENVIRONMENT,
    STAGED_SUBJECT_ENVIRONMENT,
    ARTIFACT_TARGET_ROOT_ENVIRONMENT,
)


def runs_every_test_module(staged_paths: Sequence[str]) -> bool:
    """Whether the targeted gate runs every test module for ``staged_paths``.

    True once a staged path outside `docs/` is not a `.py` file, or a staged
    path is a package `__init__.py`: a test reads, runs or fingerprints such a
    file by path, or runs the package before its own body, and no import names
    it. `docs/` stays with its own readers' corpus sweeps, as v148 priced the
    option (operator decision D11-B, answered "D1-B", over
    `docs/audits/pragmatic-review-report-v148.md#CR-01`).
    """

    def triggers(path: str) -> bool:
        pure = PurePosixPath(path)
        if pure.name == "__init__.py":
            return True
        return pure.suffix != ".py" and pure.parts[:1] != ("docs",)

    return any(triggers(path) for path in staged_paths)


def _reader_gates(plan: GatePlan) -> tuple[Any, ...]:
    """The `GATE_COMMANDS` readers the staged paths' own roles select."""

    selected = {
        gate
        for item in plan.evidence
        for gate in _GUARD_MODULE._gates_for_path_role(item.path, item.role)
    }
    return tuple(
        gate
        for gate, command in GATE_COMMANDS.items()
        if gate in selected
        and any(name == GATE_SCOPE_ENVIRONMENT for name, _value in command.env)
    )


def _to_stderr(argv: Sequence[str], **options: Any) -> subprocess.CompletedProcess[Any]:
    """`_held_run` with the gate's stdout on stderr, so stdout keeps the receipt alone."""

    return _held_run(argv, stdout=2, **options)


#: The process runners this module binds; `_run_fixed` batches only for these.
_BATCHING_RUNNERS: tuple[Run, ...] = (_plan_run, _to_stderr, subprocess.run)
_CAPTURE_EXECUTION = False


def targeted_gate(root: Path, plan: GatePlan, *, inline: bool = False) -> int:
    """Run the targeted gate of a staged plan, locking only the whole-suite fallback.

    The selected test modules run whole through `tools/concurrent_test_run.py --module`: every
    test module of the target once a staged path is not a `.py` file or is a package `__init__.py`
    (`runs_every_test_module`), else `gate_depth.test_reach`'s `default` half. Then the readers
    the staged paths select run, their corpus sweeps narrowed to those paths through
    `STAGED_SUBJECT_ENVIRONMENT`. Returns the first non-zero status, else 0; a plan selecting
    nothing passes and says so, except the inline form, which refuses a staged Python path that
    selects no test module (a gate that ran nothing over it is no gate).

    The import reach misses a test that reads, runs or fingerprints a staged file by path and one
    the `tests` package reaches without an import
    (`docs/audits/pragmatic-review-report-v148.md#CR-01`: three tests the release gate then
    failed, 16.12.37, 16.12.43, 16.12.49). Operator decision D11-B runs every module for those
    staged sets only, at +19.0 s per P1 commit, and leaves a `.py` file named by path and a tool's
    own imports to the release gate.
    """

    staged = tuple(item.path for item in plan.evidence)
    tests = sorted(
        gate_depth.module_identifier(path)
        for path in gate_depth.discover_test_files(root)
    )
    if inline:
        unreached = [
            path
            for path in staged
            if path.endswith(".py")
            and not gate_depth.test_reach(root, (path,))["default"]
        ]
        if unreached:
            raise DispatchRefused(
                f"TARGETED_GATE_SELECTS_NOTHING: {', '.join(unreached)} reaches no "
                "test module; take the full route"
            )
    full_suite = runs_every_test_module(staged)
    modules = tests if full_suite else gate_depth.test_reach(root, staged)["default"]
    readers = _reader_gates(plan)
    print(
        f"targeted gate: modules {', '.join(modules) or 'none'}; readers "
        f"{', '.join(gate.value for gate in readers) or 'none'}",
        file=sys.stderr,
    )
    if not modules and not readers:
        return 0
    if full_suite and modules:
        return _full_targeted_gate(root, staged, modules, readers)
    return _targeted_gate_status(root, staged, modules, readers)


def _full_targeted_gate(
    root: Path, staged: Sequence[str], modules: Sequence[str], readers: Sequence[Any]
) -> int:
    return host_gate_lock.call(
        f"the full test suite in {root}",
        lambda: _targeted_gate_status(root, staged, modules, readers),
    )


def _is_test_case(base: ast.expr) -> bool:
    return (isinstance(base, ast.Name) and base.id == "TestCase") or (
        isinstance(base, ast.Attribute) and base.attr == "TestCase"
    )


def _is_main_guard(statement: ast.stmt) -> bool:
    test = statement.test if isinstance(statement, ast.If) else None
    return (
        isinstance(test, ast.Compare)
        and isinstance(test.left, ast.Name)
        and test.left.id == "__name__"
        and len(test.comparators) == 1
        and isinstance(test.comparators[0], ast.Constant)
        and test.comparators[0].value == "__main__"
    )


def _run_test_file(root: Path, module: str, environment: dict[str, str]) -> int:
    """Run one test file outside the concurrent runner's universe, and nothing else.

    A file defining a `unittest.TestCase` subclass is loaded by its own module name through
    `-m unittest <name>`, so its tests execute with or without a `__main__` block and "no tests
    ran" fails. A file with only a `__main__` block runs as a script. A file with neither is not
    a test this gate can run: it fails closed, never 0. The name is relative to the file's first
    ancestor that is not a package, which comes first on the import path (`-P` keeps the working
    directory off it): `test/test_x.py` without an `__init__.py` would otherwise resolve `test`
    to the standard library's regular package. Loading by name runs only that module's tests;
    discovery would also run same-named files in sub-packages, import their `__init__`
    and obey a package's `load_tests`.
    """

    relative = module.replace(".", "/") + ".py"
    path = root / relative
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=relative)
    except (OSError, SyntaxError, UnicodeDecodeError, ValueError):
        tree = ast.Module(body=[], type_ignores=[])
    top = path.parent
    while top != root and (top / "__init__.py").is_file():
        top = top.parent
    if any(
        isinstance(node, ast.ClassDef) and any(_is_test_case(b) for b in node.bases)
        for node in ast.walk(tree)
    ):
        name = ".".join(path.relative_to(top).with_suffix("").parts)
        argv = [_PYTHON, "-P", "-m", "unittest", name]
    elif any(_is_main_guard(statement) for statement in tree.body):
        argv = [_PYTHON, str(path)]
    else:
        print(
            f"targeted gate: {relative} defines no unittest.TestCase and no __main__ "
            "block, so it cannot be run",
            file=sys.stderr,
        )
        return 1
    python_path = list(dict.fromkeys(map(str, (top, path.parent, root))))
    if environment.get("PYTHONPATH"):
        python_path.append(environment["PYTHONPATH"])
    run_environment = {**environment, "PYTHONPATH": os.pathsep.join(python_path)}
    return int(_to_stderr(argv, cwd=root, env=run_environment).returncode)


def _targeted_gate_status(
    root: Path, staged: Sequence[str], modules: Sequence[str], readers: Sequence[Any]
) -> int:
    if modules:
        environment = {
            name: value
            for name, value in os.environ.items()
            if name not in _GATE_SELECTORS
        }
        # Bytecode stays out of the target tree being committed.
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        universe = set(gate_depth.discover_python_modules(root))
        runner_modules = [module for module in modules if module in universe]
        # An empty `--module` list would select every module, so it never starts.
        if runner_modules:
            with tempfile.TemporaryDirectory(
                prefix="plumbrule-targeted-gate-"
            ) as scratch:
                # Shards stay out of the target tree too.
                runner_environment = {
                    **environment,
                    "COVERAGE_FILE": str(Path(scratch) / ".coverage"),
                }
                argv = [_PYTHON, str(ROOT / "tools" / "concurrent_test_run.py")]
                argv += ["--root", str(root)]
                for module in runner_modules:
                    argv += ["--module", module]
                status = int(
                    _to_stderr(argv, cwd=root, env=runner_environment).returncode
                )
            if status:
                return status
        for module in modules:
            if module not in universe:
                status = _run_test_file(root, module, environment)
                if status:
                    return status
    if not readers:
        return 0
    results = _run_fixed(commands_for_gate_ids(readers, root, staged), root, _to_stderr)
    return int(results[-1].returncode) if results else 1


def _refuse_outside_inline_repair(root: Path, ref: str) -> None:
    """Refuse unless ``ref`` is an inline repair's subject and the index meets its bound."""

    analysis = _GUARD_MODULE.analyze(root)
    if analysis.errors:
        raise DispatchRefused(
            "INLINE_REPAIR_NOT_OPEN: the guard's derivation has errors: "
            + "; ".join(analysis.errors[:3])
        )
    target = analysis.canonical_finding(ref)
    if not any(
        state == "unplanned" and finding == target
        for state, finding, _evidence in _GUARD_MODULE.open_findings(analysis)
    ):
        raise DispatchRefused(
            f"INLINE_REPAIR_NOT_OPEN: {ref} is not an open finding no active card plans"
        )
    _finding, effect = _GUARD_MODULE.finding_rows(root, analysis.artifacts, ref)
    if len(effect) < 3 or not re.search(r"`[^`]+`", effect[2]):
        raise DispatchRefused(
            f"INLINE_REPAIR_NO_COMMAND: {ref} has no `## Expected effects` row whose "
            "Read how holds a backticked command"
        )
    refusal = _GUARD_MODULE.inline_repair_refusal(root, analysis.artifacts, ref)
    if refusal is not None:
        raise DispatchRefused(f"INLINE_REPAIR_OUT_OF_BOUND: {refusal}")


def gated_commit(
    root: Path,
    message_file: Path,
    declared_paths: Sequence[str],
    inline_repair: str | None,
) -> str:
    """Commit the declared staged set behind the targeted gate, or refuse.

    ``inline_repair`` is the inline form's exact `path#ID`
    (`references/inline-repair.md`): its finding is open and planned by no
    active card, its `Read how` holds a backticked command and the index meets
    the guard's bound before the gate runs, and the commit carries its trailer.
    Without it this is the P1 form: the same gate, no bound and no trailer.
    Every refusal leaves HEAD and the index unchanged.
    """

    root = root.resolve()
    _declared_index(root, message_file, declared_paths)
    plan = derive_staged_gate_plan(root)
    if not plan.executable:
        raise DispatchRefused(f"staged gate plan refused: {'; '.join(plan.reasons)}")
    if inline_repair is not None:
        _refuse_outside_inline_repair(root, inline_repair)
    status = targeted_gate(root, plan, inline=inline_repair is not None)
    if status:
        raise DispatchRefused(
            f"TARGETED_GATE_FAILED: exit {status}; nothing was committed"
        )
    after = derive_staged_gate_plan(root)
    if not after.executable or [(item.path, item.blob) for item in after.evidence] != [
        (item.path, item.blob) for item in plan.evidence
    ]:
        raise DispatchRefused(
            "COMMIT_SUBJECT_CHANGED: the index moved while the targeted gate ran"
        )
    trailer = (
        None
        if inline_repair is None
        else f"{_GUARD_MODULE.INLINE_REPAIR_TRAILER}: {inline_repair}"
    )
    return admitted_commit(
        root, message_file, declared_paths=declared_paths, trailer=trailer
    )


def _internal_reader_batch(status_file: Path, gates: Sequence[str]) -> int:
    """Child of `_run_reader_batch`: each gate's unittest modules, one interpreter.

    ``gates`` holds one comma-joined module list per gate. Each gate's own exit
    status, exactly what `python -m unittest` would exit with, is written to
    ``status_file`` as soon as the gate ends; the run stops after the first gate
    that is not successful.
    """

    sys.path.insert(0, os.getcwd())
    statuses: list[int] = []
    for modules in gates:
        # A fresh process imports a gate's modules in that gate's own order, and
        # some modules bind differently when a sibling reached them first: the
        # report reader's shard re-exports stay `None` once a lightweight
        # reader pulled the shard in before it. Forget what an earlier gate
        # imported from `tests`, so each gate sees what its own process would.
        for name in [name for name in sys.modules if name.startswith("tests.")]:
            del sys.modules[name]
        try:
            unittest.main(module=None, argv=["unittest", *modules.split(",")])
        except SystemExit as stop:
            code = stop.code
            statuses.append(int(code) if isinstance(code, int) else int(bool(code)))
        else:  # pragma: no cover - `unittest.main` always exits
            statuses.append(1)
        status_file.write_text(json.dumps(statuses), encoding="utf-8")
        if statuses[-1]:
            break
    return statuses[-1] if statuses else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--path", action="append", dest="paths")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument(
        "--then-commit",
        action="store_true",
        help="orchestrator-only: commit exactly the gated index after successful --execute; requires --path, --message-file, --capture-base and --capture-output",
    )
    parser.add_argument(
        "--message-file",
        type=Path,
        help="commit message file passed directly to git -F",
    )
    parser.add_argument(
        "--capture-base",
        help="full base SHA for the post-commit integration capture",
    )
    parser.add_argument(
        "--capture-output",
        type=Path,
        help="exclusive output path for the post-commit capture JSON",
    )
    parser.add_argument(
        "--capture-owner",
        default="orchestrator:integration",
        help=(
            "writer the post-commit capture is recorded under; defaults to the "
            "wave's integration owner, and `round_close.py report` passes a "
            "distinct one so the two captures of a round do not collide"
        ),
    )
    parser.add_argument(
        "--observer-json",
        action="store_true",
        help=(
            "with --execute only: append one optimization-observer-v3 line "
            "after fixed commands actually run"
        ),
    )
    parser.add_argument(
        "--commit-index",
        action="store_true",
        help=(
            "checked verbatim route: commit exactly the staged set (every --path, "
            "or the whole index when none is given) with hooks disabled and no gate; "
            "writer, integrator and final-wave commits take it"
        ),
    )
    gated = parser.add_mutually_exclusive_group()
    gated.add_argument(
        "--inline-repair",
        metavar="PATH#ID",
        help=(
            "with --commit-index: the inline form of references/inline-repair.md; "
            "check the open finding and its bound, run the targeted gate, and "
            "commit with an Inline-repair trailer naming this exact ref"
        ),
    )
    gated.add_argument(
        "--targeted-gate",
        action="store_true",
        help=(
            "with --commit-index: run the inline form's targeted gate before the "
            "commit, with no bound and no trailer (integration-owner patches and "
            "operator-confirmed landed fixes)"
        ),
    )
    parser.add_argument(
        "--check-version-copies",
        action="store_true",
        help=(
            "refuse a staged index whose version.txt, newest CHANGELOG entry and "
            "CLAUDE.md `Current state` disagree; `hooks/pre-commit` asks this when "
            "one of them is staged, and it takes no other option"
        ),
    )
    parser.add_argument(
        "--allow-project-gate",
        "--allow-package-scripts",
        dest="allow_project_gate",
        action="store_true",
        help=(
            "opt in to the target repository's own code: its committed "
            f"{INTEGRATION_GATE_DECLARATION} argv and its Node install, audit "
            f"checker and package scripts; sets {PROJECT_GATE_ENVIRONMENT}=1 for "
            "the gate children"
        ),
    )
    parser.add_argument(
        "--consumer-core",
        action="store_true",
        help=(
            "for a non-toolkit consumer repository, run only mandatory lossless "
            "lifecycle validation (`finding_guard.py check`) and skip toolkit "
            "self-audit unittest reader suites"
        ),
    )
    internal = parser.add_mutually_exclusive_group()
    internal.add_argument("--internal-python-integration", action="store_true")
    internal.add_argument("--internal-shell-integration", action="store_true")
    internal.add_argument("--internal-node-integration", action="store_true")
    internal.add_argument(
        "--internal-reader-batch", nargs="+", metavar=("STATUS_FILE", "GATE_MODULES")
    )
    args = parser.parse_args()
    if args.internal_reader_batch:
        status_file, *gates = args.internal_reader_batch
        return _internal_reader_batch(Path(status_file), gates)
    root = args.root.resolve()
    if not root.is_dir():
        print(f"dispatcher refused: --root {root} is not a directory", file=sys.stderr)
        return 1
    if args.check_version_copies:
        if (
            args.paths
            or args.execute
            or args.then_commit
            or args.commit_index
            or args.inline_repair is not None
            or args.targeted_gate
            or args.observer_json
            or args.allow_project_gate
            or args.message_file is not None
            or args.internal_python_integration
            or args.internal_shell_integration
            or args.internal_node_integration
        ):
            print(
                "dispatcher refused: --check-version-copies takes no other option; "
                "it reads the staged index and runs nothing",
                file=sys.stderr,
            )
            return 1
        try:
            refuse_disagreeing_version_copies(root, staged_index_paths(root))
        except DispatchRefused as error:
            print(f"dispatcher refused: {error}", file=sys.stderr)
            return 1
        return 0
    gated_form = args.inline_repair is not None or args.targeted_gate
    if gated_form and not args.commit_index:
        print(
            "dispatcher refused: --inline-repair and --targeted-gate are forms of "
            "--commit-index",
            file=sys.stderr,
        )
        return 1
    if args.commit_index:
        if (
            args.execute
            or args.then_commit
            or args.observer_json
            or args.allow_project_gate
            or args.message_file is None
            or args.internal_python_integration
            or args.internal_shell_integration
            or args.internal_node_integration
        ):
            print(
                "dispatcher refused: --commit-index takes --message-file, optional "
                "--path and one optional gated form only; it never combines with "
                "--execute",
                file=sys.stderr,
            )
            return 1
        try:
            declared = list(args.paths) if args.paths else staged_index_paths(root)
            if gated_form:
                head = gated_commit(
                    root, args.message_file, declared, args.inline_repair
                )
            else:
                head = admitted_commit(root, args.message_file, declared_paths=declared)
        except DispatchRefused as error:
            print(f"dispatcher refused: {error}", file=sys.stderr)
            return 1
        receipt = {
            "schema": "admitted-commit-v1",
            "head": head,
            "paths": sorted(set(declared)),
        }
        if args.inline_repair is not None:
            receipt["inline_repair"] = args.inline_repair
        print(json.dumps(receipt, sort_keys=True))
        return 0
    if args.then_commit and (
        not args.paths
        or args.message_file is None
        or args.capture_base is None
        or args.capture_output is None
        or args.internal_python_integration
        or args.internal_shell_integration
        or args.internal_node_integration
    ):
        print(
            "dispatcher refused: --then-commit requires --path and --message-file in ordinary dispatch; "
            "it also requires --capture-base and --capture-output",
            file=sys.stderr,
        )
        return 1
    if (
        args.then_commit
        and args.capture_base is not None
        and FULL_SHA.fullmatch(args.capture_base) is None
    ):
        print(
            "dispatcher refused: --capture-base e.g. "
            "0123456789abcdef0123456789abcdef01234567",
            file=sys.stderr,
        )
        return 1
    if args.observer_json and (
        not args.execute
        or args.internal_python_integration
        or args.internal_shell_integration
        or args.internal_node_integration
    ):
        print(
            "dispatcher refused: --observer-json requires ordinary --execute dispatch",
            file=sys.stderr,
        )
        return 1
    if args.allow_project_gate:
        # The children inherit it; it is this invocation's own opt-in, not a
        # value any target or plan supplies.
        os.environ[PROJECT_GATE_ENVIRONMENT] = "1"
    if args.internal_python_integration:
        return _internal_python(root)
    if args.internal_shell_integration:
        return _internal_shell(root)
    if args.internal_node_integration:
        return _internal_node(root)

    plan = _with_staged_source_proxy_reader(derive_staged_gate_plan(root, args.paths))
    if args.consumer_core:
        plan = consumer_core_plan(plan, root)
    # Flushed before any gate starts: a cancelled `--execute` otherwise loses its
    # only plan record in the block buffer (Asystent's gate-spec.txt kept 118 B).
    print(_plan_json(plan), flush=True)
    if not plan.executable:
        return 1
    if not args.execute:
        return 0
    global _CAPTURE_EXECUTION
    _CAPTURE_EXECUTION = True
    try:
        results = dispatch_plan(root, plan)
    except DispatchRefused as error:
        print(f"dispatcher refused: {error}", file=sys.stderr)
        return 1
    except (subprocess.TimeoutExpired, OSError) as error:
        _emit_execution(plan, (), error)
        outcome = (
            "did not finish"
            if isinstance(error, subprocess.TimeoutExpired)
            else "could not run"
        )
        print(f"dispatcher refused: a planned gate {outcome}: {error}", file=sys.stderr)
        return 1
    finally:
        _CAPTURE_EXECUTION = False
    _emit_execution(plan, results)
    if args.observer_json:
        try:
            transcript = executed_gate_transcript(plan, results)
        except DispatchRefused as error:
            print(f"dispatcher refused: {error}", file=sys.stderr)
            return 1
        print(_executed_gate_observer_line(transcript))
    if args.then_commit:
        if (
            not results
            or len(results) != len(plan.gates)
            or results[-1].returncode != 0
        ):
            print(
                "dispatcher refused: commit requires a complete successful gate plan",
                file=sys.stderr,
            )
            return int(results[-1].returncode) or 1 if results else 1
        try:
            return _commit_gated_plan(
                root,
                plan,
                args.paths,
                args.message_file,
                args.capture_base,
                args.capture_output,
                args.capture_owner,
                consumer_core=args.consumer_core,
            )
        except DispatchRefused as error:
            print(f"dispatcher refused: {error}", file=sys.stderr)
            return 1
    return int(results[-1].returncode) if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
