#!/usr/bin/env python3
"""Execute only closed gate IDs derived from the staged index.

The planner lives in ``references/finding_guard.py``.  This module never reads
Markdown and never parses the planner's stdout: it consumes the in-process plan
object, validates the complete ID set, then runs frozen argv tuples with
``shell=False``.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType, ModuleType
from typing import Any, Protocol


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
        results = dispatch_plan(root, plan)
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
