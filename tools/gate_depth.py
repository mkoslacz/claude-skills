#!/usr/bin/env python3
"""Read the repository's fail-closed gate-depth membership declaration.

The declaration is intentionally small and explicit.  A member listed at a
shallow depth must be present in the discovered repository; an absent member
is a refusal rather than a silently shrinking selection.  Members not listed
at either shallow depth resolve to ``full``.  The reader has no result cache
and never records a gate outcome.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
from types import MappingProxyType


DEPTHS = ("fast", "wave", "full")
SHALLOW_DEPTHS = ("fast", "wave")
NODE_SUITE_GLOB = "design-prototype/tools/test/**/*.test.js"

# These memberships are the quiet-machine profile's measured low-cost and
# middle-cost groups.  The selection signal is the measured profile plus I/O,
# flakiness, and blast radius; it is not the test's unit/integration label.
PYTHON_DEPTH_MEMBERS: Mapping[str, frozenset[str]] = MappingProxyType(
    {
        "fast": frozenset(
            {
                "tests.test_binding_behaviour_claim_contract",
                "tests.test_brain_memory_contract",
                "tests.test_brain_memory_setup_contract",
                "tests.test_concurrent_test_run",
                "tests.test_dependency_contract",
                "tests.test_design_prototype_implementation_spec_contract",
                "tests.test_design_prototype_scaffold_contract",
                "tests.test_design_prototype_stakeholder_loop",
                "tests.test_git_spawn_census",
                "tests.test_install_contract",
                "tests.test_launch_preconditions",
                "tests.test_node_runtime_contract",
                "tests.test_outcome_review_achieved_contract",
                "tests.test_project_context_contract",
                "tests.test_quality_feedback_loop_contract",
                "tests.test_session_learnings_invocation_contract",
                "tests.test_skill_payload_budget",
                "tests.test_worker_terminal_record",
            }
        ),
        "wave": frozenset(
            {
                "tests.test_context_packet",
                "tests.test_design_prototype_product_contract",
                "tests.test_falsifiable_card_contract",
                "tests.test_foreign_repo_gate",
                "tests.test_lifecycle_gate_dispatch",
                "tests.test_npm_audit_workflow_contract",
                "tests.test_operator_intake_research_contract",
                "tests.test_protected_runtime_record",
                "tests.test_prototype_delivery_handoff_contract",
                "tests.test_prototype_refresh_workflow_contract",
                "tests.test_review_route_plan",
                "tests.test_version_consistency",
            }
        ),
    }
)


class GateDepthRefused(ValueError):
    """A malformed depth name or stale/ambiguous membership declaration."""


def _validate_depth(depth: str) -> None:
    if depth not in DEPTHS:
        raise GateDepthRefused(
            f"unknown gate depth {depth!r}; expected one of {', '.join(DEPTHS)}"
        )


def _default_declaration(root: Path) -> Mapping[str, frozenset[str]]:
    """Use the shipped declaration only for this repository's real root.

    Contract tests use disposable roots.  Those roots have no shipped
    declaration, so their unlisted members correctly exercise fail-closed
    ``full`` behaviour instead of inheriting unrelated names from this tree.
    """

    repository_root = Path(__file__).resolve().parents[1]
    return PYTHON_DEPTH_MEMBERS if root.resolve() == repository_root else {}


def discover_python_modules(root: Path) -> list[str]:
    """Return the same Python module universe as the concurrent runner."""

    from tools.concurrent_test_run import discover_modules

    return discover_modules(root)


def discover_node_suites(root: Path) -> list[str]:
    """Return declared Node test files in stable order."""

    return sorted(
        path.relative_to(root).as_posix()
        for path in (root / "design-prototype" / "tools" / "test").glob("**/*.test.js")
    )


def _validate_members(
    root: Path, declaration: Mapping[str, frozenset[str]]
) -> tuple[list[str], list[str]]:
    discovered = set(discover_python_modules(root))
    declared: dict[str, str] = {}
    stale: list[str] = []
    overlap: list[str] = []
    for depth in SHALLOW_DEPTHS:
        for member in sorted(declaration.get(depth, frozenset())):
            if member not in discovered:
                stale.append(member)
            previous = declared.get(member)
            if previous is not None:
                overlap.append(f"{member} ({previous}, {depth})")
            else:
                declared[member] = depth
    return stale, overlap


def validate_declaration(
    root: Path, *, declaration: Mapping[str, frozenset[str]] | None = None
) -> None:
    """Refuse stale or multiply-assigned shallow members."""

    selected = _default_declaration(root) if declaration is None else declaration
    unknown = sorted(set(selected) - set(SHALLOW_DEPTHS))
    if unknown:
        raise GateDepthRefused(
            f"declaration uses unsupported depth name(s): {', '.join(unknown)}"
        )
    stale, overlap = _validate_members(root, selected)
    if stale:
        raise GateDepthRefused(
            "declared module(s) were not discovered: " + ", ".join(stale)
        )
    if overlap:
        raise GateDepthRefused(
            "module(s) have more than one declared depth: " + ", ".join(overlap)
        )


def depth_for_module(
    module: str,
    *,
    declaration: Mapping[str, frozenset[str]] | None = None,
) -> str:
    """Resolve one Python member; absence from shallow lists means ``full``."""

    selected = PYTHON_DEPTH_MEMBERS if declaration is None else declaration
    matches = [depth for depth in SHALLOW_DEPTHS if module in selected.get(depth, ())]
    if len(matches) > 1:
        raise GateDepthRefused(
            f"module {module!r} has more than one declared depth: {', '.join(matches)}"
        )
    return matches[0] if matches else "full"


def modules_for_depth(
    depth: str,
    root: Path,
    *,
    declaration: Mapping[str, frozenset[str]] | None = None,
) -> list[str]:
    """Select Python modules for a depth, refusing malformed declarations."""

    _validate_depth(depth)
    selected = _default_declaration(root) if declaration is None else declaration
    validate_declaration(root, declaration=selected)
    modules = discover_python_modules(root)
    if depth == "full":
        return modules
    return [
        module
        for module in modules
        if depth_for_module(module, declaration=selected) == depth
    ]


def all_members(root: Path) -> list[str]:
    """Return Python and Node members in the whole-repository universe."""

    return discover_python_modules(root) + [
        f"node:{path}" for path in discover_node_suites(root)
    ]


def members_for_depth(depth: str, root: Path) -> list[str]:
    """Resolve the whole-repository membership, including Node suites."""

    _validate_depth(depth)
    modules = modules_for_depth(depth, root)
    node = [f"node:{path}" for path in discover_node_suites(root)]
    return modules + (node if depth == "full" else [])


def node_suites_for_depth(depth: str, root: Path) -> list[str]:
    """Node suites are retained at ``full`` until a recall admission exists."""

    _validate_depth(depth)
    return discover_node_suites(root) if depth == "full" else []


def declared_members(
    *, declaration: Mapping[str, frozenset[str]] | None = None
) -> Iterable[tuple[str, str]]:
    """Yield explicit shallow entries for documentation and contract tests."""

    selected = PYTHON_DEPTH_MEMBERS if declaration is None else declaration
    for depth in SHALLOW_DEPTHS:
        for member in sorted(selected.get(depth, ())):
            yield member, depth
