#!/usr/bin/env python3
"""Execute only closed gate IDs derived from the staged index.

The planner lives in ``references/finding_guard.py``.  This module never reads
Markdown and never parses the planner's stdout: it consumes the in-process plan
object, validates the complete ID set, then runs frozen argv tuples with
``shell=False``.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.util
import json
import os
import stat
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType, ModuleType
from typing import Any, Never, Protocol, SupportsIndex, cast


ROOT = Path(__file__).resolve().parents[1]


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


_GUARD = _load_guard()
GateId = _GUARD.GateId
StagedGateRoute = _GUARD.StagedGateRoute
derive_staged_gate_plan = _GUARD.derive_staged_gate_plan

OPTIMIZATION_OBSERVER_SCHEMA = "optimization-observer-v3"
OPTIMIZATION_OBSERVER_PREFIX = f"{OPTIMIZATION_OBSERVER_SCHEMA} "
ROLE_D2_OBSERVATION_SCHEMA = "executed-role-gate-d2-observation-v3"
ROLE_D2_SEMANTIC_PROJECTION_SCHEMA = "executed-role-gate-semantic-projection-v3"
ROLE_D2_ACTION_PLAN_SCHEMA = "role-gate-action-plan-v3"
ROLE_D2_FIXTURE_BINDING_SCHEMA = "role-gate-fixture-binding-v3"
ROLE_D2_FIXTURE_SEED_MANIFEST = (
    "tests/fixtures/default-optimization-admission-v3/seeds/role.json"
)
ROLE_D2_FIXTURE_SEED_SCHEMA = "optimization-shadow-seed-v3"
ROLE_D2_FIXTURE_PATHS = (
    "docs/audits/d2-fixtures/role-source.md",
    "docs/impl-guides/d2-fixtures/role-guide.md",
    "docs/impl-guides/d2-fixtures/role-valid-impl-report-20990101-0000.md",
)
ROLE_D2_FIXTURE_REPORT = (
    "docs/impl-guides/d2-fixtures/role-valid-impl-report-20990101-0000.md"
)
ROLE_D2_FIXTURE_TEST = (
    "tests.test_report_content_contract.GoalTupleLabelsInImplementationReportsTests."
    "test_no_post_rule_report_omits_a_goal_tuple_label"
)
ROLE_D2_FIXTURE_MISSING_LABEL = "Start profile"
# The report-reader gate intentionally invokes its whole contract module.  One
# missing Goal-tuple coordinate therefore produces the direct reader failure
# plus two load-bearing corpus-integrity failures; all three are one closed,
# seeded defect signature rather than unrelated test noise.
ROLE_D2_FIXTURE_FAILURES = (
    "FAIL: test_every_recorded_goal_tuple_waiver_still_names_a_live_defect",
    "FAIL: test_no_post_rule_report_omits_a_goal_tuple_label",
    "FAIL: test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing",
)
ROLE_D2_TRUSTED_GIT_EXECUTABLE = Path("/usr/bin/git")
_ROLE_D2_PYTHON_DEPENDENCIES = ("markdown_it", "mdurl")


@dataclass(frozen=True)
class RoleD2FixtureBinding:
    """Trusted plan facts for the one static staged-role D2 fixture.

    This deliberately carries no subprocess result.  The fresh verifier owns
    the actual two dispatcher launches; this data-only binding merely proves
    that an observed transcript names the plan derivable from the exact
    fixture seed and target index.
    """

    route: str
    gate_ids: tuple[str, ...]
    argv_sha256: tuple[str, ...]
    action_plan_sha256: str
    fixture_binding_sha256: str


@dataclass(frozen=True)
class _RoleD2CheckoutBinding:
    """One verified Git directory and worktree for protected role capture.

    A local ``core.worktree`` setting can otherwise make a command launched
    from ``root`` read a different clean worktree while the eventual dispatcher
    child executes files below ``root``.  Every protected Git argv carries both
    coordinates from this immutable binding instead of rediscovering either
    from target-local configuration.
    """

    root: Path
    git_dir: Path


class RoleD2DirectCapture:
    """Issuer-created, process-local proof of one direct role D2 launch.

    The object intentionally contains no caller-settable evidence fields.  Its
    facts live in this module's private issuer registry, so a decoded JSON
    receipt, a pickle, a copy, or a manually constructed instance cannot turn
    into a proof in another process (or even another module instance).
    """

    __slots__ = ("_issuer", "__weakref__")

    def __new__(cls, issuer: object) -> RoleD2DirectCapture:
        if issuer is not _ROLE_D2_CAPTURE_ISSUER:
            raise TypeError("role D2 direct captures are dispatcher-issued only")
        return super().__new__(cls)

    def __init__(self, issuer: object) -> None:
        self._issuer = issuer

    def __reduce__(self) -> Never:
        raise TypeError("role D2 direct captures cannot be serialized")

    def __reduce_ex__(self, protocol: SupportsIndex) -> Never:
        del protocol
        raise TypeError("role D2 direct captures cannot be serialized")

    def __copy__(self) -> RoleD2DirectCapture:
        raise TypeError("role D2 direct captures cannot be copied")

    def __deepcopy__(self, memo: object) -> RoleD2DirectCapture:
        del memo
        raise TypeError("role D2 direct captures cannot be copied")


@dataclass(frozen=True)
class _RoleD2DirectCaptureState:
    """Private immutable facts issued only after a real fixed CLI launch."""

    root: Path
    route: str
    head: str
    head_tree: str
    index_tree: str
    seed_sha256: str
    seed_entries_sha256: str
    gate_ids: tuple[str, ...]
    argv_sha256: tuple[str, ...]
    action_plan_sha256: str
    fixture_binding_sha256: str
    semantic_projection_sha256: str
    stdout: bytes
    stderr: bytes
    exit_code: int
    started_monotonic_ns: int
    ended_monotonic_ns: int


# This registry is deliberately process-local.  It is not a lifecycle store,
# receipt archive, or cache: an object has meaning only while this exact module
# instance remains alive, and a successfully compared pair is consumed.
_ROLE_D2_CAPTURE_ISSUER = object()
_ROLE_D2_CAPTURE_STATES: dict[RoleD2DirectCapture, _RoleD2DirectCaptureState] = {}
_ROLE_D2_CAPTURE_LEASED: set[RoleD2DirectCapture] = set()
_ROLE_D2_CAPTURE_CONSUMED: set[RoleD2DirectCapture] = set()
_ROLE_D2_CAPTURE_LOCK = threading.Lock()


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
    cwd: str = "."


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
_SELF = "tools/lifecycle_gate_dispatch.py"
GATE_COMMANDS = MappingProxyType(
    {
        GateId.LOSSLESS: GateCommand(
            (
                _PYTHON,
                "references/finding_guard.py",
                "check",
                "--root",
                ".",
                "--base",
                "HEAD",
            )
        ),
        GateId.FINDING_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_finding_guard")
        ),
        GateId.FALSIFIABILITY_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_falsifiable_card_contract")
        ),
        GateId.GOAL_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_goal_loop_contract")
        ),
        GateId.LIGHTWEIGHT_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_lightweight_contract")
        ),
        GateId.REPORT_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_report_content_contract")
        ),
        GateId.REVIEW_CYCLE_READER: GateCommand(
            (
                _PYTHON,
                "-m",
                "unittest",
                "tests.test_review_cycle_change_brief_contract",
            )
        ),
        GateId.RUNTIME_READER: GateCommand(
            (_PYTHON, "-m", "unittest", "tests.test_runtime_execution_contract")
        ),
        GateId.PYTHON_INTEGRATION: GateCommand(
            (_PYTHON, _SELF, "--internal-python-integration", "--root", ".")
        ),
        GateId.SHELL_INTEGRATION: GateCommand(
            (_PYTHON, _SELF, "--internal-shell-integration", "--root", ".")
        ),
        GateId.NODE_INTEGRATION: GateCommand(
            (_PYTHON, _SELF, "--internal-node-integration", "--root", ".")
        ),
    }
)


class DispatchRefused(RuntimeError):
    pass


Run = Callable[..., Any]


def commands_for_gate_ids(gates: Iterable[Any]) -> tuple[GateCommand, ...]:
    """Validate the whole set before returning any command."""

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
    return tuple(GATE_COMMANDS[gate] for gate in resolved)


def _argv_sha256(command: GateCommand) -> str:
    """Digest a closed argv tuple without ever turning it into a shell string."""

    encoded = json.dumps(list(command.argv), separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


# The role D2 fixture is a closed static defect.  These are the exact command
# prefixes that its two routes must execute before the seeded report-reader
# failure stops the dispatcher.  Keeping this table code-owned lets a
# prospective committed B0 declaration bind its action-plan digests before the
# seed is applied, while ``role_d2_fixture_binding`` still independently
# derives and rechecks the same plan from the staged checkout.
ROLE_D2_FIXTURE_EXECUTED_GATES = MappingProxyType(
    {
        StagedGateRoute.FULL_V2: (
            GateId.LOSSLESS,
            GateId.FINDING_READER,
            GateId.FALSIFIABILITY_READER,
            GateId.GOAL_READER,
            GateId.LIGHTWEIGHT_READER,
            GateId.REPORT_READER,
        ),
        StagedGateRoute.CANDIDATE_ROLE_AWARE_V3: (
            GateId.LOSSLESS,
            GateId.FINDING_READER,
            GateId.FALSIFIABILITY_READER,
            GateId.GOAL_READER,
            GateId.REPORT_READER,
        ),
    }
)


def role_d2_fixture_action_plan_sha256(route: str, seed_sha256: str) -> str:
    """Return the one code-owned prospective action-plan digest for a D2 arm."""

    try:
        selected_route = StagedGateRoute(route)
    except (TypeError, ValueError) as error:
        raise DispatchRefused("role D2 fixture route is not closed") from error
    gates = ROLE_D2_FIXTURE_EXECUTED_GATES.get(selected_route)
    if gates is None:
        raise DispatchRefused("role D2 fixture route is not an allowed D2 arm")
    if (
        type(seed_sha256) is not str
        or len(seed_sha256) != 64
        or any(character not in "0123456789abcdef" for character in seed_sha256)
    ):
        raise DispatchRefused("role D2 fixture action plan seed SHA is malformed")
    argv_sha256 = tuple(
        _argv_sha256(command) for command in commands_for_gate_ids(gates)
    )
    return hashlib.sha256(
        _canonical_d2_json(
            {
                "argv_sha256": list(argv_sha256),
                "gate_ids": [gate.value for gate in gates],
                "route": selected_route.value,
                "schema": ROLE_D2_ACTION_PLAN_SCHEMA,
                "seed_sha256": seed_sha256,
            }
        )
    ).hexdigest()


def executed_gate_transcript(
    plan: GatePlan, results: Sequence[Any]
) -> ExecutedGateTranscript:
    """Bind executed, fixed commands to their ordered IDs and exit statuses.

    This is intentionally unavailable for ``gate-plan``.  It is evidence for a
    prospective shadow only after ``dispatch_plan`` returned its subprocess
    results; it does not decide admission or a default route.
    """

    if not plan.executable:
        detail = "; ".join(plan.reasons) or plan.disposition
        raise DispatchRefused(f"cannot transcribe refused staged gate plan: {detail}")
    commands = commands_for_gate_ids(plan.gates)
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
    executed_commands = commands[: len(results)]
    return ExecutedGateTranscript(
        gate_ids=executed_gates,
        argv_sha256=tuple(_argv_sha256(command) for command in executed_commands),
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
    commands = commands_for_gate_ids(gates)
    expected_hashes = tuple(_argv_sha256(command) for command in commands)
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


def _canonical_d2_json(value: object) -> bytes:
    """Keep fixture projections on the same canonical JSON spelling as B0."""

    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _d2_normalize_output(raw: bytes) -> bytes:
    """Normalize only physical line endings in captured process output."""

    return raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def _role_d2_sha256(value: object, label: str) -> str:
    """Accept one lowercase SHA-256 digest in the closed fixture descriptor."""

    if (
        type(value) is not str
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise DispatchRefused(f"{label} is not a lowercase SHA-256 digest")
    return value


def _role_d2_seed_descriptor(
    root: Path, seed_sha256: str, seed_entries: object
) -> tuple[tuple[str, str, bytes], ...]:
    """Bind the static role fixture to its checked-in canonical seed manifest.

    ``seed_entries`` has already passed the outer shadow grammar, but that is
    not enough: an arbitrary valid seed could otherwise create a superficially
    similar report-reader failure.  The fixture mode accepts exactly this
    repository's three frozen replacements and no other seed.  The target
    checkout must carry byte-identical descriptor bytes so a verifier cannot
    point the current tool at a different fixture repository.
    """

    trusted_manifest = ROOT / ROLE_D2_FIXTURE_SEED_MANIFEST
    target_manifest = root / ROLE_D2_FIXTURE_SEED_MANIFEST
    if (
        trusted_manifest.is_symlink()
        or not trusted_manifest.is_file()
        or target_manifest.is_symlink()
        or not target_manifest.is_file()
    ):
        raise DispatchRefused("role D2 fixture seed manifest is unavailable")
    try:
        trusted_raw = trusted_manifest.read_bytes()
        target_raw = target_manifest.read_bytes()
    except OSError as error:
        raise DispatchRefused("cannot read role D2 fixture seed manifest") from error
    if target_raw != trusted_raw:
        raise DispatchRefused(
            "role D2 fixture seed manifest differs from the trusted descriptor"
        )
    try:
        parsed = json.loads(trusted_raw.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise DispatchRefused("role D2 fixture seed manifest is not JSON") from error
    if (
        type(parsed) is not dict
        or set(parsed) != {"schema", "entries"}
        or parsed.get("schema") != ROLE_D2_FIXTURE_SEED_SCHEMA
        or _canonical_d2_json(parsed) != trusted_raw
    ):
        raise DispatchRefused("role D2 fixture seed manifest is not canonical")
    entries = parsed.get("entries")
    if type(entries) is not list or len(entries) != len(ROLE_D2_FIXTURE_PATHS):
        raise DispatchRefused("role D2 fixture seed entries are malformed")
    expected_seed_sha = hashlib.sha256(trusted_raw).hexdigest()
    if seed_sha256 != expected_seed_sha:
        raise DispatchRefused("role D2 fixture seed SHA does not match its descriptor")
    if seed_entries != entries:
        raise DispatchRefused(
            "role D2 fixture seed entries do not match the trusted descriptor"
        )

    descriptors: list[tuple[str, str, bytes]] = []
    for index, (entry, expected_path) in enumerate(
        zip(entries, ROLE_D2_FIXTURE_PATHS, strict=True)
    ):
        if type(entry) is not dict or set(entry) != {
            "action",
            "expected_base_sha256",
            "path",
            "staged_b64",
            "staged_sha256",
        }:
            raise DispatchRefused(f"role D2 fixture entry {index} is malformed")
        if entry.get("path") != expected_path or entry.get("action") != "replace":
            raise DispatchRefused(
                f"role D2 fixture entry {index} is not the closed replacement"
            )
        expected_base = _role_d2_sha256(
            entry.get("expected_base_sha256"),
            f"role D2 fixture entry {index}.expected_base_sha256",
        )
        staged_sha = _role_d2_sha256(
            entry.get("staged_sha256"),
            f"role D2 fixture entry {index}.staged_sha256",
        )
        staged_b64 = entry.get("staged_b64")
        if type(staged_b64) is not str:
            raise DispatchRefused(
                f"role D2 fixture entry {index}.staged_b64 is malformed"
            )
        try:
            staged = base64.b64decode(staged_b64, validate=True)
        except (ValueError, TypeError) as error:
            raise DispatchRefused(
                f"role D2 fixture entry {index}.staged_b64 is malformed"
            ) from error
        if hashlib.sha256(staged).hexdigest() != staged_sha:
            raise DispatchRefused(
                f"role D2 fixture entry {index}.staged_sha256 does not bind bytes"
            )
        descriptors.append((expected_path, expected_base, staged))
    return tuple(descriptors)


def _role_d2_trusted_git_executable() -> str:
    """Return the code-owned Git binary for protected capture subprocesses."""

    try:
        metadata = ROLE_D2_TRUSTED_GIT_EXECUTABLE.lstat()
    except OSError as error:
        raise DispatchRefused(
            "role D2 trusted Git executable is unavailable"
        ) from error
    if (
        not stat.S_ISREG(metadata.st_mode)
        or ROLE_D2_TRUSTED_GIT_EXECUTABLE.is_symlink()
        or not os.access(ROLE_D2_TRUSTED_GIT_EXECUTABLE, os.X_OK)
    ):
        raise DispatchRefused("role D2 trusted Git executable is unsafe")
    return str(ROLE_D2_TRUSTED_GIT_EXECUTABLE)


def _role_d2_verified_python_dependency_root(module_name: str) -> Path:
    """Return one no-symlink site root of an already-loaded guard dependency."""

    module = sys.modules.get(module_name)
    source = getattr(module, "__file__", None)
    if type(source) is not str:
        raise DispatchRefused(
            f"role D2 Python dependency {module_name} has no source path"
        )
    source_path = Path(source)
    if not source_path.is_absolute():
        raise DispatchRefused(
            f"role D2 Python dependency {module_name} source path is not absolute"
        )
    package = source_path.parent
    site_root = package.parent
    try:
        source_mode = source_path.lstat().st_mode
        package_mode = package.lstat().st_mode
        site_mode = site_root.lstat().st_mode
        resolved_source = source_path.resolve(strict=True)
        resolved_package = package.resolve(strict=True)
        resolved_site = site_root.resolve(strict=True)
    except OSError as error:
        raise DispatchRefused(
            f"role D2 Python dependency {module_name} is unavailable"
        ) from error
    if (
        package.name != module_name
        or not stat.S_ISREG(source_mode)
        or not stat.S_ISDIR(package_mode)
        or not stat.S_ISDIR(site_mode)
        or source_path.is_symlink()
        or package.is_symlink()
        or site_root.is_symlink()
        or resolved_source != source_path
        or resolved_package != package
        or resolved_site != site_root
    ):
        raise DispatchRefused(f"role D2 Python dependency {module_name} path is unsafe")
    return site_root


def _role_d2_verified_dependency_pythonpath() -> str:
    """Derive only the loaded guard dependencies, never ambient ``PYTHONPATH``."""

    roots: list[Path] = []
    for module_name in _ROLE_D2_PYTHON_DEPENDENCIES:
        root = _role_d2_verified_python_dependency_root(module_name)
        if root not in roots:
            roots.append(root)
    return os.pathsep.join(str(root) for root in roots)


def _role_d2_subprocess_env() -> dict[str, str]:
    """Return the complete allowlist environment for protected children.

    No caller environment survives: ``PATH`` cannot replace Git, ``HOME`` or
    ``XDG_*`` cannot select hostile configuration, loader variables cannot
    inject a library, and no caller ``GIT_*``/``PYTHON*`` override can redirect
    the checkout or interpreter. The one explicit ``PYTHONPATH`` is rebuilt
    from the verified, already-loaded Markdown parser dependencies; it is not
    inherited. The source-owned Git switches deliberately disable
    system/global/attribute configuration and interactive prompting.
    ``PYTHONDONTWRITEBYTECODE`` keeps successful gates from creating ignored
    cache files that would make the post-launch checkout assertion ambiguous.
    """

    return {
        "PATH": "/usr/bin:/bin",
        "LC_ALL": "C",
        "LANG": "C",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ATTR_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONNOUSERSITE": "1",
        "PYTHONPATH": _role_d2_verified_dependency_pythonpath(),
    }


def _role_d2_capture_child_env(checkout: _RoleD2CheckoutBinding) -> dict[str, str]:
    """Bind the exact dispatcher child to the validated target checkout.

    The child launches the fixed external ``finding_guard.py`` gate. Its normal
    Git calls therefore inherit only these dispatcher-derived coordinates,
    rather than a caller's redirection or target-local ``core.worktree``.
    """

    environment = _role_d2_subprocess_env()
    environment.update(
        {
            "GIT_DIR": str(checkout.git_dir),
            "GIT_WORK_TREE": str(checkout.root),
        }
    )
    return environment


def _role_d2_direct_child_runner(checkout: _RoleD2CheckoutBinding) -> Run:
    """Return the exact direct-child runner with per-gate environment scope.

    Only the fixed LOSSLESS action is the external ``finding_guard.py``
    process that needs the target's bound Git coordinates. Later fixed unittest
    gates deliberately create their own disposable repositories, so passing
    those coordinates through would redirect their fixture Git calls back into
    this capture checkout. They instead retain the same clean, verified
    dependency bootstrap without ``GIT_DIR`` or ``GIT_WORK_TREE``.
    """

    clean_environment = _role_d2_subprocess_env()
    lossless_environment = _role_d2_capture_child_env(checkout)
    lossless_argv = GATE_COMMANDS[GateId.LOSSLESS].argv

    def run_gate(argv: Sequence[str], **kwargs: Any) -> Any:
        if "env" in kwargs:
            raise DispatchRefused("role D2 direct child gate environment is fixed")
        environment = (
            lossless_environment if tuple(argv) == lossless_argv else clean_environment
        )
        return subprocess.run(argv, env=environment, **kwargs)

    return run_gate


def _role_d2_bound_git_argv(
    checkout: _RoleD2CheckoutBinding, *arguments: str
) -> list[str]:
    """Build one Git argv pinned to an already-verified checkout binding."""

    return [
        _role_d2_trusted_git_executable(),
        "--no-replace-objects",
        f"--git-dir={checkout.git_dir}",
        f"--work-tree={checkout.root}",
        "-c",
        "core.fsmonitor=false",
        "-c",
        f"core.hooksPath={os.devnull}",
        *arguments,
    ]


def _role_d2_run_bound_git(
    checkout: _RoleD2CheckoutBinding, *arguments: str
) -> subprocess.CompletedProcess[bytes]:
    """Run one clean-environment Git command on a pinned checkout."""

    try:
        return subprocess.run(
            _role_d2_bound_git_argv(checkout, *arguments),
            cwd=checkout.root,
            check=False,
            capture_output=True,
            shell=False,
            env=_role_d2_subprocess_env(),
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise DispatchRefused("cannot read role D2 fixture checkout binding") from error


def _role_d2_git_directory(root: Path) -> Path:
    """Resolve a normal or linked-worktree Git directory without discovery."""

    marker = root / ".git"
    try:
        marker_mode = marker.lstat().st_mode
    except OSError as error:
        raise DispatchRefused("role D2 fixture Git marker is unavailable") from error
    if stat.S_ISDIR(marker_mode):
        if marker.is_symlink():
            raise DispatchRefused("role D2 fixture Git directory is a symlink")
        git_dir = marker
    elif stat.S_ISREG(marker_mode):
        if marker.is_symlink():
            raise DispatchRefused("role D2 fixture Git marker is a symlink")
        try:
            marker_bytes = marker.read_bytes()
            marker_text = marker_bytes.decode("utf-8", errors="strict")
        except (OSError, UnicodeError) as error:
            raise DispatchRefused("role D2 fixture Git marker is malformed") from error
        lines = marker_text.splitlines()
        if (
            len(lines) != 1
            or marker_text != f"{lines[0]}\n"
            or not lines[0].startswith("gitdir: ")
        ):
            raise DispatchRefused("role D2 fixture Git marker is malformed")
        location = lines[0].removeprefix("gitdir: ")
        if not location:
            raise DispatchRefused("role D2 fixture Git marker is malformed")
        git_dir = Path(location)
        if not git_dir.is_absolute():
            git_dir = root / git_dir
    else:
        raise DispatchRefused("role D2 fixture Git marker is not a file or directory")
    try:
        resolved = git_dir.resolve(strict=True)
        mode = git_dir.lstat().st_mode
    except OSError as error:
        raise DispatchRefused("role D2 fixture Git directory is unavailable") from error
    if not stat.S_ISDIR(mode) or git_dir.is_symlink() or not resolved.is_dir():
        raise DispatchRefused("role D2 fixture Git directory is unsafe")
    return resolved


def _role_d2_checkout_binding(root: Path) -> _RoleD2CheckoutBinding:
    """Bind a protected capture to one literal Git dir and target worktree.

    Git normally honours target-local ``core.worktree``.  Explicit global
    ``--git-dir``/``--work-tree`` arguments let this validator read the real
    target first, reject such a local override, and prove that both coordinates
    resolve to the expected checkout before any planner or child can run.
    """

    try:
        target_root = root.resolve(strict=True)
    except OSError as error:
        raise DispatchRefused("role D2 fixture root cannot be resolved") from error
    if target_root.is_symlink() or not target_root.is_dir():
        raise DispatchRefused("role D2 fixture root is not a checkout directory")
    checkout = _RoleD2CheckoutBinding(target_root, _role_d2_git_directory(target_root))

    local_worktree = _role_d2_run_bound_git(
        checkout, "config", "--get-all", "core.worktree"
    )
    if local_worktree.returncode == 0:
        raise DispatchRefused("role D2 fixture local core.worktree is not allowed")
    if local_worktree.returncode != 1:
        raise DispatchRefused("cannot read role D2 fixture local core.worktree")

    local_bare = _role_d2_run_bound_git(checkout, "config", "--get-all", "core.bare")
    if local_bare.returncode not in {0, 1}:
        raise DispatchRefused("cannot read role D2 fixture local core.bare")
    if local_bare.returncode == 0 and (
        not local_bare.stdout.splitlines()
        or any(value != b"false" for value in local_bare.stdout.splitlines())
    ):
        raise DispatchRefused("role D2 fixture local core.bare is not false")

    top_level = _role_d2_run_bound_git(checkout, "rev-parse", "--show-toplevel")
    git_dir = _role_d2_run_bound_git(checkout, "rev-parse", "--absolute-git-dir")
    bare = _role_d2_run_bound_git(checkout, "rev-parse", "--is-bare-repository")
    expected_root = f"{target_root}\n".encode()
    expected_git_dir = f"{checkout.git_dir}\n".encode()
    if (
        top_level.returncode != 0
        or git_dir.returncode != 0
        or bare.returncode != 0
        or top_level.stdout != expected_root
        or git_dir.stdout != expected_git_dir
        or bare.stdout != b"false\n"
    ):
        raise DispatchRefused("role D2 fixture Git worktree binding is not exact")
    return checkout


def _role_d2_git_argv(
    root: Path,
    *arguments: str,
    checkout: _RoleD2CheckoutBinding | None = None,
) -> list[str]:
    """Build a protected Git argv bound to the exact intended checkout."""

    bound = checkout or _role_d2_checkout_binding(root)
    try:
        actual_root = root.resolve(strict=True)
    except OSError as error:
        raise DispatchRefused("role D2 fixture root cannot be resolved") from error
    if actual_root != bound.root:
        raise DispatchRefused("role D2 fixture Git binding belongs to another root")
    return _role_d2_bound_git_argv(bound, *arguments)


def _role_d2_protected_guard_context(checkout: _RoleD2CheckoutBinding) -> Any:
    """Enter the guard's root- and Git-dir-bound protected context."""

    context = getattr(_GUARD, "role_d2_protected_git_context", None)
    if not callable(context):
        raise DispatchRefused("role D2 protected planner environment is unavailable")
    return context(checkout.root, checkout.git_dir)


def _role_d2_assert_seed_status(
    root: Path,
    descriptors: Sequence[tuple[str, str, bytes]],
    *,
    checkout: _RoleD2CheckoutBinding | None = None,
) -> None:
    """Allow exactly the canonical staged seed and no checkout residue.

    ``derive_staged_gate_plan`` already refuses ordinary foreign changes.  A
    protected capture also has to reject ignored files, because a Python
    module or Git input hidden by an ignore rule can still influence the exact
    dispatcher launch.  The byte comparison is deliberately an allowlist,
    rather than a best-effort parser: staged replacements for the three
    source-owned seed paths are the only permissible porcelain records.
    """

    expected = b"".join(
        b"M  " + path.encode("utf-8") + b"\0" for path, _base, _staged in descriptors
    )
    bound = checkout or _role_d2_checkout_binding(root)
    try:
        completed = _role_d2_run_bound_git(
            bound,
            "status",
            "--porcelain=v1",
            "-z",
            "--untracked-files=all",
            "--ignored=matching",
        )
    except DispatchRefused as error:
        raise DispatchRefused("cannot read role D2 fixture checkout status") from error
    if completed.returncode != 0 or completed.stdout != expected:
        raise DispatchRefused(
            "role D2 direct capture checkout status is outside the canonical seed allowlist"
        )
    _role_d2_assert_normal_index_flags(root, checkout=bound)


def _role_d2_assert_normal_index_flags(
    root: Path, *, checkout: _RoleD2CheckoutBinding | None = None
) -> None:
    """Reject every assume-unchanged or skip-worktree tracked index entry."""

    bound = checkout or _role_d2_checkout_binding(root)
    try:
        completed = _role_d2_run_bound_git(bound, "ls-files", "-v", "-z")
    except DispatchRefused as error:
        raise DispatchRefused("cannot read role D2 fixture index flags") from error
    if completed.returncode != 0:
        raise DispatchRefused("cannot read role D2 fixture index flags")
    for record in completed.stdout.split(b"\0"):
        if not record:
            continue
        # `ls-files -v -z` emits exactly `<tag><space><path>\0`.  Normal
        # tracked entries use `H`; lowercase `h` is assume-unchanged and `S`
        # is skip-worktree.  Refuse every non-normal or malformed record.
        if len(record) < 3 or record[:2] != b"H " or not record[2:]:
            raise DispatchRefused("role D2 direct capture index flags are not normal")


def _role_d2_git_bytes(
    root: Path,
    revision_path: str,
    label: str,
    *,
    checkout: _RoleD2CheckoutBinding | None = None,
) -> bytes:
    """Read one descriptor-controlled Git blob without a shell or target argv."""

    bound = checkout or _role_d2_checkout_binding(root)
    try:
        completed = _role_d2_run_bound_git(
            bound, "show", "--end-of-options", revision_path
        )
    except DispatchRefused as error:
        raise DispatchRefused(
            f"cannot read {label} from the role D2 checkout"
        ) from error
    if completed.returncode != 0:
        raise DispatchRefused(f"cannot read {label} from the role D2 checkout")
    return completed.stdout


def _role_d2_git_text(
    root: Path,
    *args: str,
    label: str,
    checkout: _RoleD2CheckoutBinding | None = None,
) -> str:
    """Read one closed Git identity field for the target D2 checkout."""

    bound = checkout or _role_d2_checkout_binding(root)
    try:
        completed = _role_d2_run_bound_git(bound, *args)
        output = completed.stdout.decode("utf-8", errors="strict")
    except (DispatchRefused, UnicodeDecodeError) as error:
        raise DispatchRefused(
            f"cannot read {label} from the role D2 checkout"
        ) from error
    if completed.returncode != 0:
        raise DispatchRefused(f"cannot read {label} from the role D2 checkout")
    return output.strip()


def _role_d2_assert_checkout(
    root: Path,
    *,
    head: str,
    head_tree: str,
    index_tree: str,
    descriptors: Sequence[tuple[str, str, bytes]],
    checkout: _RoleD2CheckoutBinding | None = None,
) -> None:
    """Prove this root still carries exactly the committed base plus role seed."""

    if not root.is_dir() or root.is_symlink():
        raise DispatchRefused(
            "role D2 fixture root is not a regular checkout directory"
        )
    bound = checkout or _role_d2_checkout_binding(root)
    actual_head = _role_d2_git_text(
        root,
        "rev-parse",
        "--verify",
        "--end-of-options",
        "HEAD^{commit}",
        label="HEAD",
        checkout=bound,
    )
    actual_head_tree = _role_d2_git_text(
        root,
        "rev-parse",
        "--verify",
        "--end-of-options",
        "HEAD^{tree}",
        label="HEAD tree",
        checkout=bound,
    )
    actual_index_tree = _role_d2_git_text(
        root, "write-tree", label="index tree", checkout=bound
    )
    if (
        actual_head != head
        or actual_head_tree != head_tree
        or actual_index_tree != index_tree
        or actual_index_tree == actual_head_tree
    ):
        raise DispatchRefused("role D2 fixture checkout does not match its bound trees")
    for path, expected_base, staged in descriptors:
        base = _role_d2_git_bytes(
            root, f"HEAD:{path}", f"HEAD blob {path}", checkout=bound
        )
        indexed = _role_d2_git_bytes(
            root, f":{path}", f"index blob {path}", checkout=bound
        )
        worktree = root / path
        if worktree.is_symlink() or not worktree.is_file():
            raise DispatchRefused(f"role D2 fixture worktree path {path} is unsafe")
        try:
            worktree_bytes = worktree.read_bytes()
        except OSError as error:
            raise DispatchRefused(
                f"cannot read role D2 fixture worktree path {path}"
            ) from error
        if (
            hashlib.sha256(base).hexdigest() != expected_base
            or indexed != staged
            or worktree_bytes != staged
        ):
            raise DispatchRefused(
                f"role D2 fixture seed does not match the bound checkout at {path}"
            )


def role_d2_fixture_binding(
    *,
    root: Path,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object,
    _checkout: _RoleD2CheckoutBinding | None = None,
) -> RoleD2FixtureBinding:
    """Derive the exact role fixture plan from a verifier-owned checkout.

    The public function executes no lifecycle gate.  It is deliberately used
    by both primary-cost and semantic validation so a caller cannot claim a
    shorter transcript, cheaper counters, or an arbitrary argv hash for a
    different staged fixture.
    """

    try:
        selected_route = StagedGateRoute(route)
    except (TypeError, ValueError) as error:
        raise DispatchRefused("role D2 fixture route is not closed") from error
    if selected_route not in {
        StagedGateRoute.FULL_V2,
        StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
    }:
        raise DispatchRefused("role D2 fixture route is not an allowed D2 arm")
    checkout = _checkout or _role_d2_checkout_binding(root)
    descriptors = _role_d2_seed_descriptor(root, seed_sha256, seed_entries)
    _role_d2_assert_checkout(
        root,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        descriptors=descriptors,
        checkout=checkout,
    )
    paths = tuple(path for path, _base, _staged in descriptors)
    plan = derive_staged_gate_plan(root, paths, route=selected_route)
    if not plan.executable:
        detail = "; ".join(plan.reasons) or plan.disposition
        raise DispatchRefused(f"role D2 fixture plan is refused: {detail}")
    # The fixed seed is designed to fail in the report reader.  A valid
    # fail-stop transcript therefore includes the derived plan only through
    # that reader; full-staged may have later readers planned, but claiming
    # them as executed would recreate the original plan-vs-execution error.
    try:
        report_index = plan.gates.index(GateId.REPORT_READER)
    except ValueError as error:
        raise DispatchRefused(
            "role D2 fixture plan does not reach the report-reader gate"
        ) from error
    executed_gates = plan.gates[: report_index + 1]
    gate_ids = tuple(gate.value for gate in executed_gates)
    argv_sha256 = tuple(
        _argv_sha256(command) for command in commands_for_gate_ids(executed_gates)
    )
    expected_gates = ROLE_D2_FIXTURE_EXECUTED_GATES[selected_route]
    expected_gate_ids = tuple(gate.value for gate in expected_gates)
    expected_argv_sha256 = tuple(
        _argv_sha256(command) for command in commands_for_gate_ids(expected_gates)
    )
    if gate_ids != expected_gate_ids or argv_sha256 != expected_argv_sha256:
        raise DispatchRefused(
            "role D2 fixture derived an unexpected static action-plan prefix"
        )
    action_plan_sha256 = role_d2_fixture_action_plan_sha256(
        selected_route.value, seed_sha256
    )
    fixture_binding_sha256 = hashlib.sha256(
        _canonical_d2_json(
            {
                "head": head,
                "head_tree": head_tree,
                "index_tree": index_tree,
                "paths": list(paths),
                "schema": ROLE_D2_FIXTURE_BINDING_SCHEMA,
                "seed_sha256": seed_sha256,
            }
        )
    ).hexdigest()
    # Deriving a plan reads the index and may take enough time for a changed
    # checkout to otherwise sneak between validation and return.  Recheck the
    # fixed state immediately before exposing the plan-derived hashes.
    _role_d2_assert_checkout(
        root,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        descriptors=descriptors,
        checkout=checkout,
    )
    final_plan = derive_staged_gate_plan(root, paths, route=selected_route)
    if not final_plan.executable or final_plan.gates != plan.gates:
        raise DispatchRefused(
            "role D2 fixture checkout changed while its plan was being derived"
        )
    return RoleD2FixtureBinding(
        route=selected_route.value,
        gate_ids=gate_ids,
        argv_sha256=argv_sha256,
        action_plan_sha256=action_plan_sha256,
        fixture_binding_sha256=fixture_binding_sha256,
    )


def executed_role_gate_d2_observation(
    stdout: bytes, stderr: bytes, exit_code: int
) -> dict[str, object]:
    """Project a real dispatcher arm from its captured V3 observer stream.

    The helper consumes raw bytes captured by a later verifier.  It validates the
    existing strict observer, exposes the fixed executed GateIds/argv hashes, and
    retains ordinary dispatcher output separately from semantic comparison.  It is
    data-only: it cannot dispatch a command, admit a candidate, or switch a default.
    """

    if type(stdout) is not bytes or type(stderr) is not bytes:
        raise DispatchRefused(
            "role D2 observation requires raw stdout and stderr bytes"
        )
    if type(exit_code) is not int or not -255 <= exit_code <= 255:
        raise DispatchRefused("role D2 observation exit code is malformed")
    try:
        ordinary, transcript = split_executed_gate_observer_output(
            stdout.decode("utf-8", errors="strict")
        )
    except UnicodeDecodeError as error:
        raise DispatchRefused("role D2 stdout is not strict UTF-8") from error
    if not transcript.exit_codes or transcript.exit_codes[-1] != exit_code:
        raise DispatchRefused(
            "role D2 observer exit facts do not match the dispatcher process exit"
        )
    ordinary_bytes = _d2_normalize_output(ordinary.encode("utf-8"))
    normalized_stderr = _d2_normalize_output(stderr)
    gate_ids = [str(gate) for gate in transcript.gate_ids]
    return {
        "schema": ROLE_D2_OBSERVATION_SCHEMA,
        "execution": {
            "argv_sha256": list(transcript.argv_sha256),
            "exit_codes": list(transcript.exit_codes),
            "gate_ids": gate_ids,
            "gate_ids_sha256": hashlib.sha256(_canonical_d2_json(gate_ids)).hexdigest(),
            "launched": transcript.launched,
        },
        "ordinary_stdout_b64": base64.b64encode(ordinary_bytes).decode("ascii"),
        "ordinary_stdout_sha256": hashlib.sha256(ordinary_bytes).hexdigest(),
        "stderr_b64": base64.b64encode(normalized_stderr).decode("ascii"),
        "stderr_sha256": hashlib.sha256(normalized_stderr).hexdigest(),
        "exit_code": exit_code,
    }


def role_d2_fixture_semantic_projection(
    stdout: bytes,
    stderr: bytes,
    exit_code: int,
    *,
    root: Path,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object,
    _checkout: _RoleD2CheckoutBinding | None = None,
) -> bytes:
    """Return the closed semantic assertion for the seeded role D2 fixture.

    Gate count intentionally is *not* part of this projection: it is the primary
    metric under test.  Instead both arms must really reach the report reader and
    fail there for the one seeded, independently parsed missing Goal-tuple label.
    """

    binding = role_d2_fixture_binding(
        root=root,
        route=route,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries=seed_entries,
        _checkout=_checkout,
    )
    observation = executed_role_gate_d2_observation(stdout, stderr, exit_code)
    execution = observation["execution"]
    if not isinstance(execution, dict):  # defensive; this helper owns the producer
        raise DispatchRefused("role D2 execution observation is malformed")
    gate_ids = execution.get("gate_ids")
    observed_argv = execution.get("argv_sha256")
    if (
        type(gate_ids) is not list
        or not gate_ids
        or tuple(gate_ids) != binding.gate_ids
        or gate_ids[-1] != GateId.REPORT_READER.value
        or type(observed_argv) is not list
        or tuple(observed_argv) != binding.argv_sha256
    ):
        raise DispatchRefused(
            "role D2 fixture did not execute and stop at the report-reader gate"
        )
    if exit_code == 0:
        raise DispatchRefused("role D2 fixture did not expose its seeded report defect")
    try:
        rendered_stderr = _d2_normalize_output(stderr).decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        raise DispatchRefused("role D2 stderr is not strict UTF-8") from error
    required = (
        *ROLE_D2_FIXTURE_FAILURES,
        ROLE_D2_FIXTURE_TEST,
        ROLE_D2_FIXTURE_REPORT,
        ROLE_D2_FIXTURE_MISSING_LABEL,
        f"FAILED (failures={len(ROLE_D2_FIXTURE_FAILURES)})",
    )
    missing = [fragment for fragment in required if fragment not in rendered_stderr]
    if missing or rendered_stderr.count("FAIL:") != len(ROLE_D2_FIXTURE_FAILURES):
        raise DispatchRefused(
            "role D2 fixture report-reader failure is not the one closed seeded defect"
        )
    return _canonical_d2_json(
        {
            "exit_code": exit_code,
            "fixture_binding_sha256": binding.fixture_binding_sha256,
            "fixture_report": ROLE_D2_FIXTURE_REPORT,
            "missing_goal_tuple_labels": [ROLE_D2_FIXTURE_MISSING_LABEL],
            "report_reader_test": ROLE_D2_FIXTURE_TEST,
            "schema": ROLE_D2_SEMANTIC_PROJECTION_SCHEMA,
        }
    )


def _role_d2_capture_seed(root: Path) -> tuple[str, object]:
    """Read the one canonical seed descriptor before a direct fixture launch."""

    trusted_manifest = ROOT / ROLE_D2_FIXTURE_SEED_MANIFEST
    target_manifest = root / ROLE_D2_FIXTURE_SEED_MANIFEST
    if (
        trusted_manifest.is_symlink()
        or not trusted_manifest.is_file()
        or target_manifest.is_symlink()
        or not target_manifest.is_file()
    ):
        raise DispatchRefused("role D2 fixture seed manifest is unavailable")
    try:
        trusted_raw = trusted_manifest.read_bytes()
        target_raw = target_manifest.read_bytes()
    except OSError as error:
        raise DispatchRefused("cannot read role D2 fixture seed manifest") from error
    if target_raw != trusted_raw:
        raise DispatchRefused(
            "role D2 fixture seed manifest differs from the trusted descriptor"
        )
    try:
        parsed = json.loads(trusted_raw.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise DispatchRefused("role D2 fixture seed manifest is not JSON") from error
    # Let the existing descriptor validator own the closed seed grammar and
    # target-byte checks.  This helper only avoids accepting caller-supplied
    # seed facts at the direct-capture entry point.
    seed_sha256 = hashlib.sha256(trusted_raw).hexdigest()
    _role_d2_seed_descriptor(
        root, seed_sha256, parsed.get("entries") if isinstance(parsed, dict) else None
    )
    return seed_sha256, parsed.get("entries") if isinstance(parsed, dict) else None


def _role_d2_capture_checkout_facts(
    root: Path, *, checkout: _RoleD2CheckoutBinding | None = None
) -> tuple[str, str, str]:
    """Derive closed Git identities from the checkout the dispatcher will run."""

    head = _role_d2_git_text(
        root,
        "rev-parse",
        "--verify",
        "--end-of-options",
        "HEAD^{commit}",
        label="HEAD",
        checkout=checkout,
    )
    head_tree = _role_d2_git_text(
        root,
        "rev-parse",
        "--verify",
        "--end-of-options",
        "HEAD^{tree}",
        label="HEAD tree",
        checkout=checkout,
    )
    index_tree = _role_d2_git_text(
        root, "write-tree", label="index tree", checkout=checkout
    )
    return head, head_tree, index_tree


def capture_role_d2_fixture(root: Path, route: str) -> RoleD2DirectCapture:
    """Run exactly one closed role fixture arm and issue an ephemeral proof.

    This is the only launch surface for a protected direct role-fixture
    comparison.  It deliberately accepts no stdout/stderr/argv/runner input:
    it derives the trusted fixture seed and all Git identities itself, then
    invokes this exact dispatcher CLI with fixed path and route arguments,
    ``capture_output=True`` and ``shell=False``.  The returned handle is not a
    durable receipt and cannot be reconstructed from serialized evidence.
    """

    if not isinstance(root, Path):
        raise DispatchRefused("role D2 direct capture root must be a Path")
    try:
        target_root = root.resolve(strict=True)
    except OSError as error:
        raise DispatchRefused(
            "role D2 direct capture root cannot be resolved"
        ) from error
    if target_root.is_symlink() or not target_root.is_dir():
        raise DispatchRefused("role D2 direct capture root is not a checkout directory")
    try:
        selected_route = StagedGateRoute(route)
    except (TypeError, ValueError) as error:
        raise DispatchRefused("role D2 direct capture route is not closed") from error
    if selected_route not in {
        StagedGateRoute.FULL_V2,
        StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
    }:
        raise DispatchRefused("role D2 direct capture route is not an allowed arm")

    checkout = _role_d2_checkout_binding(target_root)
    seed_sha256, seed_entries = _role_d2_capture_seed(target_root)
    descriptors = _role_d2_seed_descriptor(target_root, seed_sha256, seed_entries)
    _role_d2_assert_seed_status(target_root, descriptors, checkout=checkout)
    head, head_tree, index_tree = _role_d2_capture_checkout_facts(
        target_root, checkout=checkout
    )
    with _role_d2_protected_guard_context(checkout):
        binding = role_d2_fixture_binding(
            root=target_root,
            route=selected_route.value,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            seed_entries=seed_entries,
            _checkout=checkout,
        )
    # Recheck immediately before the child starts: a hidden ignored file or
    # foreign staged/worktree change is not evidence for this closed seed.
    _role_d2_assert_seed_status(target_root, descriptors, checkout=checkout)
    argv = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--root",
        str(target_root),
    ]
    for path in ROLE_D2_FIXTURE_PATHS:
        argv.extend(("--path", path))
    argv.extend(("--route", selected_route.value, "--execute", "--observer-json"))
    started_monotonic_ns = time.monotonic_ns()
    try:
        completed = subprocess.run(
            argv,
            cwd=ROOT,
            check=False,
            capture_output=True,
            shell=False,
            env=_role_d2_capture_child_env(checkout),
            timeout=900,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise DispatchRefused(
            "role D2 direct capture could not run the fixed CLI"
        ) from error
    ended_monotonic_ns = time.monotonic_ns()
    _role_d2_assert_seed_status(target_root, descriptors, checkout=checkout)
    if completed.returncode != 1:
        raise DispatchRefused(
            "role D2 direct capture did not expose the closed seeded report defect"
        )
    with _role_d2_protected_guard_context(checkout):
        projection = role_d2_fixture_semantic_projection(
            completed.stdout,
            completed.stderr,
            completed.returncode,
            root=target_root,
            route=selected_route.value,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            seed_entries=seed_entries,
            _checkout=checkout,
        )
    # The command is allowed to execute only the frozen reader tuple; no state
    # transition in the target checkout may hide between plan derivation and
    # proof issue.
    after_head, after_head_tree, after_index_tree = _role_d2_capture_checkout_facts(
        target_root, checkout=checkout
    )
    if (after_head, after_head_tree, after_index_tree) != (head, head_tree, index_tree):
        raise DispatchRefused("role D2 direct capture checkout changed during launch")
    if _role_d2_checkout_binding(target_root) != checkout:
        raise DispatchRefused(
            "role D2 direct capture Git binding changed during launch"
        )
    with _role_d2_protected_guard_context(checkout):
        after_binding = role_d2_fixture_binding(
            root=target_root,
            route=selected_route.value,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            seed_entries=seed_entries,
            _checkout=checkout,
        )
    if after_binding != binding:
        raise DispatchRefused("role D2 direct capture plan changed during launch")
    if not isinstance(seed_entries, list):
        # ``_role_d2_capture_seed`` has already delegated grammar validation;
        # keep this defensive boundary explicit before hashing an issuer fact.
        raise DispatchRefused("role D2 direct capture seed entries are malformed")

    capture = RoleD2DirectCapture(_ROLE_D2_CAPTURE_ISSUER)
    _ROLE_D2_CAPTURE_STATES[capture] = _RoleD2DirectCaptureState(
        root=target_root,
        route=selected_route.value,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries_sha256=hashlib.sha256(
            _canonical_d2_json(seed_entries)
        ).hexdigest(),
        gate_ids=binding.gate_ids,
        argv_sha256=binding.argv_sha256,
        action_plan_sha256=binding.action_plan_sha256,
        fixture_binding_sha256=binding.fixture_binding_sha256,
        semantic_projection_sha256=hashlib.sha256(projection).hexdigest(),
        stdout=completed.stdout,
        stderr=completed.stderr,
        exit_code=completed.returncode,
        started_monotonic_ns=started_monotonic_ns,
        ended_monotonic_ns=ended_monotonic_ns,
    )
    return capture


def _role_d2_direct_capture_state(
    capture: object,
) -> _RoleD2DirectCaptureState:
    """Read one issuer-local capture state; forged handles have no registry row."""

    if (
        type(capture) is not RoleD2DirectCapture
        or getattr(capture, "_issuer", None) is not _ROLE_D2_CAPTURE_ISSUER
    ):
        raise DispatchRefused("role D2 direct capture is not dispatcher-issued")
    state = _ROLE_D2_CAPTURE_STATES.get(capture)
    if state is None:
        raise DispatchRefused("role D2 direct capture has no issuer state")
    return state


def role_d2_direct_capture_facts(capture: object) -> dict[str, object]:
    """Return inert evidence copied from an issuer-local direct capture.

    These facts are intentionally serializable only after a caller chooses how
    to encode the byte streams.  They are *not* the proof: reconstructing this
    mapping cannot pass the capture-pair claim below.
    """

    state = _role_d2_direct_capture_state(capture)
    return {
        "root": str(state.root),
        "route": state.route,
        "head": state.head,
        "head_tree": state.head_tree,
        "index_tree": state.index_tree,
        "seed_sha256": state.seed_sha256,
        "seed_entries_sha256": state.seed_entries_sha256,
        "gate_ids": state.gate_ids,
        "argv_sha256": state.argv_sha256,
        "action_plan_sha256": state.action_plan_sha256,
        "fixture_binding_sha256": state.fixture_binding_sha256,
        "semantic_projection_sha256": state.semantic_projection_sha256,
        "stdout": state.stdout,
        "stderr": state.stderr,
        "exit_code": state.exit_code,
        "started_monotonic_ns": state.started_monotonic_ns,
        "ended_monotonic_ns": state.ended_monotonic_ns,
    }


def claim_role_d2_direct_capture_pair(
    control_capture: object, candidate_capture: object
) -> tuple[dict[str, object], dict[str, object]]:
    """Lease one issuer-local pair until the protected comparator finishes."""

    if control_capture is candidate_capture:
        raise DispatchRefused("role D2 direct captures must be two distinct arms")
    with _ROLE_D2_CAPTURE_LOCK:
        _role_d2_direct_capture_state(control_capture)
        _role_d2_direct_capture_state(candidate_capture)
        captures = (
            cast(RoleD2DirectCapture, control_capture),
            cast(RoleD2DirectCapture, candidate_capture),
        )
        if any(
            capture in _ROLE_D2_CAPTURE_CONSUMED or capture in _ROLE_D2_CAPTURE_LEASED
            for capture in captures
        ):
            raise DispatchRefused("role D2 direct capture has already been consumed")
        _ROLE_D2_CAPTURE_LEASED.update(captures)
    return (
        role_d2_direct_capture_facts(control_capture),
        role_d2_direct_capture_facts(candidate_capture),
    )


def finish_role_d2_direct_capture_pair(
    control_capture: object,
    candidate_capture: object,
    *,
    consume: bool,
) -> None:
    """Release a leased pair; a completed protected comparison consumes it."""

    captures = (
        cast(RoleD2DirectCapture, control_capture),
        cast(RoleD2DirectCapture, candidate_capture),
    )
    with _ROLE_D2_CAPTURE_LOCK:
        if any(capture not in _ROLE_D2_CAPTURE_LEASED for capture in captures):
            raise DispatchRefused("role D2 direct capture pair is not leased")
        _ROLE_D2_CAPTURE_LEASED.difference_update(captures)
        if consume:
            _ROLE_D2_CAPTURE_CONSUMED.update(captures)


def _run_fixed(
    commands: Sequence[GateCommand], root: Path, runner: Run = subprocess.run
) -> tuple[Any, ...]:
    results: list[Any] = []
    for command in commands:
        cwd = (root / command.cwd).resolve()
        result = runner(command.argv, cwd=cwd, shell=False, check=False)
        results.append(result)
        if int(result.returncode) != 0:
            break
    return tuple(results)


def dispatch_plan(
    root: Path, plan: GatePlan, runner: Run = subprocess.run
) -> tuple[Any, ...]:
    """Run a directly derived plan; refused evidence starts no subprocess."""

    if not plan.executable:
        detail = "; ".join(plan.reasons) or plan.disposition
        raise DispatchRefused(f"staged gate plan refused: {detail}")
    commands = commands_for_gate_ids(plan.gates)
    return _run_fixed(commands, root.resolve(), runner)


def dispatch_staged(
    root: Path,
    requested_paths: Sequence[str] | None = None,
    runner: Run = subprocess.run,
    *,
    route: Any = None,
) -> tuple[GatePlan, tuple[Any, ...]]:
    selected_route = StagedGateRoute.FULL_V2 if route is None else route
    if type(selected_route) is not StagedGateRoute:
        raise DispatchRefused("staged gate route is not a closed StagedGateRoute")
    plan = derive_staged_gate_plan(root, requested_paths, route=selected_route)
    return plan, dispatch_plan(root, plan, runner)


_PYTHON_BLOCK = (
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "run",
            "--branch",
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests",
            "-t",
            ".",
        )
    ),
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "report",
            "--include=references/finding_guard.py",
            "--fail-under=91",
        )
    ),
    GateCommand(
        (_PYTHON, "-m", "coverage", "report", "--include=tools/*", "--fail-under=83")
    ),
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "report",
            "--include=references/scratch_workspace.py",
            "--fail-under=83",
        )
    ),
    GateCommand(
        (
            _PYTHON,
            "-m",
            "coverage",
            "report",
            "--include=references/review-cycle-phase-contract.py",
            "--fail-under=85",
        )
    ),
    GateCommand((_PYTHON, "tools/skill_payload_budget.py")),
    GateCommand((_PYTHON, "-m", "ruff", "format", "--check", ".")),
    GateCommand((_PYTHON, "-m", "ruff", "check", ".")),
    GateCommand((_PYTHON, "-m", "mypy")),
)


def _internal_python(root: Path) -> int:
    results = _run_fixed(_PYTHON_BLOCK, root)
    return int(results[-1].returncode) if results else 1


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


def _npm_audit(root: Path) -> int:
    node_root = root / "design-prototype" / "tools"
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


def _internal_node(root: Path) -> int:
    node_root = "design-prototype/tools"
    setup = _run_fixed((GateCommand(("npm", "ci"), node_root),), root)
    if not setup or setup[-1].returncode:
        return int(setup[-1].returncode) if setup else 1
    audit_status = _npm_audit(root)
    if audit_status:
        return audit_status
    commands = tuple(
        GateCommand(("npm", "run", script), node_root)
        for script in ("test", "test:coverage", "format:check", "lint")
    )
    results = _run_fixed(commands, root)
    return int(results[-1].returncode) if results else 1


def _plan_json(plan: GatePlan) -> str:
    return json.dumps(
        {
            "disposition": plan.disposition,
            "route": plan.route.value,
            "gates": [gate.value for gate in plan.gates],
            "paths": [
                {
                    "path": evidence.path,
                    "change": evidence.change,
                    "role": evidence.role.value,
                    "parse_shape": evidence.parse_shape,
                    "reason": evidence.reason,
                }
                for evidence in plan.evidence
            ],
            "reasons": list(plan.reasons),
        },
        sort_keys=True,
    )


def _role_d2_observer_uses_protected_planner(args: argparse.Namespace) -> bool:
    """Recognize only the closed CLI shape launched by direct role capture."""

    return (
        args.execute
        and args.observer_json
        and tuple(args.paths or ()) == ROLE_D2_FIXTURE_PATHS
        and args.route
        in {
            StagedGateRoute.FULL_V2.value,
            StagedGateRoute.CANDIDATE_ROLE_AWARE_V3.value,
        }
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--path", action="append", dest="paths")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument(
        "--route",
        choices=tuple(route.value for route in StagedGateRoute),
        default=StagedGateRoute.FULL_V2.value,
        help=(
            "full-staged-v2 is the default; candidate-role-aware-v3 is an "
            "explicit pre-admission shadow arm"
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
    internal = parser.add_mutually_exclusive_group()
    internal.add_argument("--internal-python-integration", action="store_true")
    internal.add_argument("--internal-shell-integration", action="store_true")
    internal.add_argument("--internal-node-integration", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        print(f"dispatcher refused: --root {root} is not a directory", file=sys.stderr)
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
    if args.internal_python_integration:
        return _internal_python(root)
    if args.internal_shell_integration:
        return _internal_shell(root)
    if args.internal_node_integration:
        return _internal_node(root)

    role_checkout: _RoleD2CheckoutBinding | None = None
    if _role_d2_observer_uses_protected_planner(args):
        try:
            checkout = _role_d2_checkout_binding(root)
            with _role_d2_protected_guard_context(checkout):
                plan = derive_staged_gate_plan(
                    root,
                    args.paths,
                    route=StagedGateRoute(args.route),
                )
            role_checkout = checkout
        except DispatchRefused as error:
            print(f"dispatcher refused: {error}", file=sys.stderr)
            return 1
    else:
        plan = derive_staged_gate_plan(
            root,
            args.paths,
            route=StagedGateRoute(args.route),
        )
    print(_plan_json(plan))
    if not plan.executable:
        return 1
    if not args.execute:
        return 0
    try:
        if role_checkout is None:
            results = dispatch_plan(root, plan)
        else:
            results = dispatch_plan(
                root,
                plan,
                runner=_role_d2_direct_child_runner(role_checkout),
            )
    except DispatchRefused as error:
        print(f"dispatcher refused: {error}", file=sys.stderr)
        return 1
    if args.observer_json:
        try:
            transcript = executed_gate_transcript(plan, results)
        except DispatchRefused as error:
            print(f"dispatcher refused: {error}", file=sys.stderr)
            return 1
        print(_executed_gate_observer_line(transcript))
    return int(results[-1].returncode) if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
