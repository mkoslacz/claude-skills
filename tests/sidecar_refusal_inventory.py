"""Derived, per-code refusal reachability for the immutable sidecar surface.

The inventory starts only from ``SIDECAR_*`` literals raised by production
code. Every non-private reason must then name one real CLI dependency boundary
and the one parser-level harness that executes that boundary. A code may be
``internal`` only when every direct producer is an explicitly listed private
handoff API; there is deliberately no default-to-internal fallback.
"""

from __future__ import annotations

import ast
import copy
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any


WORKSPACE_ROOT = Path(__file__).parents[1]
PRODUCER_FILES = (
    "lineage/storage.py",
    "lineage/model.py",
    "lineage/cli.py",
    "lineage/settlement.py",
)
_CODE_PATTERN = re.compile(r"\b(SIDECAR_[A-Z0-9_]+)\b")
_TEST_METHOD_PATTERN = re.compile(r"^    def (test_[A-Za-z0-9_]+)\(", re.MULTILINE)


def _route(commands: tuple[str, ...], assertions: tuple[str, ...]) -> dict[str, Any]:
    return {"cli_commands": commands, "assertions": assertions}


def _expand_routes(
    target: dict[str, dict[str, Any]],
    codes: tuple[str, ...],
    *,
    commands: tuple[str, ...],
    assertions: tuple[str, ...],
) -> None:
    for code in codes:
        if code in target:
            raise RuntimeError(f"duplicate sidecar refusal route: {code}")
        target[code] = _route(commands, assertions)


# The grouping is only authoring shorthand. ``SIDECAR_REFUSAL_ROUTES`` below
# expands it into one concrete record for every literal producer code.
SIDECAR_REFUSAL_ROUTES: dict[str, dict[str, Any]] = {}

_expand_routes(
    SIDECAR_REFUSAL_ROUTES,
    (
        "SIDECAR_CUTOVER_EVENT_SET_MISMATCH",
        "SIDECAR_CUTOVER_LEGACY_MISMATCH",
        "SIDECAR_CUTOVER_MARKER_CONFLICT",
        "SIDECAR_CUTOVER_MARKER_INVALID",
        "SIDECAR_CUTOVER_MARKER_REQUIRED",
        "SIDECAR_CUTOVER_MARKER_UNREADABLE",
        "SIDECAR_CUTOVER_MARKER_UNWRITABLE",
        "SIDECAR_CUTOVER_MISSING",
        "SIDECAR_CUTOVER_TRANSACTION_MISMATCH",
        "SIDECAR_CUTOVER_TRANSACTION_MISSING",
        "SIDECAR_LEGACY_FILENAME_DIGEST_MISMATCH",
        "SIDECAR_LEGACY_MIGRATION_REQUIRED",
        "SIDECAR_LEGACY_RECOVERY_REQUIRED",
        "SIDECAR_LEGACY_UNAVAILABLE",
        "SIDECAR_LEGACY_UNREADABLE",
    ),
    commands=("sidecar-status", "sidecar-migrate", "append"),
    assertions=(
        "tests/test_lineage_v4_sidecar_storage.py::test_migrate_legacy_preserves_source_bytes_and_uses_one_transaction",
        "tests/test_lineage_v4_sidecar_worktree.py::test_sealed_legacy_mutations_fail_closed_without_an_append",
        "tests/test_lineage_v4_sidecar_worktree.py::test_old_marker_layout_and_legacy_status_fail_closed",
    ),
)


_expand_routes(
    SIDECAR_REFUSAL_ROUTES,
    (
        "SIDECAR_GC_REMOVAL_CONFIRMATION_REQUIRED",
        "SIDECAR_GC_REMOVAL_GRAPH_IMPACT",
        "SIDECAR_GC_REMOVAL_OBJECT_MISMATCH",
        "SIDECAR_GC_REMOVAL_PREFLIGHT_REQUIRES_OBJECT_CONFIRMATION_AND_REMOTE",
        "SIDECAR_GC_REMOVAL_PREFLIGHT_REQUIRED",
        "SIDECAR_GC_REMOVAL_REMOTE_PROOF_REQUIRED",
        "SIDECAR_GC_REMOVAL_STORAGE_UNAVAILABLE",
        "SIDECAR_GC_REMOVAL_TARGET_MISSING",
        "SIDECAR_GC_STORAGE_UNAVAILABLE",
    ),
    commands=("gc", "sidecar-remove-transaction"),
    assertions=(
        "tests/test_lineage_v4_sidecar_worktree.py::test_inventory_classifies_reachable_orphaned_unreadable_and_conflicting_refs",
        "tests/test_lineage_v4_sidecar_worktree.py::test_gc_parser_rejects_ambiguous_cleanup_and_negative_retention_without_mutation",
        "tests/test_lineage_v4_sidecar_worktree.py::test_operator_confirmed_removal_executes_compare_and_delete_exactly_once",
    ),
)

_expand_routes(
    SIDECAR_REFUSAL_ROUTES,
    ("SIDECAR_GC_REMOVAL_RACE_LOST",),
    commands=("sidecar-remove-transaction",),
    assertions=(
        "tests/test_lineage_v4_sidecar_worktree.py::test_removal_compare_and_delete_guard_mutant_is_killed",
    ),
)

_expand_routes(
    SIDECAR_REFUSAL_ROUTES,
    (
        "SIDECAR_REMOTE_FETCH_FAILED",
        "SIDECAR_REMOTE_INVALID",
        "SIDECAR_REMOTE_PUBLISH_FAILED",
        "SIDECAR_REMOTE_RESULT_INVALID",
        "SIDECAR_REMOTE_UNAVAILABLE",
        "SIDECAR_TRANSACTION_COLLISION",
    ),
    commands=("sidecar-fetch", "sidecar-push"),
    assertions=(
        "tests/test_lineage_v4_sidecar_storage.py::test_sidecar_push_is_idempotent_and_preserves_remote_collision",
        "tests/test_lineage_v4_sidecar_storage.py::test_sidecar_fetch_refuses_to_replace_an_immutable_local_ref",
        "tests/test_lineage_v4_sidecar_worktree.py::test_transport_collisions_refuse_before_any_namespace_mutation",
    ),
)

_expand_routes(
    SIDECAR_REFUSAL_ROUTES,
    (
        "SIDECAR_COMMIT_WRITE_FAILED",
        "SIDECAR_ENVELOPE_VALIDATOR_UNAVAILABLE",
        "SIDECAR_EVENT_ALREADY_PUBLISHED",
        "SIDECAR_EVENT_BYTE_COLLISION",
        "SIDECAR_EVENT_BYTE_DIGEST_MISMATCH",
        "SIDECAR_EVENT_DIGEST_INVALID",
        "SIDECAR_EVENT_DIGEST_MISMATCH",
        "SIDECAR_EVENT_INPUT_INVALID",
        "SIDECAR_EVENT_INVALID",
        "SIDECAR_EVENT_UNREADABLE",
        "SIDECAR_GIT_COMMON_DIR_UNAVAILABLE",
        "SIDECAR_GIT_FAILED",
        "SIDECAR_GIT_OBJECT_FORMAT_UNAVAILABLE",
        "SIDECAR_GIT_OBJECT_FORMAT_UNSUPPORTED",
        "SIDECAR_GIT_TIMEOUT",
        "SIDECAR_GIT_UNAVAILABLE",
        "SIDECAR_OBJECT_WRITE_FAILED",
        "SIDECAR_TRANSACTION_DIGEST_INVALID",
        "SIDECAR_TRANSACTION_DIGEST_MISMATCH",
        "SIDECAR_TRANSACTION_EMPTY",
        "SIDECAR_TRANSACTION_METADATA_INVALID",
        "SIDECAR_TRANSACTION_OBJECT_INVALID",
        "SIDECAR_TRANSACTION_PUBLISH_FAILED",
        "SIDECAR_TRANSACTION_REF_DIGEST_MISMATCH",
        "SIDECAR_TRANSACTION_REF_INVALID",
        "SIDECAR_TRANSACTION_TREE_INVALID",
        "SIDECAR_TRANSACTION_UNREADABLE",
        "SIDECAR_TREE_WRITE_FAILED",
    ),
    commands=("append", "sidecar-status", "sidecar-migrate"),
    assertions=(
        "tests/test_lineage_v4_sidecar_storage.py::test_publish_preserves_raw_bytes_without_changing_head_or_worktree",
        "tests/test_lineage_v4_sidecar_storage.py::test_publish_is_idempotent_and_ref_collision_fails_closed",
        "tests/test_lineage_v4_sidecar_worktree.py::test_batch_reader_stays_one_child_for_111_and_1000_event_replays",
    ),
)

_expand_routes(
    SIDECAR_REFUSAL_ROUTES,
    (
        "SIDECAR_WRITE_HANDOFF_CONFLICT",
        "SIDECAR_WRITE_HANDOFF_DISPLACED",
        "SIDECAR_WRITE_HANDOFF_HEAD_UNAVAILABLE",
        "SIDECAR_WRITE_HANDOFF_INVALID",
        "SIDECAR_WRITE_HANDOFF_PRIMARY_REQUIRED",
        "SIDECAR_WRITE_HANDOFF_PRIMARY_UNAVAILABLE",
        "SIDECAR_WRITE_HANDOFF_REPOSITORY_MISMATCH",
        "SIDECAR_WRITE_HANDOFF_TARGET_PRIMARY",
        "SIDECAR_WRITE_HANDOFF_UNAUTHORIZED",
        "SIDECAR_WRITE_HANDOFF_UNREADABLE",
        "SIDECAR_WRITE_HANDOFF_UNWRITABLE",
        "SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED",
    ),
    commands=(
        "append",
        "finalize-pipeline-artifact",
        "finalize-pipeline-verification-batch",
    ),
    assertions=(
        "tests/test_lineage_v4_sidecar_integration.py::test_bounded_handoff_refuses_displaced_linked_and_primary_heads",
        "tests/test_lineage_v4_sidecar_integration.py::test_linked_worktree_append_and_finalizer_share_clean_sidecar_frontier",
    ),
)

_expand_routes(
    SIDECAR_REFUSAL_ROUTES,
    ("SIDECAR_INITIALIZATION_STORAGE_CHANGED",),
    commands=("recover", "append"),
    assertions=(
        "tests/test_lineage_v4_sidecar_storage.py::test_fresh_git_genesis_refuses_any_legacy_recovery_journal",
        "tests/test_lineage_v4_sidecar_worktree.py::test_git_root_bootstrap_journal_recovers_like_an_uninterrupted_control",
    ),
)


# Each public case uses the actual parser and one imported CLI dependency,
# never a patched command handler. The boundary is intentionally named here so
# a new producer cannot be made "internal" merely by omitting a nearby test.
PUBLIC_BOUNDARY_ASSERTION = (
    "tests/test_lineage_v4_sidecar_worktree.py::"
    "test_public_sidecar_refusal_boundaries_use_real_cli_handlers"
)
PUBLIC_BOUNDARY_CONTRACTS: dict[str, dict[str, Any]] = {
    "append": {
        "cli_commands": ("append",),
        "cli_dependency": "lineage.cli.append_lifecycle_event",
    },
    "gc-owner": {
        "cli_commands": ("gc",),
        "cli_dependency": "lineage.cli.require_sidecar_write_owner",
    },
    "gc-parser": {
        "cli_commands": ("gc",),
        "cli_dependency": "lineage.cli.run_gc",
    },
    "gc-preflight": {
        "cli_commands": ("gc",),
        "cli_dependency": "lineage.cli.preflight_orphaned_transaction_removal",
    },
    "gc-storage": {
        "cli_commands": ("gc",),
        "cli_dependency": "lineage.cli.sidecar_transaction_inventory",
    },
    "ingest-review": {
        "cli_commands": ("ingest-review",),
        "cli_dependency": "lineage.cli.ingest_review",
    },
    "sidecar-fetch": {
        "cli_commands": ("sidecar-fetch",),
        "cli_dependency": "lineage.cli.fetch_namespace",
    },
    "sidecar-remove-transaction": {
        "cli_commands": ("sidecar-remove-transaction",),
        "cli_dependency": "lineage.cli.remove_orphaned_transaction",
    },
    "sidecar-migrate": {
        "cli_commands": ("sidecar-migrate",),
        "cli_dependency": "lineage.cli.migrate_legacy",
    },
    "sidecar-push": {
        "cli_commands": ("sidecar-push",),
        "cli_dependency": "lineage.cli.push_namespace",
    },
    "sidecar-status": {
        "cli_commands": ("sidecar-status",),
        "cli_dependency": "lineage.cli.sidecar_status",
    },
}


def _assign_public_boundary(codes: tuple[str, ...], boundary: str) -> None:
    for code in codes:
        record = SIDECAR_REFUSAL_ROUTES[code]
        if "boundary" in record:
            raise RuntimeError(f"duplicate public boundary: {code}")
        record["boundary"] = boundary


_assign_public_boundary(
    (
        "SIDECAR_CUTOVER_EVENT_SET_MISMATCH",
        "SIDECAR_CUTOVER_LEGACY_MISMATCH",
        "SIDECAR_CUTOVER_MARKER_INVALID",
        "SIDECAR_CUTOVER_MARKER_REQUIRED",
        "SIDECAR_CUTOVER_MARKER_UNREADABLE",
        "SIDECAR_CUTOVER_MISSING",
        "SIDECAR_CUTOVER_TRANSACTION_MISMATCH",
        "SIDECAR_CUTOVER_TRANSACTION_MISSING",
        "SIDECAR_EVENT_BYTE_COLLISION",
        "SIDECAR_EVENT_BYTE_DIGEST_MISMATCH",
        "SIDECAR_EVENT_DIGEST_MISMATCH",
        "SIDECAR_EVENT_INVALID",
        "SIDECAR_EVENT_UNREADABLE",
        "SIDECAR_GIT_COMMON_DIR_UNAVAILABLE",
        "SIDECAR_GIT_FAILED",
        "SIDECAR_GIT_TIMEOUT",
        "SIDECAR_GIT_UNAVAILABLE",
        "SIDECAR_LEGACY_FILENAME_DIGEST_MISMATCH",
        "SIDECAR_LEGACY_UNREADABLE",
        "SIDECAR_TRANSACTION_DIGEST_MISMATCH",
        "SIDECAR_TRANSACTION_METADATA_INVALID",
        "SIDECAR_TRANSACTION_OBJECT_INVALID",
        "SIDECAR_TRANSACTION_REF_DIGEST_MISMATCH",
        "SIDECAR_TRANSACTION_REF_INVALID",
        "SIDECAR_TRANSACTION_TREE_INVALID",
        "SIDECAR_TRANSACTION_UNREADABLE",
    ),
    "sidecar-status",
)
_assign_public_boundary(
    (
        "SIDECAR_CUTOVER_MARKER_CONFLICT",
        "SIDECAR_CUTOVER_MARKER_UNWRITABLE",
        "SIDECAR_LEGACY_MIGRATION_REQUIRED",
        "SIDECAR_LEGACY_RECOVERY_REQUIRED",
        "SIDECAR_LEGACY_UNAVAILABLE",
    ),
    "sidecar-migrate",
)
_assign_public_boundary(
    (
        "SIDECAR_COMMIT_WRITE_FAILED",
        "SIDECAR_ENVELOPE_VALIDATOR_UNAVAILABLE",
        "SIDECAR_EVENT_ALREADY_PUBLISHED",
        "SIDECAR_EVENT_DIGEST_INVALID",
        "SIDECAR_EVENT_INPUT_INVALID",
        "SIDECAR_GIT_OBJECT_FORMAT_UNAVAILABLE",
        "SIDECAR_GIT_OBJECT_FORMAT_UNSUPPORTED",
        "SIDECAR_OBJECT_WRITE_FAILED",
        "SIDECAR_TRANSACTION_DIGEST_INVALID",
        "SIDECAR_TRANSACTION_EMPTY",
        "SIDECAR_TRANSACTION_PUBLISH_FAILED",
        "SIDECAR_TREE_WRITE_FAILED",
    ),
    "append",
)
_assign_public_boundary(
    (
        "SIDECAR_GC_REMOVAL_CONFIRMATION_REQUIRED",
        "SIDECAR_GC_REMOVAL_GRAPH_IMPACT",
        "SIDECAR_GC_REMOVAL_OBJECT_MISMATCH",
        "SIDECAR_GC_REMOVAL_REMOTE_PROOF_REQUIRED",
        "SIDECAR_GC_REMOVAL_STORAGE_UNAVAILABLE",
        "SIDECAR_GC_REMOVAL_TARGET_MISSING",
    ),
    "gc-preflight",
)
_assign_public_boundary(
    (
        "SIDECAR_GC_REMOVAL_PREFLIGHT_REQUIRED",
        "SIDECAR_GC_REMOVAL_PREFLIGHT_REQUIRES_OBJECT_CONFIRMATION_AND_REMOTE",
    ),
    "gc-parser",
)
_assign_public_boundary(("SIDECAR_GC_STORAGE_UNAVAILABLE",), "gc-storage")
_assign_public_boundary(("SIDECAR_GC_REMOVAL_RACE_LOST",), "sidecar-remove-transaction")
_assign_public_boundary(
    (
        "SIDECAR_WRITE_HANDOFF_DISPLACED",
        "SIDECAR_WRITE_HANDOFF_HEAD_UNAVAILABLE",
        "SIDECAR_WRITE_HANDOFF_INVALID",
        "SIDECAR_WRITE_HANDOFF_PRIMARY_UNAVAILABLE",
        "SIDECAR_WRITE_HANDOFF_UNAUTHORIZED",
        "SIDECAR_WRITE_HANDOFF_UNREADABLE",
        "SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED",
    ),
    "gc-owner",
)
_assign_public_boundary(
    (
        "SIDECAR_REMOTE_INVALID",
        "SIDECAR_REMOTE_PUBLISH_FAILED",
        "SIDECAR_REMOTE_RESULT_INVALID",
        "SIDECAR_REMOTE_UNAVAILABLE",
        "SIDECAR_TRANSACTION_COLLISION",
    ),
    "sidecar-push",
)
_assign_public_boundary(("SIDECAR_REMOTE_FETCH_FAILED",), "sidecar-fetch")
_assign_public_boundary(("SIDECAR_INITIALIZATION_STORAGE_CHANGED",), "ingest-review")

# These five are emitted only by the programmatic handoff grant/reclaim API;
# no current CLI parser can reach those operations. The audit below checks the
# direct raising functions as well as this declaration, so adding another
# producer silently turns an internal classification into a test failure.
INTERNAL_ONLY_PRODUCERS: dict[str, tuple[str, ...]] = {
    "SIDECAR_WRITE_HANDOFF_CONFLICT": ("lineage/storage.py::_write_handoff",),
    "SIDECAR_WRITE_HANDOFF_PRIMARY_REQUIRED": (
        "lineage/storage.py::grant_sidecar_write_handoff",
        "lineage/storage.py::reclaim_sidecar_write_handoff",
    ),
    "SIDECAR_WRITE_HANDOFF_REPOSITORY_MISMATCH": (
        "lineage/storage.py::grant_sidecar_write_handoff",
    ),
    "SIDECAR_WRITE_HANDOFF_TARGET_PRIMARY": (
        "lineage/storage.py::grant_sidecar_write_handoff",
    ),
    "SIDECAR_WRITE_HANDOFF_UNWRITABLE": (
        "lineage/storage.py::_fsync_parent",
        "lineage/storage.py::_write_handoff",
        "lineage/storage.py::reclaim_sidecar_write_handoff",
    ),
}

for _code, _route_record in SIDECAR_REFUSAL_ROUTES.items():
    _internal_producers = INTERNAL_ONLY_PRODUCERS.get(_code)
    if _internal_producers is not None:
        _route_record.update(
            {
                "surface": "internal",
                "cli_commands": (),
                "assertions": (),
                "classification": "private_handoff_api_without_cli_command",
                "internal_producers": _internal_producers,
            }
        )
        continue
    _boundary = _route_record.get("boundary")
    if not isinstance(_boundary, str):
        raise RuntimeError(f"missing public boundary: {_code}")
    _contract = PUBLIC_BOUNDARY_CONTRACTS.get(_boundary)
    if _contract is None:
        raise RuntimeError(f"unknown public boundary: {_boundary}")
    _route_record.update(
        {
            "surface": "public",
            "cli_commands": _contract["cli_commands"],
            "assertions": (PUBLIC_BOUNDARY_ASSERTION,),
        }
    )


# Each probe executes a no-op mutation of the central guard and asserts that
# the original control assertion then fails.  This is stronger than listing a
# nearby test name: it proves the test would kill removal of the guard.
SIDECAR_MUTATION_PROBES = {
    "transport_collision": {
        "guard": "lineage/storage.py::_require_no_transaction_collision",
        "cli_commands": ("sidecar-push",),
        "assertion": "tests/test_lineage_v4_sidecar_worktree.py::test_transport_collision_guard_mutant_is_killed",
    },
    "sealed_legacy": {
        "guard": "lineage/storage.py::_validate_cutover_marker",
        "cli_commands": ("sidecar-status", "sidecar-migrate"),
        "assertion": "tests/test_lineage_v4_sidecar_worktree.py::test_cutover_seal_guard_mutant_is_killed",
    },
    "frontier_cas": {
        "guard": "lineage/model.py::normalize_heads",
        "cli_commands": ("append",),
        "assertion": "tests/test_lineage_v4_sidecar_worktree.py::test_frontier_cas_guard_mutant_is_killed",
    },
    "settlement_direct_child": {
        "guard": "lineage/settlement.py::_require_direct_child",
        "cli_commands": ("finalize-pipeline-artifact",),
        "assertion": "tests/test_lineage_v4_sidecar_worktree.py::test_settlement_direct_child_guard_mutant_is_killed",
    },
    "recovery_pending_journal": {
        "guard": "lineage/model.py::_raise_if_initialization_pending",
        "cli_commands": ("recover",),
        "assertion": "tests/test_lineage_v4_sidecar_worktree.py::test_recovery_pending_guard_mutant_is_killed",
    },
}


def producer_sources(root: Path = WORKSPACE_ROOT) -> dict[str, str]:
    """Read the exact source inputs used by the production refusal census."""

    return {
        relative: (root / relative).read_text(encoding="utf-8")
        for relative in PRODUCER_FILES
    }


def discover_sidecar_producers(
    sources: Mapping[str, str] | None = None,
) -> dict[str, list[str]]:
    """Return only reason literals that production actually raises.

    Strings in ``__all__``, documentation or a schema constant are not refusal
    producers. Discovery admits direct ``raise`` expressions, explicit
    ``error=``/``reason=`` arguments passed to a refusal helper, and structured
    result ``reason`` fields. That retains dynamic helper producers such as
    ``_line(..., error="SIDECAR_...")`` without treating every source string
    as an error contract.
    """

    details = _discover_sidecar_raise_details(sources)
    return {
        code: sorted({site for site, _function in values})
        for code, values in sorted(details.items())
    }


def discover_sidecar_producer_functions(
    sources: Mapping[str, str] | None = None,
) -> dict[str, set[str]]:
    """Return direct raising functions for the narrow internal-only audit."""

    return {
        code: {function for _site, function in values}
        for code, values in _discover_sidecar_raise_details(sources).items()
    }


def _discover_sidecar_raise_details(
    sources: Mapping[str, str] | None = None,
) -> dict[str, list[tuple[str, str]]]:
    selected = producer_sources() if sources is None else dict(sources)
    discovered: dict[str, list[tuple[str, str]]] = {}

    class RaiseVisitor(ast.NodeVisitor):
        def __init__(self, relative: str) -> None:
            self.relative = relative
            self.functions: list[str] = []

        def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
            self.functions.append(node.name)
            self.generic_visit(node)
            self.functions.pop()

        def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
            self.functions.append(node.name)
            self.generic_visit(node)
            self.functions.pop()

        def visit_Raise(self, node: ast.Raise) -> None:
            if node.exc is not None:
                self._record(node.exc)
            self.generic_visit(node)

        def visit_Call(self, node: ast.Call) -> None:
            for keyword in node.keywords:
                if keyword.arg in {"error", "reason", "storage_reason"}:
                    self._record(keyword.value)
            self.generic_visit(node)

        def visit_Assign(self, node: ast.Assign) -> None:
            if any(
                isinstance(target, ast.Name)
                and target.id in {"reason", "storage_reason"}
                for target in node.targets
            ):
                self._record(node.value)
            self.generic_visit(node)

        def visit_Dict(self, node: ast.Dict) -> None:
            for key, value in zip(node.keys, node.values, strict=True):
                if isinstance(key, ast.Constant) and key.value in {
                    "reason",
                    "storage_reason",
                }:
                    self._record(value)
            self.generic_visit(node)

        def _record(self, node: ast.AST) -> None:
            function = self.functions[-1] if self.functions else "<module>"
            for descendant in ast.walk(node):
                if not isinstance(descendant, ast.Constant) or not isinstance(
                    descendant.value, str
                ):
                    continue
                for code in _CODE_PATTERN.findall(descendant.value):
                    discovered.setdefault(code, []).append(
                        (
                            f"{self.relative}:{descendant.lineno}",
                            f"{self.relative}::{function}",
                        )
                    )

    for relative, source in selected.items():
        visitor = RaiseVisitor(relative)
        visitor.visit(ast.parse(source, filename=relative))
    return {code: sorted(set(values)) for code, values in sorted(discovered.items())}


def _test_source(
    relative: str,
    root: Path,
    test_sources: Mapping[str, str] | None = None,
) -> str | None:
    if test_sources is not None and relative in test_sources:
        return test_sources[relative]
    try:
        return (root / relative).read_text(encoding="utf-8")
    except OSError:
        return None


def _assertion_exists(
    assertion_id: str,
    root: Path,
    test_sources: Mapping[str, str] | None = None,
) -> bool:
    """Check a stable ``path::test_method`` assertion identifier."""

    try:
        relative, method = assertion_id.split("::", 1)
    except ValueError:
        return False
    if not relative.startswith("tests/") or not method.startswith("test_"):
        return False
    source = _test_source(relative, root, test_sources)
    if source is None:
        return False
    return method in set(_TEST_METHOD_PATTERN.findall(source))


def _assertion_is_cli_boundary_harness(
    assertion_id: str,
    root: Path,
    test_sources: Mapping[str, str] | None = None,
) -> bool:
    """Require the generic assertion to execute parser + dependency boundary.

    One parameterized method runs every route record, so individual code
    literals intentionally live in the route inventory rather than being
    copied into a giant test body. Its AST must nevertheless retain the three
    essential operations: invoke ``run_cli``, patch a concrete imported
    dependency, and iterate the route inventory.
    """

    try:
        relative, method = assertion_id.split("::", 1)
    except ValueError:
        return False
    source = _test_source(relative, root, test_sources)
    if source is None:
        return False
    try:
        tree = ast.parse(source, filename=relative)
    except SyntaxError:
        return False
    function = next(
        (
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name == method
        ),
        None,
    )
    if function is None:
        return False
    has_assertion = any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr.startswith("assert")
        for node in ast.walk(function)
    )
    names = {node.id for node in ast.walk(function) if isinstance(node, ast.Name)}
    return has_assertion and {
        "run_cli",
        "patch",
        "SIDECAR_REFUSAL_ROUTES",
    }.issubset(names)


def _guard_exists(locator: str, sources: Mapping[str, str]) -> bool:
    """Check a stable ``path::function`` mutation-boundary identifier."""

    try:
        relative, function = locator.split("::", 1)
        source = sources[relative]
    except (KeyError, ValueError):
        return False
    tree = ast.parse(source, filename=relative)
    return any(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == function
        for node in ast.walk(tree)
    )


def audit_sidecar_refusal_inventory(
    *,
    sources: Mapping[str, str] | None = None,
    routes: Mapping[str, Mapping[str, Any]] | None = None,
    cli_commands: set[str],
    cli_handlers: set[str],
    root: Path = WORKSPACE_ROOT,
    test_sources: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Produce the per-code producer → CLI → assertion record and its gaps."""

    selected_sources = producer_sources() if sources is None else dict(sources)
    producers = discover_sidecar_producers(selected_sources)
    producer_functions = discover_sidecar_producer_functions(selected_sources)
    selected_routes = SIDECAR_REFUSAL_ROUTES if routes is None else routes
    producer_codes = set(producers)
    route_codes = set(selected_routes)
    missing_routes = sorted(producer_codes - route_codes)
    stale_routes = sorted(route_codes - producer_codes)
    bad_cli_routes: dict[str, list[str]] = {}
    missing_assertions: dict[str, list[str]] = {}
    invalid_internal_classification: dict[str, list[str]] = {}
    invalid_public_reachability: dict[str, list[str]] = {}
    records: list[dict[str, Any]] = []
    for code in sorted(producer_codes & route_codes):
        route = selected_routes[code]
        surface = route.get("surface")
        commands = tuple(route.get("cli_commands", ()))
        assertions = tuple(route.get("assertions", ()))
        if surface == "internal":
            defects: list[str] = []
            if commands:
                defects.append("cli_commands")
            if assertions:
                defects.append("assertions")
            if route.get("classification") != "private_handoff_api_without_cli_command":
                defects.append("classification")
            expected_producers = set(INTERNAL_ONLY_PRODUCERS.get(code, ()))
            actual_producers = producer_functions.get(code, set())
            if not expected_producers or actual_producers != expected_producers:
                defects.append("api_entrypoints")
            if tuple(route.get("internal_producers", ())) != tuple(
                INTERNAL_ONLY_PRODUCERS.get(code, ())
            ):
                defects.append("declared_api_entrypoints")
            if defects:
                invalid_internal_classification[code] = defects
            records.append(
                {
                    "code": code,
                    "producer_sites": producers[code],
                    "surface": surface,
                    "cli_commands": [],
                    "assertions": [],
                    "classification": route.get("classification"),
                    "api_entrypoints": list(route.get("internal_producers", ())),
                }
            )
            continue
        if surface != "public":
            invalid_public_reachability[code] = ["surface"]
        boundary = route.get("boundary")
        contract = (
            PUBLIC_BOUNDARY_CONTRACTS.get(boundary)
            if isinstance(boundary, str)
            else None
        )
        if contract is None:
            invalid_public_reachability.setdefault(code, []).append("boundary")
        elif commands != tuple(contract["cli_commands"]):
            invalid_public_reachability.setdefault(code, []).append("cli_commands")
        if assertions != (PUBLIC_BOUNDARY_ASSERTION,):
            invalid_public_reachability.setdefault(code, []).append("assertion")
        invalid_commands = sorted(
            command
            for command in commands
            if command not in cli_commands or command not in cli_handlers
        )
        invalid_assertions = sorted(
            assertion
            for assertion in assertions
            if not _assertion_exists(assertion, root, test_sources)
        )
        if not commands:
            invalid_commands.append("<missing>")
        if not assertions:
            invalid_assertions.append("<missing>")
        if invalid_commands:
            bad_cli_routes[code] = invalid_commands
        if invalid_assertions:
            missing_assertions[code] = invalid_assertions
        if not _assertion_is_cli_boundary_harness(
            PUBLIC_BOUNDARY_ASSERTION, root, test_sources
        ):
            missing_assertions.setdefault(code, []).append("cli_boundary_harness")
        records.append(
            {
                "code": code,
                "producer_sites": producers[code],
                "surface": surface,
                "cli_commands": list(commands),
                "assertions": list(assertions),
                "boundary": boundary,
                "cli_dependency": None
                if contract is None
                else contract["cli_dependency"],
            }
        )
    mutation_gaps: dict[str, list[str]] = {}
    mutation_records: list[dict[str, Any]] = []
    for name, probe in sorted(SIDECAR_MUTATION_PROBES.items()):
        missing: list[str] = []
        guard = probe["guard"]
        commands = tuple(probe["cli_commands"])
        assertion = probe["assertion"]
        if not _guard_exists(guard, selected_sources):
            missing.append("guard")
        if not commands or any(
            command not in cli_commands or command not in cli_handlers
            for command in commands
        ):
            missing.append("cli_commands")
        if not _assertion_exists(assertion, root, test_sources):
            missing.append("assertion")
        if missing:
            mutation_gaps[name] = missing
        mutation_records.append(
            {
                "name": name,
                "guard": guard,
                "cli_commands": list(commands),
                "assertion": assertion,
            }
        )
    return {
        "records": records,
        "mutation_probes": mutation_records,
        "counts": {
            "producer_codes": len(producer_codes),
            "records": len(records),
            "producer_sites": sum(len(sites) for sites in producers.values()),
        },
        "gaps": {
            "missing_routes": missing_routes,
            "stale_routes": stale_routes,
            "invalid_cli_commands": bad_cli_routes,
            "missing_assertions": missing_assertions,
            "internal_classification": invalid_internal_classification,
            "public_reachability": invalid_public_reachability,
            "mutation_probes": mutation_gaps,
        },
        "zero_gap_counts": {
            "missing_routes": len(missing_routes),
            "stale_routes": len(stale_routes),
            "invalid_cli_commands": len(bad_cli_routes),
            "missing_assertions": len(missing_assertions),
            "internal_classification": len(invalid_internal_classification),
            "public_reachability": len(invalid_public_reachability),
            "mutation_probes": len(mutation_gaps),
        },
    }


def mutated_routes_without(code: str) -> dict[str, dict[str, Any]]:
    """Test-only copy that models removal of one explicit route mapping."""

    result = copy.deepcopy(SIDECAR_REFUSAL_ROUTES)
    result.pop(code)
    return result
