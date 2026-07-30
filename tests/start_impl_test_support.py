"""Small, phase-aware helpers for ``start-impl`` contract tests."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


PHASE_PATHS = {
    "routing": "references/start-impl-routing.md",
    "dispatch": "references/start-impl-dispatch.md",
    "execution": "references/start-impl-execution.md",
    "finalization": "references/start-impl-finalization.md",
}
WORKER_FIXTURE_PATH = "references/start-impl-worker-brief-fixture.json"
WORKER_CONTRACT_PATH = "start-impl/tools/execution_contract.py"
TERMINAL_START = "## NEXT STEP FACTS AND CONSTRAINTS\n"


def read_start_impl_phase(root: Path, phase: str) -> str:
    """Read one declared phase, never a synthetic all-phase bundle."""

    try:
        relative_path = PHASE_PATHS[phase]
    except KeyError as error:
        raise ValueError(f"unknown start-impl phase: {phase}") from error
    return root.joinpath(relative_path).read_text(encoding="utf-8")


def read_start_impl_bundle(root: Path) -> str:
    """Provide the historic synthetic view for legacy contract modules only.

    New tests must call :func:`read_start_impl_phase`: a bundle cannot prove
    which phase owns a statement.  Other established modules still depend on
    this compatibility reader while they migrate.
    """

    kernel = root.joinpath("start-impl", "SKILL.md").read_text(encoding="utf-8")
    prefix, marker, terminal = kernel.partition(TERMINAL_START)
    if not marker:
        raise ValueError("start-impl kernel lost its terminal boundary")
    phases = [
        root.joinpath(relative_path).read_text(encoding="utf-8")
        for relative_path in PHASE_PATHS.values()
    ]
    return "\n\n".join(
        [prefix.rstrip(), *[phase.rstrip() for phase in phases], marker + terminal]
    )


def compile_start_impl_worker_brief(root: Path) -> dict[str, Any]:
    """Compile the canonical JSON workers actually receive from the fixture."""

    module_path = root / WORKER_CONTRACT_PATH
    spec = importlib.util.spec_from_file_location(
        "start_impl_contract_for_routing_tests", module_path
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load worker brief compiler at {module_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    request = json.loads(root.joinpath(WORKER_FIXTURE_PATH).read_text(encoding="utf-8"))
    brief = module.compile_worker_brief(request)
    if not isinstance(brief, dict):  # defensive: the contract's public result
        raise RuntimeError("worker brief compiler returned a non-object payload")
    return brief
