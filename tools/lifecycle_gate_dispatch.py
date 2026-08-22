#!/usr/bin/env python3
"""Execute only closed gate IDs derived from the staged index.

The planner lives in ``references/finding_guard.py``.  This module never reads
Markdown and never parses the planner's stdout: it consumes the in-process plan
object, validates the complete ID set, then runs frozen argv tuples with
``shell=False``.
"""

from __future__ import annotations

import argparse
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
            "full-staged-v2 is the default; candidate-role-aware-v2 is an "
            "explicit pre-admission shadow arm"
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
    return int(results[-1].returncode) if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
