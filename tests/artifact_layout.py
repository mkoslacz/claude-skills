"""The suite's one artifact-layout seam: the selector, the import hook and the census.

``PLUMBRULE_TEST_ARTIFACT_LAYOUT`` selects the lifecycle layout a test process runs in:
``legacy`` (the default) or ``new``. Under ``new``, ``tests/__init__.py`` installs a
meta-path finder that compiles every ``tests.*`` module from its source with each ``str``
constant's artifact root moved under the toolkit root, so a fixture spelled
``docs/audits/x.md`` is written and read at ``docs/plumbrule/audits/x.md``. A constant
passed straight to :func:`identity` is left as spelled, because it names a folded
identity rather than a path (`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01`).

The census places every lifecycle test module: in ``LANE`` (`G-421-Q3`'s 11), or in
``NOT_IN_LANE`` with its reason. A bare ``"audits"``/``"impl-guides"`` segment in a lane
module is a spelling the hook cannot move, so each one is written as a full literal or
keyed in ``NOT_A_LIFECYCLE_SEGMENT`` with its reason. ``tests.test_artifact_layout`` holds
both tables to the live tree.

This module is never rewritten itself, and imports no ``tests`` module.
"""

from __future__ import annotations

import ast
import importlib.abc
import importlib.machinery
import os
import re
import sys
from collections.abc import Mapping, MutableMapping, Sequence
from pathlib import Path, PurePosixPath
from types import CodeType, ModuleType

from tools.lifecycle_paths import (
    ARTIFACT_ROOTS,
    TOOLKIT_ROOT,
    canonical_ref,
    toolkit_root_spelling,
)

SELECTOR = "PLUMBRULE_TEST_ARTIFACT_LAYOUT"
LEGACY_LAYOUT = "legacy"
NEW_LAYOUT = "new"
LAYOUTS = (LEGACY_LAYOUT, NEW_LAYOUT)

_PACKAGE = __name__.rpartition(".")[0]
#: The modules the hook never rewrites: this seam and the gate-class declarations.
NEVER_REWRITTEN = frozenset({__name__, f"{_PACKAGE}.gate_scope"})

#: ``docs/audits`` -> ``docs/plumbrule/audits``, one entry per artifact root.
_NEW_ROOT = {
    root.rstrip("/"): toolkit_root_spelling(root).rstrip("/") for root in ARTIFACT_ROOTS
}
#: A root, with or without its trailing slash, that no word character or ``/`` precedes
#: and no path character continues — never ``docs/audit-trail`` or ``docs/auditsy``.
_ROOT_OCCURRENCE = re.compile(
    r"(?<![\w/])(?:" + "|".join(map(re.escape, _NEW_ROOT)) + r")(?![\w.-])"
)


def selected_layout(environ: Mapping[str, str] = os.environ) -> str:
    """The layout ``environ`` selects; an unknown value stops the process by name."""

    layout = environ.get(SELECTOR, LEGACY_LAYOUT)
    if layout not in LAYOUTS:
        raise SystemExit(
            f"{SELECTOR}={layout!r} selects no artifact layout; "
            f"use one of {', '.join(LAYOUTS)}"
        )
    return layout


def rewrite_spelling(text: str) -> str:
    """``text`` with every artifact-root occurrence moved under the toolkit root."""

    return _ROOT_OCCURRENCE.sub(lambda match: _NEW_ROOT[match.group()], text)


def identity(ref: str) -> str:
    """The folded identity of ``ref``; the hook leaves a constant passed here unrewritten."""

    return canonical_ref(ref)


def _calls_identity(node: ast.Call) -> bool:
    function = node.func
    if isinstance(function, ast.Attribute):
        return function.attr == identity.__name__
    return isinstance(function, ast.Name) and function.id == identity.__name__


def _is_str_constant(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


class _LayoutRewrite(ast.NodeTransformer):
    """Rewrite every ``str`` constant, f-string parts included, except ``identity``'s."""

    def visit_Call(self, node: ast.Call) -> ast.AST:
        if not _calls_identity(node):
            return self.generic_visit(node)
        node.func = self.visit(node.func)
        node.args = [
            arg if _is_str_constant(arg) else self.visit(arg) for arg in node.args
        ]
        node.keywords = [self.visit(keyword) for keyword in node.keywords]
        return node

    def visit_Constant(self, node: ast.Constant) -> ast.AST:
        if not isinstance(node.value, str):
            return node
        rewritten = rewrite_spelling(node.value)
        if rewritten == node.value:
            return node
        return ast.copy_location(ast.Constant(rewritten), node)


def rewritten_tree(source: str | bytes, filename: str = "<layout>") -> ast.Module:
    """``source`` parsed and rewritten for layout ``new``."""

    tree = _LayoutRewrite().visit(ast.parse(source, filename=filename))
    return ast.fix_missing_locations(tree)


class _LayoutLoader(importlib.machinery.SourceFileLoader):
    """Compile from source every time, and write no bytecode a legacy import could read."""

    def get_code(self, fullname: str) -> CodeType:
        path = self.get_filename(fullname)
        tree = rewritten_tree(self.get_data(path), path)
        return compile(tree, path, "exec", dont_inherit=True)


class LayoutFinder(importlib.abc.MetaPathFinder):
    """Load every ``tests.*`` source module but ``NEVER_REWRITTEN`` through the rewrite."""

    def find_spec(
        self,
        fullname: str,
        path: Sequence[str] | None,
        target: ModuleType | None = None,
    ) -> importlib.machinery.ModuleSpec | None:
        if not fullname.startswith(f"{_PACKAGE}.") or fullname in NEVER_REWRITTEN:
            return None
        spec = importlib.machinery.PathFinder.find_spec(fullname, path)
        if spec is None or not isinstance(
            spec.loader, importlib.machinery.SourceFileLoader
        ):
            return spec
        assert spec.origin is not None
        spec.loader = _LayoutLoader(fullname, spec.origin)
        return spec


def install_selected_layout(environ: MutableMapping[str, str] = os.environ) -> str:
    """Read the selector once, hide it from children, and hook ``tests.*`` under ``new``.

    The selector reaches only the process it selects: a child a lane test starts — a
    dispatcher gate, a nested reader run or a CLI — runs the shipped modules.
    """

    layout = selected_layout(environ)
    environ.pop(SELECTOR, None)
    if layout == NEW_LAYOUT and not any(
        isinstance(finder, LayoutFinder) for finder in sys.meta_path
    ):
        sys.meta_path.insert(0, LayoutFinder())
    return layout


# --- the census -------------------------------------------------------------------------

#: `G-421-Q3`'s lane, by module stem; the runner adds the package.
LANE = frozenset(
    {
        "test_round_close",
        "test_round_close_2",
        "test_wave_driver",
        "test_wave_driver_2",
        "test_wave_driver_routes",
        "test_finding_guard",
        "test_finding_guard_2",
        "test_report_preflight",
        "test_context_packet",
        "test_lifecycle_paths",
        "test_round_evidence",
    }
)

#: Product differentials held to their filed review findings by the runner.
KNOWN_DIFFERENTIAL: dict[str, str] = {
    "tests.test_round_close.LedgerInitTests.test_a_metadata_successor_keeps_its_predecessor_spent_rounds": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close.RoundCloseReplayTests.test_committed_ledger_resumes_cost_only_at_the_next_round": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close.RoundCloseReplayTests.test_eleven_attempt_metadata_correction_preflight_then_real_replay": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close.RoundCloseReplayTests.test_spent_bound_prevents_a_resumed_launch": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_a_committed_grant_without_a_later_cycle_is_named_as_unused": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_a_target_iv_replan_s_failed_report_is_no_verification": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_a_target_iv_replan_s_own_verification_still_refuses": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_chained_grants_are_admitted_when_each_one_is_used": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_grant_without_reservation_and_unrelated_result_refuse": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_later_terminal_ledger_copy_does_not_change_the_cutoff_proof": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_planned_cycle_zero_after_repair_is_a_valid_continuation_row": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_public_preflight_progress_and_resume_reader_keep_one_attempt": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_second_successor_and_unproven_resume_lineage_refuse": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_self_consistent_cost_row_cannot_exceed_the_finite_grant": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_verification_before_successor_blocks_but_future_one_does_not": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.InitialContinuationTests.test_correct_supplement_successor_is_exact_and_resume_reads_it": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_round_close_2.ScopedOutcomeDeclaredScopeTests.test_scoped_outcome_replays_its_declared_scope_evidence_table": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_changed_digest_selects_every_recursive_original_for_full_read": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_exact_committed_bytes_digests_coverage_and_package_tuple": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_hostile_packet_shapes_refuse_to_trusted_full_reads": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_malformed_cli_packet_uses_trusted_requests_for_full_reads": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_mixed_valid_and_invalid_links_keep_every_discovered_original": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_recursive_parse_refusal_keeps_every_discovered_original": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_reference_refusal_keeps_a_later_valid_exact_link": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_rejected_packet_cannot_inject_an_extra_fallback_path": "docs/audits/pragmatic-review-report-v158.md#CR-01",
    "tests.test_context_packet.LosslessContextPacketTests.test_verifier_binds_the_packet_to_caller_supplied_request_order": "docs/audits/pragmatic-review-report-v158.md#CR-01",
}

_SEAM_BUILDS_BOTH = (
    "builds both layouts through DeliveryFlowFixture.artifact_root, the end-to-end seam"
)
_BUILDS_NEW_ITSELF = "builds layout new itself"
_OUTSIDE_THE_LANE = (
    "outside G-421-Q3's lane; widening it is the specification's P1, "
    "unanswered and not promoted"
)

#: Every lifecycle test module outside ``LANE``, by stem, with its reason.
NOT_IN_LANE: dict[str, str] = {
    "test_admission_parity_e2e": _SEAM_BUILDS_BOTH,
    "test_admission_parity_e2e_3": _OUTSIDE_THE_LANE,
    "test_codex_native_flow": _OUTSIDE_THE_LANE,
    "test_codex_thread": _OUTSIDE_THE_LANE,
    "test_codex_wave": _OUTSIDE_THE_LANE,
    "test_consumer_chain_e2e": _SEAM_BUILDS_BOTH,
    "test_continuous_mode_contract": _OUTSIDE_THE_LANE,
    "test_delivery_flow_e2e": _SEAM_BUILDS_BOTH,
    "test_delivery_flow_e2e_4": _SEAM_BUILDS_BOTH,
    "test_durable_projection": _OUTSIDE_THE_LANE,
    "test_evidence_retention": _OUTSIDE_THE_LANE,
    "test_falsifiable_card_contract": _OUTSIDE_THE_LANE,
    "test_foreign_repo_gate": _OUTSIDE_THE_LANE,
    "test_global_gate_resumption": _OUTSIDE_THE_LANE,
    "test_goal_loop_contract": _OUTSIDE_THE_LANE,
    "test_historical_reader_corrections": _OUTSIDE_THE_LANE,
    "test_implementation_authorship": _OUTSIDE_THE_LANE,
    "test_inner_redispatch": _OUTSIDE_THE_LANE,
    "test_launch_outcome_routes": _OUTSIDE_THE_LANE,
    "test_launch_preconditions": _OUTSIDE_THE_LANE,
    "test_lifecycle_gate_dispatch": _OUTSIDE_THE_LANE,
    "test_lightweight_contract": _OUTSIDE_THE_LANE,
    "test_measurement_corrections": _OUTSIDE_THE_LANE,
    "test_observation_correction": _OUTSIDE_THE_LANE,
    "test_observation_targets": _OUTSIDE_THE_LANE,
    "test_observation_zero": _OUTSIDE_THE_LANE,
    "test_outcome_measurement_recovery": _BUILDS_NEW_ITSELF,
    "test_outcome_measurement_recovery_refusals": _OUTSIDE_THE_LANE,
    "test_protected_codex_flow": _OUTSIDE_THE_LANE,
    "test_protected_codex_guards": _OUTSIDE_THE_LANE,
    "test_protected_gate_evidence": _OUTSIDE_THE_LANE,
    "test_protected_on_demand_e2e": _SEAM_BUILDS_BOTH,
    "test_protected_runtime_record": _OUTSIDE_THE_LANE,
    "test_reader_dependencies": _OUTSIDE_THE_LANE,
    "test_reader_repair_evidence": _OUTSIDE_THE_LANE,
    "test_replan_admission_e2e": _SEAM_BUILDS_BOTH,
    "test_report_content_contract": _OUTSIDE_THE_LANE,
    "test_report_content_contract_2": _OUTSIDE_THE_LANE,
    "test_report_content_contract_3": _OUTSIDE_THE_LANE,
    "test_report_kit": _OUTSIDE_THE_LANE,
    "test_resume_closures": _OUTSIDE_THE_LANE,
    "test_review_cycle_phase_contract": _OUTSIDE_THE_LANE,
    "test_round_close_effect_branch": _OUTSIDE_THE_LANE,
    "test_round_close_outcome_recovery_2": _OUTSIDE_THE_LANE,
    "test_round_close_outcome_resume": _OUTSIDE_THE_LANE,
    "test_runtime_execution_contract": _OUTSIDE_THE_LANE,
    "test_skill_behaviour": _OUTSIDE_THE_LANE,
    "test_source_field_census": _OUTSIDE_THE_LANE,
    "test_source_reports_correction": _OUTSIDE_THE_LANE,
    "test_source_reports_correction_e2e": _SEAM_BUILDS_BOTH,
    "test_terminal_abort_recovery": _OUTSIDE_THE_LANE,
    "test_terminal_effect_branch": _OUTSIDE_THE_LANE,
    "test_terminal_effect_gate": _OUTSIDE_THE_LANE,
    "test_terminal_owner": _OUTSIDE_THE_LANE,
    "test_terminal_owner_2": _OUTSIDE_THE_LANE,
    "test_terminal_owner_3": _OUTSIDE_THE_LANE,
    "test_verification_checks": _OUTSIDE_THE_LANE,
    "test_worker_terminal_record": _OUTSIDE_THE_LANE,
}

_CLASSIFIED_BY_HAND = (
    "the test migrates its own legacy fixture into docs/plumbrule/ by hand; the segment "
    "names the moved kinds, which its subject, the alias across a move, needs in both "
    "lane layouts"
)

#: A lane module's bare-segment site that names no fixture path, keyed by ``path:function``.
NOT_A_LIFECYCLE_SEGMENT: dict[str, str] = {
    "tests/test_round_close.py:test_toolkit_root_aliases_and_same_attempt_report_successor": (
        _CLASSIFIED_BY_HAND
    ),
    "tests/test_wave_driver.py:test_the_newest_stamped_guide_carries_distinct_card_headings": (
        "the test globs this repository's own committed guides under ROOT, which the "
        "toolkit keeps under its legacy root; not a fixture path"
    ),
    "tests/test_report_preflight.py:test_both_readers_refuse_malformed_source_tuples_and_author_mutations": (
        "a substring each mutation replaces inside a Source path the hook has already "
        "rewritten; it joins no path"
    ),
    "tests/test_context_packet.py:repository": (
        "the hand-built two-layout helper joins the segment to its own artifact_root "
        "parameter, so each OnDemandArtifactRootTests case builds the layout it names in "
        "both lane layouts"
    ),
}

#: A lifecycle reader's source names one of these.
_READER_MARKS = ("lifecycle_paths", "_canonical_artifact_path", "canonical_ref")
#: A string constant holding one of these spells a lifecycle path.
_LIFECYCLE_SPELLINGS = (*ARTIFACT_ROOTS, TOOLKIT_ROOT)
#: The bare root segments: ``audits`` and ``impl-guides``.
_BARE_SEGMENTS = frozenset(PurePosixPath(root).name for root in ARTIFACT_ROOTS)
_GIT_INIT = "init"
_MODULE_KEY = "<module>"


def _reader_stems(root: Path) -> set[str]:
    sources = [*(root / "tools").glob("*.py"), root / "references" / "finding_guard.py"]
    return {
        path.stem
        for path in sources
        if any(mark in path.read_text(encoding="utf-8") for mark in _READER_MARKS)
    }


def _test_trees(root: Path) -> dict[str, ast.Module]:
    return {
        path.stem: ast.parse(path.read_text(encoding="utf-8"))
        for path in sorted((root / "tests").glob("*.py"))
    }


def _str_constants(tree: ast.AST) -> list[str]:
    return [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    ]


def _is_git_init(node: ast.AST | None) -> bool:
    return isinstance(node, ast.Constant) and node.value == _GIT_INIT


def _builds_git_fixture(tree: ast.AST) -> bool:
    """A call carrying ``"init"`` (bare or in a list/tuple), or a tuple led by it."""

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for arg in node.args:
                if _is_git_init(arg):
                    return True
                if isinstance(arg, (ast.List, ast.Tuple)) and any(
                    _is_git_init(element) for element in arg.elts
                ):
                    return True
        if isinstance(node, ast.Tuple) and node.elts and _is_git_init(node.elts[0]):
            return True
    return False


def _imported_tests_modules(tree: ast.AST) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom):
            continue
        if (node.module or "").startswith(f"{_PACKAGE}."):
            names.add((node.module or "").split(".", 1)[1])
        elif node.module == _PACKAGE:
            names.update(alias.name for alias in node.names)
    return names


def _imports_lifecycle_reader(tree: ast.AST, readers: set[str]) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if module == "tools" and any(alias.name in readers for alias in node.names):
                return True
            if module.startswith("tools.") and module.split(".")[1] in readers:
                return True
        if isinstance(node, ast.Import) and any(
            alias.name.startswith("tools.") and alias.name.split(".")[1] in readers
            for alias in node.names
        ):
            return True
    return any(value.endswith("finding_guard.py") for value in _str_constants(tree))


def _spells_lifecycle_path(tree: ast.AST) -> bool:
    return any(
        spelling in value
        for value in _str_constants(tree)
        for spelling in _LIFECYCLE_SPELLINGS
    )


def _population(root: Path, trees: Mapping[str, ast.Module]) -> list[str]:
    readers = _reader_stems(root)
    return [
        stem
        for stem, tree in trees.items()
        if stem.startswith("test_")
        and _imports_lifecycle_reader(tree, readers)
        and _spells_lifecycle_path(tree)
        and (
            _builds_git_fixture(tree)
            or any(
                _builds_git_fixture(trees[name])
                for name in _imported_tests_modules(tree)
                if name in trees
            )
        )
    ]


def lifecycle_test_population(root: Path) -> list[str]:
    """Every lifecycle test module under ``root``, by stem (`E-03`'s rule).

    One imports a lifecycle reader directly, builds a Git fixture (an ``"init"`` call
    argument in the module or in a ``tests`` module it imports) and spells a lifecycle
    path in a string constant — the predicates of `OP-01`'s reading.
    """

    return _population(root, _test_trees(root))


def unplaced_modules(
    root: Path, not_in_lane: Mapping[str, str] | None = None
) -> list[str]:
    """Population modules in neither table (or placed with a blank reason), then stale keys."""

    table = NOT_IN_LANE if not_in_lane is None else not_in_lane
    population = lifecycle_test_population(root)
    placed = LANE | {stem for stem, reason in table.items() if reason.strip()}
    unplaced = [stem for stem in population if stem not in placed]
    return [*unplaced, *sorted(stem for stem in table if stem not in population)]


def _outermost_functions(tree: ast.AST) -> dict[int, str]:
    """Each node's outermost enclosing function name, as `OP-01`'s reading keys it."""

    functions = [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    owners: dict[int, str] = {}
    for function in reversed(functions):
        for node in ast.walk(function):
            owners[id(node)] = function.name
    return owners


def unclassified_segments(
    root: Path,
    segments: Mapping[str, str] | None = None,
    not_in_lane: Mapping[str, str] | None = None,
) -> list[str]:
    """Each lane-module bare segment no reasoned key holds, as ``path:line``, then stale keys.

    A lane module is a population module outside ``NOT_IN_LANE``; a key is stale when
    its ``path:function`` holds no bare segment.
    """

    classified = NOT_A_LIFECYCLE_SEGMENT if segments is None else segments
    outside = NOT_IN_LANE if not_in_lane is None else not_in_lane
    trees = _test_trees(root)
    unclassified: list[str] = []
    keys_holding_a_segment: set[str] = set()
    for stem in _population(root, trees):
        if stem in outside:
            continue
        path = f"tests/{stem}.py"
        owners = _outermost_functions(trees[stem])
        bare = sorted(
            (
                node
                for node in ast.walk(trees[stem])
                if isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and node.value.rstrip("/") in _BARE_SEGMENTS
            ),
            key=lambda node: node.lineno,
        )
        for node in bare:
            key = f"{path}:{owners.get(id(node), _MODULE_KEY)}"
            keys_holding_a_segment.add(key)
            if not classified.get(key, "").strip():
                unclassified.append(f"{path}:{node.lineno}")
    stale = sorted(key for key in classified if key not in keys_holding_a_segment)
    return [*unclassified, *stale]
