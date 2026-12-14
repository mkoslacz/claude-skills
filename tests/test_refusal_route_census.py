"""Census of the refusal sites of the seven lifecycle files and their `Next:` routes.

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`. A site is a
`raise` of a call whose name ends in `Error`, `Refusal` or `Blocked` in one of
`LIFECYCLE_FILES`. It is swept when its message ends with the tail
`tools/refusal_route.py` composes, or when its file's table classifies it. A
site whose message renders a BLOCKED handover (`.render()`) ends with that
handover's route, never the "none" form (pragmatic v166 CR-02):

- ``live``: it refuses state not yet committed, and its `Next:` suffices;
- ``mirrored``: it refuses committed lifecycle bytes, and the step that commits
  those bytes runs the same predicate first;
- ``correctable``: it refuses committed lifecycle bytes, and its `Next:` names a
  successor artifact, `correct-head`, `correct-observation`, `correct-source`, or
  a decision row with its authority;
- ``unreachable``: no chain step reaches it, for the reason it carries.

A committed-bytes refusal that is neither mirrored nor correctable is a card of
the sweep, never an exemption. Each file's table is the module
`tests/refusal_routes_<stem>.py`, keyed by function or by (function, message
prefix), never by line; an absent module is an empty table, and `COMPLETE = True`
declares its file swept. The model is `tests.test_admission_parity_census`.
"""

from __future__ import annotations

import ast
import importlib
import re
import tempfile
import unittest
from collections.abc import Iterator, Mapping
from pathlib import Path
from types import ModuleType
from typing import NamedTuple
from unittest import mock

from tests.artifact_layout import identity
from tests.test_consumer_chain_e2e import CHAIN_STEPS
from tools import refusal_route

ROOT = Path(__file__).resolve().parents[1]

LIFECYCLE_FILES = (
    "tools/round_close.py",
    "tools/round_evidence.py",
    "tools/wave_driver.py",
    "tools/inner_redispatch.py",
    "tools/report_kit.py",
    "tools/report_preflight.py",
    "references/review-cycle-phase-contract.py",
)
REFUSAL_SUFFIXES = ("Error", "Refusal", "Blocked")
ROUTE_CLASSES = frozenset({"live", "mirrored", "correctable", "unreachable"})
MODULE_SCOPE = "<module>"
TAIL_CALL = refusal_route.next_step.__name__
TAIL_CALLS = frozenset({TAIL_CALL, refusal_route.handover_step.__name__})
#: A message rendering a BLOCKED handover, which names its own route.
HANDOVER_RENDER = ".render()"
#: How the census reads a `next_step` call that names no command.
NONE_RENDERING = f"none at {{version}} — report it ({refusal_route.REPAIR_SKILL})"
NONE_ROUTE = re.compile(
    rf"none at \S+ — report it \({re.escape(refusal_route.REPAIR_SKILL)}\)"
)
# The last `Next: ` not inside a word, running to the end of the message.
TAIL = re.compile(r"(?<!\w)Next: (?P<route>[^\n]+)\Z")
TARGET_RELATIVE_RECIPE = re.compile(r"python3 tools/[A-Za-z0-9_.-]+\.py\b")
TARGET_RELATIVE_RECIPE_EXCEPTIONS = {
    "final-close quality gate": (
        "tools/wave_driver.py",
        "python3 tools/skill_payload_budget.py",
        "the final close runs this inside its toolkit clone",
    ),
    "codex_thread launch-inventory identity": (
        "tools/wave_driver.py",
        "python3 tools/codex_thread.py --task-class verification",
        "the launch inventory stores this identity and does not print it as a route",
    ),
}

RouteKey = str | tuple[str, str]
RouteTable = Mapping[RouteKey, tuple[str, str]]


class RaiseSite(NamedTuple):
    path: str
    line: int
    function: str
    message: str
    tailed: bool


class ConsumerHit(NamedTuple):
    function: str
    message: str
    report: str


def table_module_name(path: str) -> str:
    return "tests.refusal_routes_" + Path(path).stem.replace("-", "_")


def target_relative_recipe_census(root: Path = ROOT) -> list[str]:
    sites: list[str] = []
    constants_by_path: dict[str, set[str]] = {}
    exceptions = {
        (path, literal)
        for path, literal, _reason in TARGET_RELATIVE_RECIPE_EXCEPTIONS.values()
    }
    for folder in ("tools", "references"):
        for path in sorted((root / folder).glob("*.py")):
            relative = path.relative_to(root).as_posix()
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=relative)
            docstrings = {
                id(node.body[0].value)
                for node in ast.walk(tree)
                if isinstance(
                    node,
                    (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef),
                )
                and node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            }
            constants = {
                node.value
                for node in ast.walk(tree)
                if isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and id(node) not in docstrings
            }
            constants_by_path[relative] = constants
            sites.extend(
                f"{relative}:{node.lineno}"
                for node in ast.walk(tree)
                if isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and id(node) not in docstrings
                and TARGET_RELATIVE_RECIPE.search(node.value)
                and (relative, node.value) not in exceptions
            )

    missing_exceptions = [
        f"{path}: missing exception {name!r} ({reason}): {literal!r}"
        for name, (path, literal, reason) in TARGET_RELATIVE_RECIPE_EXCEPTIONS.items()
        if path in constants_by_path and literal not in constants_by_path[path]
    ]
    return sorted([*sites, *missing_exceptions])


def load_route_tables() -> dict[str, tuple[RouteTable, bool]]:
    """Each lifecycle file's (routes, complete), read by module name."""

    tables: dict[str, tuple[RouteTable, bool]] = {}
    for path in LIFECYCLE_FILES:
        name = table_module_name(path)
        try:
            module: ModuleType = importlib.import_module(name)
        except ModuleNotFoundError as error:
            if error.name != name:
                raise
            tables[path] = ({}, False)
            continue
        tables[path] = (module.ROUTES, getattr(module, "COMPLETE", False) is True)
    return tables


def message_text(node: ast.expr | None) -> str:
    """A message as its source spells it, each computed part as `{expression}`."""

    if node is None:
        return ""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(message_text(part) for part in node.values)
    if isinstance(node, ast.FormattedValue):
        return "{" + ast.unparse(node.value) + "}"
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return message_text(node.left) + message_text(node.right)
    return "{" + ast.unparse(node) + "}"


def ends_with_tail(text: str) -> bool:
    """A command tail cannot continue with a sentence or semicolon clause;
    "none" must be exact."""

    match = TAIL.search(text.rstrip())
    if match is None:
        return False
    route = match["route"]
    if route.startswith("none"):
        return NONE_ROUTE.fullmatch(route) is not None
    return ". " not in route and "; " not in route


def names_no_route(text: str) -> bool:
    """A tail whose route is the "none" form."""

    match = TAIL.search(text.rstrip())
    return match is not None and match["route"].startswith("none")


def _call_name(node: ast.Call) -> str:
    function = node.func
    if isinstance(function, ast.Name):
        return function.id
    return function.attr if isinstance(function, ast.Attribute) else ""


def _is_tail_call(node: ast.AST) -> bool:
    return isinstance(node, ast.Call) and _call_name(node) in TAIL_CALLS


def _names_no_command(node: ast.Call) -> bool:
    return (
        _call_name(node) == TAIL_CALL
        and not node.args
        and all(keyword.arg != "command" for keyword in node.keywords)
    )


class _Binding(NamedTuple):
    line: int
    statement: ast.Assign | ast.AnnAssign | ast.AugAssign
    block: tuple[int, int]


class _Scope:
    """The bindings of one function body, to read a message variable through.

    A binding whose block does not hold the use may not run before it, so the
    reading keeps the earlier binding beside it; the message is tailed only when
    every reading is.
    """

    def __init__(self, body: ast.AST) -> None:
        self.bindings: dict[str, list[_Binding]] = {}
        for statement, block in _statements(body):
            if isinstance(statement, ast.Assign) and len(statement.targets) == 1:
                target: ast.expr = statement.targets[0]
            elif isinstance(statement, (ast.AnnAssign, ast.AugAssign)):
                target = statement.target
            else:
                continue
            if isinstance(target, ast.Name):
                self.bindings.setdefault(target.id, []).append(
                    _Binding(statement.lineno, statement, block)
                )
        for entries in self.bindings.values():
            entries.sort(key=lambda entry: entry.line)

    def renderings(self, node: ast.expr, at: int) -> list[str]:
        """Every text ``node`` can carry at line ``at``; a tail call renders as a route."""

        if _is_tail_call(node):
            assert isinstance(node, ast.Call)
            if _names_no_command(node):
                return ["Next: " + NONE_RENDERING]
            return ["Next: {" + ast.unparse(node) + "}"]
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return [node.value]
        if isinstance(node, ast.JoinedStr):
            texts = [""]
            for part in node.values:
                pieces = [message_text(part)]
                if isinstance(part, ast.FormattedValue) and _is_tail_call(part.value):
                    pieces = self.renderings(part.value, at)
                texts = [text + piece for text in texts for piece in pieces]
            return texts
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return [
                left + right
                for left in self.renderings(node.left, at)
                for right in self.renderings(node.right, at)
            ]
        if isinstance(node, ast.IfExp):
            return self.renderings(node.body, at) + self.renderings(node.orelse, at)
        if isinstance(node, ast.Name):
            return self._name_renderings(node.id, at, at)
        return [message_text(node)]

    def _name_renderings(self, name: str, before: int, at: int) -> list[str]:
        earlier = [
            entry for entry in self.bindings.get(name, []) if entry.line < before
        ]
        if not earlier:
            return ["{" + name + "}"]
        line, statement, (first, last) = earlier[-1]
        if isinstance(statement, ast.AugAssign) and not isinstance(
            statement.op, ast.Add
        ):
            return ["{" + name + "}"]
        if statement.value is None:
            own = ["{" + name + "}"]
        elif isinstance(statement, ast.AugAssign):
            own = [
                head + tail
                for head in self._name_renderings(name, line, line)
                for tail in self.renderings(statement.value, line)
            ]
        else:
            own = self.renderings(statement.value, line)
        if first <= at <= last:
            return own
        return own + self._name_renderings(name, line, at)


def _statements(body: ast.AST) -> Iterator[tuple[ast.stmt, tuple[int, int]]]:
    """Each statement of ``body`` with its block's line span, outside nested scopes."""

    for node in (body, *_own_nodes(body)):
        for field in ("body", "orelse", "finalbody"):
            block = getattr(node, field, None)
            if isinstance(block, list) and block and isinstance(block[0], ast.stmt):
                span = (block[0].lineno, block[-1].end_lineno or block[-1].lineno)
                for statement in block:
                    yield statement, span


def _own_nodes(body: ast.AST) -> Iterator[ast.AST]:
    """``body``'s nodes, not descending into a nested function or class."""

    for child in ast.iter_child_nodes(body):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        yield child
        yield from _own_nodes(child)


def _raise_sites(path: str, tree: ast.Module) -> list[RaiseSite]:
    sites: list[RaiseSite] = []

    def visit(node: ast.AST, names: list[str], scope: _Scope) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                visit(child, [*names, child.name], _Scope(child))
                continue
            if isinstance(child, ast.ClassDef):
                visit(child, [*names, child.name], scope)
                continue
            if _is_refusal(child):
                assert isinstance(child, ast.Raise) and isinstance(child.exc, ast.Call)
                first = child.exc.args[0] if child.exc.args else None
                texts = [] if first is None else scope.renderings(first, child.lineno)
                message = message_text(first)
                handover = HANDOVER_RENDER in message
                sites.append(
                    RaiseSite(
                        path,
                        child.lineno,
                        ".".join(names) or MODULE_SCOPE,
                        message,
                        bool(texts)
                        and all(
                            ends_with_tail(text)
                            and not (handover and names_no_route(text))
                            for text in texts
                        ),
                    )
                )
            visit(child, names, scope)

    visit(tree, [], _Scope(tree))
    return sorted(sites, key=lambda site: site.line)


def _is_refusal(node: ast.AST) -> bool:
    if not isinstance(node, ast.Raise) or not isinstance(node.exc, ast.Call):
        return False
    function = node.exc.func
    name = function.attr if isinstance(function, ast.Attribute) else ""
    if isinstance(function, ast.Name):
        name = function.id
    return name.endswith(REFUSAL_SUFFIXES)


def raise_sites(root: Path) -> dict[str, list[RaiseSite]]:
    """Every census site of each lifecycle file present under ``root``."""

    sites: dict[str, list[RaiseSite]] = {}
    for path in LIFECYCLE_FILES:
        source = root / path
        if source.is_file():
            tree = ast.parse(source.read_text(encoding="utf-8"))
            sites[path] = _raise_sites(path, tree)
    return sites


def _route(site: RaiseSite, routes: RouteTable) -> tuple[str, str] | None:
    prefixed = [
        key
        for key in routes
        if isinstance(key, tuple)
        and key[0] == site.function
        and site.message.startswith(key[1])
    ]
    if prefixed:
        return routes[max(prefixed, key=lambda key: len(key[1]))]
    return routes.get(site.function)


def _classified(site: RaiseSite, routes: RouteTable) -> bool:
    route = _route(site, routes)
    return route is not None and route[0] in ROUTE_CLASSES and bool(route[1].strip())


def stale_keys(
    sites: Mapping[str, list[RaiseSite]],
    tables: Mapping[str, tuple[RouteTable, bool]],
) -> list[str]:
    """`path: key` for each table key that names no raise site of its file."""

    stale: list[str] = []
    for path, (routes, _complete) in tables.items():
        for key in routes:
            function, prefix = key if isinstance(key, tuple) else (key, "")
            if not any(
                site.function == function and site.message.startswith(prefix)
                for site in sites.get(path, [])
            ):
                stale.append(f"{path}: stale refusal-route key {key!r}")
    return stale


def _unswept(
    sites: Mapping[str, list[RaiseSite]],
    tables: Mapping[str, tuple[RouteTable, bool]],
) -> dict[str, list[RaiseSite]]:
    return {
        path: [
            site
            for site in path_sites
            if not site.tailed
            and not _classified(site, tables.get(path, ({}, False))[0])
        ]
        for path, path_sites in sites.items()
    }


def refusal_route_census(
    root: Path, tables: Mapping[str, tuple[RouteTable, bool]] | None = None
) -> list[str]:
    """Every site, as `path:line`, that neither ends with the tail nor carries a class.

    A table key naming no site raises, naming that key.
    """

    tables = load_route_tables() if tables is None else tables
    sites = raise_sites(root)
    stale = stale_keys(sites, tables)
    if stale:
        raise ValueError("; ".join(stale))
    return [
        f"{site.path}:{site.line}"
        for path_sites in _unswept(sites, tables).values()
        for site in path_sites
    ]


def class_history_sites(root: Path) -> list[str]:
    """The census's own site lines for a tree ``root`` (`tests/class_history.py`)."""

    return refusal_route_census(root)


#: Each seed's bytes carry a handover-rendering raise that ends `Next: none`.
CLASS_HISTORY_SEEDS = (
    {
        "commit": "b84353b510c14b5a6bc69a7ef6fa18a6e2f2a265",
        "paths": (
            "tools/round_close.py",
            "tools/observation_correction.py",
            "tests/refusal_routes_round_close.py",
        ),
        "sites": (
            "tools/round_close.py:2877",
            "tools/round_close.py:8299",
            "tools/round_close.py:8372",
        ),
    },
    {
        "commit": "9c90028983151bfe82bc9425d0b3796473add058",
        "paths": ("tools/round_close.py", "tests/refusal_routes_round_close.py"),
        "sites": (
            "tools/round_close.py:2958",
            "tools/round_close.py:8567",
            "tools/round_close.py:8640",
        ),
    },
)


def prospective_rule_defects(
    root: Path,
    tables: Mapping[str, tuple[RouteTable, bool]] | None = None,
    base: Mapping[str, Mapping[str, int]] | None = None,
) -> list[str]:
    """A stale key, an unswept site of a `COMPLETE` file, or a raise new since the base.

    The base counts each function's unswept sites at this census's base commit, so
    an unrelated line move changes no key; a function holding more unswept sites
    than its base count names every one of them.
    """

    tables = load_route_tables() if tables is None else tables
    base = BASE_UNSWEPT if base is None else base
    sites = raise_sites(root)
    defects = stale_keys(sites, tables)
    for path, unswept in _unswept(sites, tables).items():
        if tables.get(path, ({}, False))[1]:
            defects.extend(
                f"{site.path}:{site.line}: unswept in a COMPLETE file"
                for site in unswept
            )
            continue
        by_function: dict[str, list[RaiseSite]] = {}
        for site in unswept:
            by_function.setdefault(site.function, []).append(site)
        for function, function_sites in by_function.items():
            allowed = base.get(path, {}).get(function, 0)
            if len(function_sites) > allowed:
                defects.extend(
                    f"{site.path}:{site.line}: new unswept raise in {function} "
                    f"(base holds {allowed})"
                    for site in function_sites
                )
    return defects


#: Unswept sites per function at this census's base, `53ea87db`.
BASE_UNSWEPT: dict[str, dict[str, int]] = {
    "tools/round_close.py": {
        "_ClosingOutcomeReplay.__init__": 1,
        "_ClosingOutcomeReplay.replay": 2,
        "_ClosingOutcomeReplay.summary": 2,
        "_attempt_report": 4,
        "_attempt_successors": 2,
        "_card_closures": 1,
        "_closed_after_stop": 1,
        "_committed_blob": 1,
        "_committed_blob.read": 1,
        "_committed_supersession": 2,
        "_committed_text": 1,
        "_continued_initial_attempt": 22,
        "_decision_closures": 2,
        "_entering_accounting": 4,
        "_first_write": 3,
        "_guide_links": 9,
        "_guide_segments": 4,
        "_head_texts": 3,
        "_historical_outcome_snapshots": 2,
        "_historical_target_iv": 2,
        "_history": 1,
        "_is_ancestor": 1,
        "_last_row": 2,
        "_ledger_spent_rounds": 2,
        "_measurement_corrections_checked": 3,
        "_metadata_field": 1,
        "_metadata_region": 1,
        "_observation_verification_head": 1,
        "_outcome_accounting": 6,
        "_package_field": 1,
        "_package_text": 1,
        "_package_tuple": 2,
        "_phase_contract": 1,
        "_prospective_ledger_text": 1,
        "_read_step": 1,
        "_recorded_observation": 2,
        "_refuse_effect_report_forks": 3,
        "_refuse_replan_forks": 2,
        "_refuse_successor_guide": 1,
        "_refuse_verification_successor": 1,
        "_register_rows": 2,
        "_replan_predecessor": 6,
        "_replay_outcome_group": 20,
        "_require_capture_owner": 2,
        "_require_committed_lifecycle_corpus": 1,
        "_require_history_order": 2,
        "_require_sha": 1,
        "_require_stage_status": 1,
        "_resume_observations": 5,
        "_resume_package_tuple": 2,
        "_row": 1,
        "_row_commit": 1,
        "_same_attempt": 3,
        "_source_correction": 1,
        "_suspended": 2,
        "_target_iv_replan": 2,
        "_validate_observation_targets": 3,
        "_verification_global_checks": 1,
        "_verification_iv_severities": 1,
        "_verification_ivs": 2,
        "_write_exclusive": 1,
        "append_row": 1,
        "artifact_file": 2,
        "attempt_lineage": 3,
        "attempt_measurement_corrections": 2,
        "closing_outcome_owner_errors": 1,
        "committed_ledger_cost": 5,
        "correct_head": 6,
        "correct_source": 5,
        "correct_supplement": 9,
        "correction_predecessor": 9,
        "cost_predecessor": 3,
        "expected_previous_head": 3,
        "integrate": 4,
        "ledger_init": 8,
        "main": 3,
        "observe": 5,
        "open_refs": 5,
        "package_surfaces": 13,
        "read_progress_cell": 2,
        "render_progress": 1,
        "render_report": 13,
        "replay": 3,
        "report": 5,
        "report_author": 9,
        "report_template": 2,
        "resume_machine": 33,
        "resume_machine.refuse_after_stop": 1,
        "resume_machine.replay_observations": 2,
        "retain": 2,
        "run_step": 1,
        "stage_row": 3,
        "superseded_report": 1,
        "validate_facts_shapes": 2,
    },
    "tools/round_evidence.py": {
        "_capture_unadmitted": 30,
        "_clean_head": 1,
        "_commit_delta": 1,
        "_committed_guide": 1,
        "_executable_identity": 1,
        "_full_gate_record": 22,
        "_host_gate": 3,
        "_oracle_dispatch_reading": 1,
        "_python_identity": 4,
        "_refuse_constant": 1,
        "_resolve_gate_name": 5,
        "_swarm_writer_routing": 5,
        "_unadmitted_register_blob": 2,
        "_unadmitted_writer_act": 13,
        "_unique_json_object": 1,
        "_writer_precedes.ancestor": 1,
        "admission_cards": 1,
        "admit_capability": 3,
        "admitted_probe": 1,
        "append_failure_row": 3,
        "capture": 11,
        "collection_card_coverage": 8,
        "collection_reaches": 1,
        "committed_parked_cards": 1,
        "declare": 30,
        "effect_first_pass_admission": 4,
        "effective_repair_guide": 3,
        "full_gate_boundary": 12,
        "full_gate_identity": 1,
        "full_gate_reuse": 3,
        "full_gate_run": 12,
        "gap_collection": 6,
        "generate_round": 14,
        "git": 1,
        "launch_degradation_reason": 4,
        "launch_pair": 1,
        "main": 3,
        "measurement_correction_errors": 12,
        "measurement_correction_errors.artifact": 3,
        "measurement_correction_errors.card": 2,
        "merge_collections": 2,
        "native_producing_interval": 3,
        "parse_closed_by": 3,
        "parse_integration_repairs": 6,
        "plan_admission": 1,
        "plan_ownership": 5,
        "read_calls": 8,
        "reader_file": 2,
        "registered_runtime": 2,
        "repair_dispatch_context": 10,
        "repair_feasibility": 3,
        "repair_feasibility.exact_selection": 3,
        "repair_guide_text": 1,
        "repair_measurement_corrections": 17,
        "repair_measurement_corrections.artifact": 5,
        "repair_measurement_corrections.independent": 2,
        "repair_preflight": 1,
        "required_card_ids": 3,
        "resolve_delegated_pair": 1,
        "resolve_produced_commit": 1,
        "start_native": 8,
        "tree": 1,
        "wave_card_subset": 5,
        "writer_budget_scope": 2,
        "writer_launch_pair": 7,
    },
    "tools/wave_driver.py": {
        "StepLog.command": 1,
        "_admit_session_effort": 2,
        "_agy_judgment_route": 2,
        "_agy_writer_listing": 4,
        "_agy_writer_model": 1,
        "_agy_writer_plan": 1,
        "_alternatives": 3,
        "_card_key": 1,
        "_collect_between_collections": 3,
        "_collection_reached_head": 5,
        "_committed_artifact_text": 1,
        "_delegated_worktree": 2,
        "_ensure_verify_target": 6,
        "_gap_commits_admitted": 2,
        "_git": 1,
        "_ignored_bytes": 2,
        "_is_ancestor": 1,
        "_jsonl_rows": 1,
        "_launch_declaration": 2,
        "_oldest_and_newest_bases": 1,
        "_operator_pair": 3,
        "_outcome_collections_with_gaps": 5,
        "_outcome_collections_with_gaps.append_gap": 2,
        "_outcome_wave_captures": 8,
        "_pair_rungs": 1,
        "_provision_worktree": 3,
        "_records_root": 1,
        "_require_later_observation": 3,
        "_tree_bytes": 1,
        "_unspent_reservation": 1,
        "_validate_outcome_observation": 10,
        "_validate_sibling_runs": 3,
        "_workflow_final_text": 1,
        "advisory_claude_routes": 1,
        "agy_writer_records": 6,
        "apply_gate_overlays": 1,
        "bind_agy_admission": 2,
        "build_protected_launch_bundle": 1,
        "close": 2,
        "close.collect_and_write": 2,
        "close_round": 3,
        "close_round.perform": 3,
        "collect_judgment": 1,
        "collect_operator_acts": 3,
        "final_readings": 2,
        "integration_final_owner_for_commit": 1,
        "judgment_tier_fields": 3,
        "launch_outcome": 3,
        "launch_verify": 19,
        "launch_verify.perform": 1,
        "operator_act_commits": 3,
        "plan_section": 1,
        "prepare": 30,
        "publish_agy_dispatch": 1,
        "read_wave_agents": 4,
        "render_brief": 2,
        "render_launch_script": 1,
        "resolve_launch_pair": 4,
        "retain_workflow_records": 17,
        "retain_workflow_records.add_selected": 1,
        "retain_workflow_records.claim_digest": 2,
        "retain_workflow_records.existing_record": 1,
        "retain_workflow_records.retain_match": 2,
        "retain_workflow_records.unique_attempts": 1,
        "validate_gate_overlays": 3,
        "validate_verify_call": 10,
        "validate_writer_call": 13,
    },
    "tools/inner_redispatch.py": {
        "_abandonments": 4,
        "_amendments": 4,
        "_append_abandonment": 1,
        "_attempt_feedback": 4,
        "_commit_reservation": 2,
        "_committed_lifecycle_text": 1,
        "_cost_tail": 1,
        "_effective_limit_as_of": 1,
        "_field": 1,
        "_git": 1,
        "_relative": 3,
        "_rows": 6,
        "_validate_abandonments": 2,
        "admit": 37,
        "amend": 24,
        "calls_budget": 1,
        "cycle_ledgers": 2,
        "limit_from_plan": 1,
        "main": 2,
        "protected_hunt": 4,
        "read_guide_identity": 1,
        "reserved_at": 5,
    },
    "tools/report_kit.py": {
        "_agy_plan": 2,
        "_input_path": 2,
        "_route": 2,
        "generate": 17,
    },
    "tools/report_preflight.py": {
        "_body": 3,
        "_body.row": 2,
        "_line": 1,
        "_tuple": 1,
        "attempt_base_commit": 2,
        "bind_admission_envelope": 6,
        "bind_cost_receipt": 5,
        "decode_probe_payload": 13,
        "decode_probe_payload.unique_object": 1,
        "protected_envelope_value": 2,
        "published_wave_gate_field": 1,
        "receiptless_cards": 1,
        "render_draft": 16,
        "verification_global_checks.refuse": 1,
        "verifier_readiness_errors": 5,
    },
    "references/review-cycle-phase-contract.py": {
        "dry_run_planned_sequence": 3,
    },
}

_SOURCE = "docs/audits/operator-findings-20261203-1439-toolkit-repair.md"


def _review(version: int, finding: str = "CR-01") -> str:
    return identity(f"docs/audits/pragmatic-review-report-v{version}.md#{finding}")


#: The refusal sites consumers hit, per file, each with the report that hit it. The
#: sweep cards take these first.
CONSUMER_HITS: dict[str, tuple[ConsumerHit, ...]] = {
    "tools/round_close.py": (
        ConsumerHit("integrate", "integrate/dirty:", identity(f"{_SOURCE}#OP-07")),
        ConsumerHit(
            "_measurement_corrections_checked",
            "resume: Repair measurement verification needs",
            _review(75),
        ),
        ConsumerHit(
            "resume_machine",
            "resume: target-IV replan {segment.physical}",
            _review(102),
        ),
        ConsumerHit("_resume_observations", "{refusal}", _review(123)),
        ConsumerHit(
            "resume_machine.refuse_after_stop",
            "resume: {what} follows the terminal",
            _review(123),
        ),
        ConsumerHit(
            "package_surfaces",
            "package: open target subset contains unplanned findings",
            _review(142),
        ),
        ConsumerHit(
            "_guide_links",
            "resume: verification must name the exact current guide",
            _review(144),
        ),
        ConsumerHit(
            "resume_machine",
            "resume: target-IV replan {segment.physical}",
            _review(153),
        ),
        ConsumerHit("_guide_links", "{refusal}", _review(159)),
        ConsumerHit(
            "correct_head",
            "correct-head: needs one implementation report that supersedes none",
            _review(159, "CR-02"),
        ),
        ConsumerHit(
            "package_surfaces",
            "package: ordered source roots differ from Goal",
            _review(162),
        ),
    ),
    "tools/round_evidence.py": (
        ConsumerHit("generate_round", "ownership overlap:", _review(61)),
        ConsumerHit(
            "declare", "agent has no single assigned tier or cards", _review(81)
        ),
        ConsumerHit(
            "repair_feasibility.exact_selection",
            "repair dispatch requires explicit nonempty --cards",
            _review(144),
        ),
        # v166 IMPL-13 moved both gap refusals into the one gap deriver.
        ConsumerHit(
            "round_gaps",
            "{error_prefix}: collections have no sequential base",
            _review(138),
        ),
        ConsumerHit(
            "round_gaps",
            "{error_prefix}: collection {current[1]} starts before",
            _review(138),
        ),
    ),
    "tools/wave_driver.py": (
        ConsumerHit(
            "read_wave_agents",
            "WAVE_DRIVER_AGENT: {normalized} has no tier or cards",
            _review(81),
        ),
    ),
    "tools/inner_redispatch.py": (
        ConsumerHit("admit", "{identity_error}", identity(f"{_SOURCE}#OP-07")),
        ConsumerHit("admit", "{identity_error}", identity(f"{_SOURCE}#OP-03")),
        ConsumerHit(
            "_attempt_feedback",
            "INNER_REDISPATCH: feedback is not this guide's exact verification head",
            _review(144),
        ),
        ConsumerHit(
            "admit",
            "INNER_REDISPATCH: another guide cannot restart this cycle",
            _review(153),
        ),
        ConsumerHit(
            "amend",
            "INNER_REDISPATCH: operator recovery requires the recorded cap to be spent",
            _review(162),
        ),
    ),
}

#: The reports `IMPL-11` lists: `OP-07`'s refusals, eleven consumer reviews, and
#: abdiag's cycle numbering, which `OP-03` records.
LISTED_REPORTS = frozenset(
    {
        identity(f"{_SOURCE}#OP-07"),
        identity(f"{_SOURCE}#OP-03"),
        *(_review(version) for version in (61, 75, 81, 102, 123, 138, 142, 144, 153)),
        *(_review(version) for version in (159, 162)),
        _review(159, "CR-02"),
    }
)

PHASE_CONTRACT = "references/review-cycle-phase-contract.py"
ROUND_CLOSE = "tools/round_close.py"
PLANTED_ERROR = "class RoundCloseError(Exception):\n    pass\n\n\n"
NONE_TAIL = "Next: none at 16.12.67 — report it (toolkit-repair)"


def _plant(root: Path, functions: str) -> None:
    path = root / ROUND_CLOSE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PLANTED_ERROR + functions, encoding="utf-8")


def _bare_tables(**routes: RouteTable) -> dict[str, tuple[RouteTable, bool]]:
    return {ROUND_CLOSE: (routes.get("round_close", {}), False)}


class RefusalRouteTailTests(unittest.TestCase):
    def test_no_command_names_the_version_and_the_repair_skill(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "version.txt").write_text("16.12.67\n", encoding="utf-8")
            self.assertEqual(refusal_route.next_step(root=root), NONE_TAIL)

    def test_a_command_is_the_route_and_never_names_the_repair_skill(self) -> None:
        self.assertEqual(
            refusal_route.next_step("python3 tools/round_close.py resume"),
            "Next: python3 tools/round_close.py resume",
        )

    def test_a_handover_tail_is_the_route_the_handover_names(self) -> None:
        routed, plain = mock.Mock(route="budget amendment"), mock.Mock(route=None)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "version.txt").write_text("16.12.67\n", encoding="utf-8")
            tails = [
                refusal_route.handover_step(routed, "resume", root=root),
                refusal_route.handover_step(plain, None, root=root),
            ]
        self.assertEqual(["Next: resume", NONE_TAIL], tails)
        with self.assertRaisesRegex(ValueError, "budget amendment route"):
            refusal_route.handover_step(routed, None)

    def test_the_composed_tails_are_tails_and_a_mid_message_next_is_not(self) -> None:
        self.assertEqual(
            [
                ends_with_tail(f"refused; {refusal_route.next_step()}"),
                ends_with_tail("refused. Next: python3 tools/round_close.py observe"),
                ends_with_tail(f"refused: {NONE_TAIL}; the head moved"),
                ends_with_tail("refused. Next: run observe. Then resume again"),
                ends_with_tail("refused. Next:"),
                ends_with_tail("refused. Next: none at 16.12.67"),
            ],
            [True, True, False, False, False, False],
        )


class RefusalRouteCensusUnitTests(unittest.TestCase):
    def census(self, functions: str, **routes: RouteTable) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _plant(root, functions)
            return refusal_route_census(root, _bare_tables(**routes))

    def test_of_three_planted_raises_only_the_bare_one_is_returned(self) -> None:
        found = self.census(
            "def tailed():\n"
            f'    raise RoundCloseError("x; {NONE_TAIL}")\n\n\n'
            "def classified():\n"
            '    raise RoundCloseError("y")\n\n\n'
            "def bare():\n"
            '    raise RoundCloseError("z")\n',
            round_close={"classified": ("live", "refuses an uncommitted draft")},
        )
        self.assertEqual(found, [f"{ROUND_CLOSE}:14"])

    def test_a_planted_bare_raise_is_returned_and_its_tailed_twin_is_not(self) -> None:
        bare = self.census('def integrate():\n    raise RoundCloseError("x")\n')
        tailed = self.census(
            "from tools.refusal_route import next_step\n\n\n"
            "def integrate():\n"
            '    raise RoundCloseError(f"x; {next_step()}")\n'
        )
        self.assertEqual((bare, tailed), ([f"{ROUND_CLOSE}:6"], []))

    def test_a_mid_message_next_is_no_tail(self) -> None:
        found = self.census(
            "def integrate():\n"
            f'    raise RoundCloseError("x; {NONE_TAIL}; then the reason")\n\n'
            "def same_line_command():\n"
            '    raise RoundCloseError("x; Next: python3 tools/round_close.py '
            'observe; then the reason")\n\n'
            "def next_line_command():\n"
            '    raise RoundCloseError("x; Next: python3 tools/round_close.py '
            'observe\\nthen the reason")\n'
        )
        self.assertEqual(
            [f"{ROUND_CLOSE}:6", f"{ROUND_CLOSE}:9", f"{ROUND_CLOSE}:12"],
            found,
        )

    def test_an_unreachable_site_needs_its_reason(self) -> None:
        planted = 'def integrate():\n    raise RoundCloseError("x")\n'
        reasoned = self.census(
            planted, round_close={"integrate": ("unreachable", "no step calls it")}
        )
        blank = self.census(planted, round_close={"integrate": ("unreachable", " ")})
        self.assertEqual((reasoned, blank), ([], [f"{ROUND_CLOSE}:6"]))

    def test_a_key_naming_a_deleted_function_raises_naming_that_key(self) -> None:
        for kind in ("mirrored", "correctable"):
            with self.subTest(kind=kind), self.assertRaises(ValueError) as caught:
                self.census(
                    'def integrate():\n    raise RoundCloseError("x")\n',
                    round_close={"deleted": (kind, "the commit step runs it first")},
                )
            self.assertEqual(
                str(caught.exception),
                f"{ROUND_CLOSE}: stale refusal-route key 'deleted'",
            )

    def test_a_message_key_classifies_only_its_own_raise(self) -> None:
        found = self.census(
            "def integrate(dirty):\n"
            "    if dirty:\n"
            '        raise RoundCloseError(f"integrate/dirty: {dirty}")\n'
            '    raise RoundCloseError("integrate/clean")\n',
            round_close={
                ("integrate", "integrate/dirty:"): ("live", "a pending index")
            },
        )
        self.assertEqual(found, [f"{ROUND_CLOSE}:8"])

    def test_a_message_variable_is_read_through_its_assignment(self) -> None:
        found = self.census(
            "from tools.refusal_route import next_step\n\n\n"
            "def assigned():\n"
            '    message = "x; " + next_step()\n'
            "    raise RoundCloseError(message)\n\n\n"
            "def appended(head):\n"
            '    message = f"y at {head}"\n'
            '    message += "; " + next_step("python3 tools/round_close.py observe")\n'
            "    raise RoundCloseError(message)\n\n\n"
            "def appended_on_one_branch(head):\n"
            '    message = f"y at {head}"\n'
            "    if head:\n"
            '        message += "; " + next_step()\n'
            "    raise RoundCloseError(message)\n\n\n"
            "def untailed():\n"
            '    message = "z"\n'
            "    raise RoundCloseError(message)\n\n\n"
            "def either(head):\n"
            f'    raise RoundCloseError("a; {NONE_TAIL}" if head else "b")\n'
        )
        self.assertEqual(
            found, [f"{ROUND_CLOSE}:23", f"{ROUND_CLOSE}:28", f"{ROUND_CLOSE}:32"]
        )

    def test_a_handover_rendering_raise_ends_with_its_route(self) -> None:
        def planted(tail: str) -> str:
            return (
                "from tools.refusal_route import handover_step, next_step\n\n\n"
                "def resume(blocked, route):\n"
                f'    raise RoundCloseError("resume: " + blocked.render() + {tail})\n'
            )

        found = [
            self.census(planted(tail))
            for tail in (
                'f"; {next_step()}"',
                f'"; {NONE_TAIL}"',
                '"\\n" + handover_step(blocked, route)',
                'f"; {next_step(route)}"',
            )
        ]
        self.assertEqual(
            [[f"{ROUND_CLOSE}:9"], [f"{ROUND_CLOSE}:9"], [], []],
            found,
        )
        # A none tail on a message rendering no handover stays swept.
        self.assertEqual(
            [],
            self.census(
                "from tools.refusal_route import next_step\n\n\n"
                "def resume(blocked):\n"
                '    raise RoundCloseError(f"resume: {blocked}; {next_step()}")\n'
            ),
        )


class ProspectiveRuleTests(unittest.TestCase):
    def defects(
        self, functions: str, base: Mapping[str, Mapping[str, int]], complete: bool
    ) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _plant(root, functions)
            return prospective_rule_defects(root, {ROUND_CLOSE: ({}, complete)}, base)

    def test_a_new_unswept_raise_in_a_file_at_its_base_count_is_named(self) -> None:
        planted = 'def integrate():\n    raise RoundCloseError("x")\n'
        base = {ROUND_CLOSE: {"integrate": 1}}
        at_base = self.defects(planted, base, complete=False)
        grown = self.defects(
            planted + '\n\ndef planted():\n    raise RoundCloseError("y")\n',
            base,
            complete=False,
        )
        self.assertEqual(
            (at_base, grown),
            ([], [f"{ROUND_CLOSE}:10: new unswept raise in planted (base holds 0)"]),
        )

    def test_a_complete_file_holds_no_unswept_site(self) -> None:
        found = self.defects(
            'def integrate():\n    raise RoundCloseError("x")\n',
            {ROUND_CLOSE: {"integrate": 1}},
            complete=True,
        )
        self.assertEqual(found, [f"{ROUND_CLOSE}:6: unswept in a COMPLETE file"])


class RefusalRouteCensusTests(unittest.TestCase):
    """The whole tree, its tables and its consumer-hit set."""

    def test_no_target_relative_toolkit_recipe(self) -> None:
        self.assertEqual([], target_relative_recipe_census(ROOT))

    def test_target_relative_recipe_census_ignores_resolved_docstring_and_comment(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = root / "tools"
            tools.mkdir()
            (tools / "routes.py").write_text(
                'ROUTE = "python3 tools/x.py run"\n'
                'RESOLVED = f"python3 {ROOT}/tools/x.py run"\n'
                "def usage():\n"
                '    """python3 tools/y.py run"""\n'
                "    return None\n"
                "# python3 tools/z.py run\n",
                encoding="utf-8",
            )
            self.assertEqual(["tools/routes.py:1"], target_relative_recipe_census(root))

    def test_a_missing_exception_literal_is_named_by_the_census(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = root / "tools"
            tools.mkdir()
            (tools / "wave_driver.py").write_text(
                'ROUTE = "python3 tools/x.py run"\n', encoding="utf-8"
            )
            expected = sorted(
                [
                    "tools/wave_driver.py:1",
                    "tools/wave_driver.py: missing exception 'final-close quality gate' "
                    "(the final close runs this inside its toolkit clone): "
                    "'python3 tools/skill_payload_budget.py'",
                    "tools/wave_driver.py: missing exception "
                    "'codex_thread launch-inventory identity' "
                    "(the launch inventory stores this identity and does not print it as "
                    "a route): 'python3 tools/codex_thread.py --task-class verification'",
                ]
            )
            self.assertEqual(expected, target_relative_recipe_census(root))

    def test_the_whole_tree_follows_the_prospective_rule(self) -> None:
        self.assertEqual(prospective_rule_defects(ROOT), [])

    def test_the_classified_phase_contract_leaves_the_census(self) -> None:
        census = refusal_route_census(ROOT)
        self.assertEqual(
            [site for site in census if site.startswith(f"{PHASE_CONTRACT}:")], []
        )

    def test_every_route_has_a_known_class_and_a_reason(self) -> None:
        defects = [
            f"{path}: {key!r}"
            for path, (routes, _complete) in load_route_tables().items()
            for key, (kind, reason) in routes.items()
            if kind not in ROUTE_CLASSES or not reason.strip()
        ]
        self.assertEqual(defects, [])

    def test_the_phase_contract_table_is_read_by_name_and_complete(self) -> None:
        tables = load_route_tables()
        self.assertEqual(
            (
                table_module_name(PHASE_CONTRACT),
                tables[PHASE_CONTRACT][1],
                set(tables[PHASE_CONTRACT][0]),
            ),
            (
                "tests.refusal_routes_review_cycle_phase_contract",
                True,
                {"dry_run_planned_sequence"},
            ),
        )

    def test_an_absent_table_module_is_an_empty_table(self) -> None:
        with mock.patch.object(importlib, "import_module", side_effect=_missing_module):
            tables = load_route_tables()
        self.assertEqual(tables, {path: ({}, False) for path in LIFECYCLE_FILES})

    def test_an_unreachable_function_is_called_by_no_shipped_tool(self) -> None:
        """Every step of `CHAIN_STEPS` runs a `tools/` CLI, which calls into `references/`."""

        unreachable = {
            (key if isinstance(key, str) else key[0]).rpartition(".")[2]
            for routes, _complete in load_route_tables().values()
            for key, (kind, _reason) in routes.items()
            if kind == "unreachable"
        }
        callers = sorted(
            f"{path.relative_to(ROOT).as_posix()} calls {name}, which a step of "
            f"{CHAIN_STEPS} may reach"
            for path in [*ROOT.glob("tools/*.py"), *ROOT.glob("references/*.py")]
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if isinstance(node, ast.Call)
            for name in [getattr(node.func, "id", getattr(node.func, "attr", ""))]
            if name in unreachable
        )
        self.assertEqual(callers, [])

    def test_every_consumer_hit_names_a_site_and_its_report(self) -> None:
        sites = raise_sites(ROOT)
        missing = [
            f"{path}: {hit.function} {hit.message!r}"
            for path, hits in CONSUMER_HITS.items()
            for hit in hits
            if not any(
                site.function == hit.function and site.message.startswith(hit.message)
                for site in sites[path]
            )
        ]
        absent = sorted(
            {
                hit.report
                for hits in CONSUMER_HITS.values()
                for hit in hits
                if not (ROOT / hit.report.partition("#")[0]).is_file()
            }
        )
        reports = {hit.report for hits in CONSUMER_HITS.values() for hit in hits}
        self.assertEqual((missing, absent, reports), ([], [], set(LISTED_REPORTS)))

    def test_final_gate_overlay_refusals_have_local_recovery_routes(self) -> None:
        path = "tools/wave_driver.py"
        routes, _complete = load_route_tables()[path]
        sites = raise_sites(ROOT)[path]
        for function in (
            "_gate_overlay_git",
            "_integrate_with_gate_gitlinks",
            "_integrate_in_detached_checkout",
            "_gate_overlay_pin",
            "_require_gitlink_source",
            "validate_gate_overlays",
            "apply_gate_overlays",
        ):
            with self.subTest(function=function):
                matches = [site for site in sites if site.function == function]
                self.assertTrue(matches)
                self.assertTrue(all(_classified(site, routes) for site in matches))

    def test_hard_refusal_invariants_are_closed_and_advisory_warnings_do_not_block(
        self,
    ) -> None:
        self.assertEqual(len(refusal_route.HARD_REFUSAL_INVARIANTS), 5)
        for item in refusal_route.HardInvariant:
            self.assertIs(refusal_route.require_hard_invariant(item), item)
            self.assertIs(refusal_route.require_hard_invariant(item.value), item)
        with self.assertRaises(ValueError):
            refusal_route.require_hard_invariant("filename-token-style")
        record = refusal_route.advisory_warning(
            "REPORT_FILENAME_STYLE",
            "report lacks -impl-report- token; role read from structure",
            route="rename on next cycle if desired",
        )
        self.assertEqual(record["severity"], "warn")
        self.assertFalse(record["blocking"])
        self.assertEqual(
            refusal_route.format_advisory_warning(
                "REPORT_FILENAME_STYLE",
                "report lacks -impl-report- token",
            ),
            "WARNING [REPORT_FILENAME_STYLE]: report lacks -impl-report- token",
        )
        self.assertEqual(
            refusal_route.format_advisory_warning(
                "STALL_DEFAULT",
                "Goal omits Stall window; using default 2",
                route="add **Stall window:** 2",
            ),
            "WARNING [STALL_DEFAULT]: Goal omits Stall window; using default 2 "
            "(Suggested: add **Stall window:** 2)",
        )
        with self.assertRaises(ValueError):
            refusal_route.advisory_warning("", "detail")
        with self.assertRaises(ValueError):
            refusal_route.advisory_warning("CODE", "   ")


def _missing_module(name: str) -> ModuleType:
    raise ModuleNotFoundError(f"No module named {name!r}", name=name)


if __name__ == "__main__":
    unittest.main()
