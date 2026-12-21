#!/usr/bin/env python3
"""Read the repository's fail-closed gate-depth membership declaration.

The declaration is intentionally small and explicit.  A member listed at a
shallow depth must be present in the discovered repository; an absent member
is a refusal rather than a silently shrinking selection.  Members not listed
at either shallow depth resolve to ``full``.  A depth is cumulative: ``wave``
selects ``fast``'s members as well as its own, so a wave-boundary gate can
never skip what the worker gate before it ran.  The reader has no result cache
and never records a gate outcome.
"""

from __future__ import annotations

import ast
import os
import re
from collections.abc import Iterable, Mapping
from pathlib import Path, PurePosixPath
from types import MappingProxyType


DEPTHS = ("fast", "wave", "full")
SHALLOW_DEPTHS = ("fast", "wave")
# A depth selects its own members and every shallower depth's members.  The
# non-cumulative form was measured and was wrong: `fast` held 18 modules and
# `wave` 12 with intersection 0, so a wave-boundary gate skipped every module
# the worker gate before it had run, and the seeded-defect comparison recorded
# that as its own miss row.
CUMULATIVE_DEPTHS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {"fast": ("fast",), "wave": ("fast", "wave"), "full": DEPTHS}
)

# These memberships are a declaration, not a derived result: nothing here reads
# a profile, a timing record, or a recall verdict, and this module stores no
# gate outcome.  The quiet-machine per-module timing a shallow assignment must
# be re-derived from, and the seeded-defect recall table that alone can admit a
# gate point to one of these depths, are recorded in the implementation report
# of `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`;
# `references/gate-depth.md` owns that admission rule.  Runtime cost admits
# nothing on its own, and the selection signal is I/O class, flakiness, and
# blast radius rather than the test's unit/integration label.
PYTHON_DEPTH_MEMBERS: Mapping[str, frozenset[str]] = MappingProxyType(
    {
        "fast": frozenset(
            {
                "tests.test_binding_behaviour_claim_contract",
                "tests.test_brain_memory_contract",
                "tests.test_brain_memory_setup_contract",
                "tests.test_concurrent_test_run",
                "tests.test_dependency_contract",
                "tests.test_git_spawn_census",
                "tests.test_install_contract",
                "tests.test_launch_preconditions",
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
                "tests.test_falsifiable_card_contract",
                "tests.test_foreign_repo_gate",
                "tests.test_lifecycle_gate_dispatch",
                "tests.test_operator_intake_research_contract",
                "tests.test_protected_runtime_record",
                "tests.test_prototype_delivery_handoff_contract",
                "tests.test_review_route_plan",
                "tests.test_version_consistency",
            }
        ),
    }
)


class GateDepthRefused(ValueError):
    """A malformed depth name or stale/ambiguous membership declaration."""


#: Repository-relative Python paths inside a test's string, such as a path
#: passed to `spec_from_file_location`.
_REPOSITORY_PY_PATH = re.compile(r"(?<![\w./-])((?:[\w.-]+/)+[\w.-]+\.py)\b")
_FILE_LOADERS = frozenset({"spec_from_file_location", "SourceFileLoader", "run_path"})
PROSE_SWEEP_MODULE = "tests.test_lightweight_contract"


def _loads_by_path(tree: ast.AST) -> bool:
    return any(
        isinstance(node, ast.Call)
        and (
            node.func.attr
            if isinstance(node.func, ast.Attribute)
            else getattr(node.func, "id", None)
        )
        in _FILE_LOADERS
        for node in ast.walk(tree)
    )


def _path_strings(node: ast.AST) -> list[str]:
    """The repository paths `node` spells with a literal or `a / "b" / "c.py"`."""

    parts: list[str] = []
    while (
        isinstance(node, ast.BinOp)
        and isinstance(node.op, ast.Div)
        and isinstance(node.right, ast.Constant)
        and isinstance(node.right.value, str)
    ):
        parts.append(node.right.value)
        node = node.left
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        parts.append(node.value)
    return _REPOSITORY_PY_PATH.findall("/".join(reversed(parts)))


#: Directory names that never hold a repository's own tests, besides any name
#: containing a dot (`.venv`, `.git`, `pkg.egg-info`) and a virtualenv root.
_SKIPPED_DIRECTORIES = frozenset(
    {"__pycache__", "node_modules", "site-packages", "build", "dist"}
)


def _skipped_directory(directory: Path) -> bool:
    return (
        "." in directory.name
        or directory.name in _SKIPPED_DIRECTORIES
        or (directory / "pyvenv.cfg").exists()
    )


def discover_test_files(root: Path) -> list[str]:
    """Every `test_*.py` and `*_test.py` file under `root`, root-relative and sorted."""

    found: list[str] = []
    for current, directories, files in os.walk(root):
        base = Path(current)
        directories[:] = [d for d in directories if not _skipped_directory(base / d)]
        found.extend(
            (base / name).relative_to(root).as_posix()
            for name in files
            if (name.startswith("test_") and name.endswith(".py"))
            or name.endswith("_test.py")
        )
    return sorted(found)


def module_identifier(path: str) -> str:
    """The dotted root-relative module path: `tests/test_x.py` is `tests.test_x`."""

    return ".".join(PurePosixPath(path).with_suffix("").parts)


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
    module: str, *, declaration: Mapping[str, frozenset[str]] | None = None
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
    depth: str, root: Path, *, declaration: Mapping[str, frozenset[str]] | None = None
) -> list[str]:
    """Select Python modules for a depth, refusing malformed declarations."""

    _validate_depth(depth)
    selected = _default_declaration(root) if declaration is None else declaration
    validate_declaration(root, declaration=selected)
    modules = discover_python_modules(root)
    if depth == "full":
        return modules
    included = frozenset(CUMULATIVE_DEPTHS[depth])
    return [
        module
        for module in modules
        if depth_for_module(module, declaration=selected) in included
    ]


def _declared_value(tree: ast.Module, name: str) -> ast.expr | None:
    """Return the value of the first module-level assignment to `name`."""

    for statement in tree.body:
        if isinstance(statement, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name
            for target in statement.targets
        ):
            return statement.value
        if (
            isinstance(statement, ast.AnnAssign)
            and isinstance(statement.target, ast.Name)
            and statement.target.id == name
        ):
            return statement.value
    return None


def _lane_modules(value: ast.expr | None) -> set[str] | None:
    """Read `LANE` as `tests.`-prefixed stems, or None when it is not a literal."""

    literal: ast.expr | None = value if isinstance(value, ast.Set) else None
    if (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Name)
        and value.func.id in {"frozenset", "set"}
        and not value.keywords
    ):
        if not value.args:
            return set()
        if len(value.args) == 1 and isinstance(
            value.args[0], (ast.Set, ast.List, ast.Tuple)
        ):
            literal = value.args[0]
    if not isinstance(literal, (ast.Set, ast.List, ast.Tuple)):
        return None
    return {
        f"tests.{element.value}"
        for element in literal.elts
        if isinstance(element, ast.Constant) and isinstance(element.value, str)
    }


def test_reach(
    root: Path, changed_paths: Iterable[str], messages: Iterable[str] = ()
) -> dict[str, list[str]]:
    """Return the test modules reached by changed paths and source messages.

    A test module is any `discover_test_files` file, named by `module_identifier`;
    a test outside top-level `tests/` also reaches the modules it imports
    relative to its own directory.

    `default` follows imports, file-loader paths and the tests prose sweep. It
    also includes each test module whose source spells a requested message.
    `new` is `default` intersected with `tests/artifact_layout.py`'s `LANE`
    when that set literal is declared. Otherwise it drops modules listed in
    `NOT_IN_LANE` and `tests.test_artifact_layout`, the latter testing this
    selector. The declarations are read as syntax; this tool never imports a
    test module.
    """

    paths = tuple(changed_paths)
    requested_messages = tuple(message for message in messages if message)
    test_files = discover_test_files(root)
    test_set = {module_identifier(path) for path in test_files}
    importers: dict[str, set[str]] = {}
    reached: set[str] = set()

    top_level = {
        path.relative_to(root).as_posix() for path in (root / "tests").glob("*.py")
    }
    for relative in sorted(top_level | set(test_files)):
        try:
            source = (root / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        module = module_identifier(relative)
        directory = PurePosixPath(relative).parent.parts
        # A test file outside top-level `tests/` also names its siblings bare.
        local = directory != ("tests",)
        if any(message in source for message in requested_messages):
            reached.add(module)
        try:
            tree = ast.parse(source, filename=relative)
        except (SyntaxError, ValueError):
            continue
        by_path = _loads_by_path(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                names = [f"{node.module}.{alias.name}" for alias in node.names]
            else:
                for named in _path_strings(node) if by_path else ():
                    key = ".".join(PurePosixPath(named).with_suffix("").parts)
                    importers.setdefault(key, set()).add(module)
                continue
            for name in names:
                parts = name.split(".")
                for end in range(1, len(parts) + 1):
                    importers.setdefault(".".join(parts[:end]), set()).add(module)
                    if local:
                        key = ".".join((*directory, *parts[:end]))
                        importers.setdefault(key, set()).add(module)

    for changed_path in paths:
        pure = PurePosixPath(changed_path)
        if pure.suffix == ".py":
            path_parts = pure.with_suffix("").parts
            reached.add(
                ".".join(
                    path_parts[:-1] if path_parts[-1] == "__init__" else path_parts
                )
            )
    pending = list(reached)
    while pending:
        for importer in importers.get(pending.pop(), ()):
            if importer not in reached:
                reached.add(importer)
                pending.append(importer)
    if any(path.startswith("tests/") for path in paths):
        reached.add(PROSE_SWEEP_MODULE)

    default = sorted(reached & test_set)
    not_in_lane: set[str] = set()
    lane: set[str] | None = None
    layout_path = root / "tests" / "artifact_layout.py"
    try:
        layout_tree = ast.parse(
            layout_path.read_text(encoding="utf-8"), filename=str(layout_path)
        )
    except (OSError, SyntaxError, UnicodeDecodeError, ValueError):
        layout_tree = None
    if layout_tree is not None:
        value = _declared_value(layout_tree, "NOT_IN_LANE")
        if isinstance(value, ast.Dict):
            not_in_lane = {
                key.value
                for key in value.keys
                if isinstance(key, ast.Constant) and isinstance(key.value, str)
            }
        lane = _lane_modules(_declared_value(layout_tree, "LANE"))

    excluded = {f"tests.{stem}" for stem in not_in_lane}
    excluded.add("tests.test_artifact_layout")
    if lane is not None:
        return {"default": default, "new": sorted((set(default) & lane) - excluded)}
    return {"default": default, "new": sorted(set(default) - excluded)}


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
