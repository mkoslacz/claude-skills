"""One reader per lifecycle Source field, in every surface form the toolkit writes.

`docs/audits/pragmatic-review-report-v144.md#CR-01`. `impl-guide`'s template and
`references/goal-loop.md` write a guide's `**Source:**` bare; delivery reports write
a backticked tuple; a card's Source may be bare, soft-wrapped, grouped
(`` `path#{CR-01,CR-02}` ``) or abbreviated (`` `#CR-02` ``). Readers that took only
code spans from one physical line read a bare guide Source as empty: a consumer's
target-IV replan guide could not launch its first wave, and a class-sourced card
with a wrapped Source escaped `class_card_errors`.

A path-tuple Source (guide header, report header, Goal, Handoff) has one reader,
`round_close.source_entries` (`source_field` joins a wrapped value first). A card's
Source refs have one reader, `finding_guard._card_source_refs`. The census below
fails when a new site reads a Source value by another route.
"""

from __future__ import annotations

import ast
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests import test_context_packet as packet_tests
from tests import test_inner_redispatch as redispatch
from tests import test_round_close as round_close_base
from tests.test_round_close import build_replan_history
from tests.test_wave_driver import LAUNCHABLE_GUIDE
from tools import (
    context_packet,
    inner_redispatch,
    report_preflight,
    round_close,
    wave_driver,
)

ROOT = Path(__file__).resolve().parents[1]

#: Field labels whose value is a lifecycle Source tuple.
SOURCE_LABELS = frozenset({"Source", "Source reports"})
#: Calls that hand back a raw, unparsed Source value.
RAW_SOURCE_CALLS = frozenset({"standalone_sources", "_handoff_source"})
#: Compiled patterns that extract code spans only.
CODE_SPAN_PATTERNS = frozenset(
    {"BACKTICKED", "_BACKTICKED", "BACKTICK", "SOURCE_CELL_ITEM"}
)
#: The one grammar every path-tuple Source value is read through.
CANONICAL_GRAMMAR = ("tools/round_close.py", "source_entries")
#: Every function or module scope allowed to recognise a `**Source:**` line itself,
#: each with why it is not a second reader.
SOURCE_LINE_READERS = {
    ("references/finding_guard.py", "<module>"): "SOURCE_FIELD: the card reader",
    ("tools/report_preflight.py", "standalone_sources"): (
        "the delivery-report validator's line selector; its value goes to the "
        "strict `_tuple` writer contract or to `source_entries`"
    ),
    ("tools/round_close.py", "<module>"): (
        "STANDALONE_SOURCE_LINE and _HEAD_SOURCE_LINE: a rendered-facts shape "
        "check and the correct-head byte mask, both writer-side"
    ),
}
#: Field readers that return one physical line's value.
SINGLE_LINE_READERS = frozenset({"_field", "get"})
#: Every scope allowed to hand a Source label to a single-line field reader, each
#: with why it is not a divergent reader.
SINGLE_LINE_SOURCE_READS = {
    ("tools/outcome_measurement_recovery.py", "_source_subject_uncached"): (
        "its `_field` wraps `round_close._visible_fields`, which joins a Source "
        "label's continuation lines"
    ),
    ("tools/pre_admission_report.py", "pre_admission_blocked_report_errors"): (
        "writer-contract validator: a blocked Handoff Source must be the exact "
        "canonical tuple"
    ),
    ("tools/report_preflight.py", "source_errors"): (
        "writer-contract validator: Handoff Source and Source reports must equal "
        "the strict `_tuple` the report itself carries"
    ),
    ("tools/reader_adjudications.py", "read_reader_adjudications"): (
        "a validated one-line Verification-moment item; its path pattern reads "
        "backticked, bare and comma forms alike"
    ),
    ("tools/reader_adjudications.py", "historical_measurement_corrections"): (
        "a Goal `Source reports` item; its path pattern reads backticked, bare "
        "and comma forms alike"
    ),
    ("tools/reader_adjudications.py", "historical_adjudication_subject"): (
        "a Goal `Source reports` item; its path pattern reads backticked, bare "
        "and comma forms alike"
    ),
}
CENSUS_FILES = (
    "tools/*.py",
    "references/*.py",
    "tests/test_falsifiable_card_contract.py",
)


def _call_name(node: ast.Call) -> str | None:
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    if isinstance(node.func, ast.Name):
        return node.func.id
    return None


def _receiver(node: ast.Call) -> str | None:
    if not isinstance(node.func, ast.Attribute):
        return None
    value = node.func.value
    if isinstance(value, ast.Name):
        return value.id
    if isinstance(value, ast.Attribute):
        return value.attr
    return None


def _source_bearing(node: ast.AST, tainted: set[str]) -> bool:
    """Whether *node* evaluates to a raw Source value, not to something derived from it.

    A raw value is a Source label handed to a field reader, a call returning raw
    Source values, a name bound to one, an item of one, or one of those `or ""`.
    """
    if isinstance(node, ast.BoolOp):
        return any(_source_bearing(value, tainted) for value in node.values)
    if isinstance(node, ast.Subscript):
        if isinstance(node.slice, ast.Constant) and node.slice.value in SOURCE_LABELS:
            return True
        return _source_bearing(node.value, tainted)
    if isinstance(node, ast.Name):
        return node.id in tainted
    if isinstance(node, ast.Call):
        return _call_name(node) in RAW_SOURCE_CALLS or any(
            isinstance(argument, ast.Constant) and argument.value in SOURCE_LABELS
            for argument in node.args
        )
    return False


def _code_span_read(node: ast.Call) -> list[ast.AST]:
    """The arguments a code-span-only extraction reads, or nothing."""
    name = _call_name(node)
    if name not in {"findall", "finditer", "search", "match", "fullmatch"}:
        return []
    if _receiver(node) in CODE_SPAN_PATTERNS:
        return list(node.args)
    if (
        _receiver(node) == "re"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, str)
        and node.args[0].value.startswith("`")
    ):
        return list(node.args[1:])
    return []


def _scopes(tree: ast.Module) -> list[tuple[str, ast.AST]]:
    scopes: list[tuple[str, ast.AST]] = [("<module>", tree)]
    scopes.extend(
        (node.name, node)
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
    )
    return scopes


def _own_nodes(scope: ast.AST) -> list[ast.AST]:
    """Nodes of *scope*, without the bodies of the functions nested in it."""
    nodes: list[ast.AST] = []
    stack = list(ast.iter_child_nodes(scope))
    while stack:
        node = stack.pop()
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            if isinstance(node, ast.ClassDef):
                stack.extend(ast.iter_child_nodes(node))
            continue
        nodes.append(node)
        stack.extend(ast.iter_child_nodes(node))
    return nodes


def _tainted_names(nodes: list[ast.AST]) -> set[str]:
    tainted: set[str] = set()
    while True:
        before = len(tainted)
        for node in nodes:
            pairs: list[tuple[ast.AST, ast.AST]] = []
            if isinstance(node, ast.Assign):
                pairs = [(target, node.value) for target in node.targets]
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                pairs = [(node.target, node.value)]
            elif isinstance(node, ast.For | ast.comprehension):
                pairs = [(node.target, node.iter)]
            for target, value in pairs:
                if _source_bearing(value, tainted):
                    tainted.update(
                        sub.id for sub in ast.walk(target) if isinstance(sub, ast.Name)
                    )
        if len(tainted) == before:
            return tainted


def _is_source_line_literal(value: object) -> bool:
    return isinstance(value, str) and (
        "**Source:**" in value or r"\*\*Source:\*\*" in value
    )


def single_line_reads(root: Path) -> list[str]:
    """Unlisted Source labels handed to a reader that returns one physical line."""
    found: list[str] = []
    paths = sorted({path for pattern in CENSUS_FILES for path in root.glob(pattern)})
    for path in paths:
        relative = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for name, scope in _scopes(tree):
            if (relative, name) in SINGLE_LINE_SOURCE_READS:
                continue
            found.extend(
                f"{relative}:{node.lineno}"
                for node in _own_nodes(scope)
                if isinstance(node, ast.Call)
                and _call_name(node) in SINGLE_LINE_READERS
                and any(
                    isinstance(argument, ast.Constant)
                    and argument.value in SOURCE_LABELS
                    for argument in node.args
                )
            )
    return sorted(set(found))


def census(root: Path) -> tuple[list[str], list[str]]:
    """Code-span-only Source reads, and unlisted `**Source:**` line readers."""
    code_span: list[str] = []
    line_readers: list[str] = []
    paths = sorted({path for pattern in CENSUS_FILES for path in root.glob(pattern)})
    for path in paths:
        relative = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for name, scope in _scopes(tree):
            nodes = _own_nodes(scope)
            tainted = _tainted_names(nodes)
            for node in nodes:
                if not isinstance(node, ast.Call):
                    continue
                if (relative, name) != CANONICAL_GRAMMAR and any(
                    _source_bearing(argument, tainted)
                    for argument in _code_span_read(node)
                ):
                    code_span.append(f"{relative}:{node.lineno}")
                if (relative, name) not in SOURCE_LINE_READERS and any(
                    isinstance(argument, ast.Constant)
                    and _is_source_line_literal(argument.value)
                    for argument in node.args
                ):
                    line_readers.append(f"{relative}:{node.lineno}")
    return sorted(set(code_span)), sorted(set(line_readers))


#: `docs/audits/pragmatic-review-report-v149.md#CR-01`. Every ref these readers hand
#: back is an identity, written in either root's spelling or folded onto the bare
#: `docs/<kind>/` one; it names a file only after the artifact-root mapping resolves it.
REF_CALLS = frozenset(
    {
        "canonical_ref",
        "_canonical_artifact_path",
        "canonical_finding",
        "_card_source_refs",
        "_extract_refs",
        "_scan_refs",
        "_naming_mentions",
        "_guide_cards",
        "effective_attempted_cards",
        "finding_identity_aliases",
        "open_refs",
        "source_entries",
        "source_field",
        "goal_source_roots",
        "standalone_sources",
        "_handoff_source",
    }
)
#: Attributes holding identities (`Card.sources`, `Card.key`, `Artifact.ref_path`).
REF_ATTRIBUTES = frozenset({"sources", "ref_path", "key"})


def _pointer_identity_attributes() -> frozenset[str]:
    """`PhasePointers` fields typed with `str`: the phase machine folds each one.

    `docs/audits/pragmatic-review-report-v150.md#CR-03`. The resume replay hands
    `machine.pointers.verification_chain_head` to a Git history read; it is the
    folded `docs/<kind>/` identity, which names no file in a layout-`new` tree.
    """
    tree = ast.parse(
        (ROOT / "references" / "review-cycle-phase-contract.py").read_text(
            encoding="utf-8"
        )
    )
    return frozenset(
        item.target.id
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef) and node.name == "PhasePointers"
        for item in node.body
        if isinstance(item, ast.AnnAssign)
        and isinstance(item.target, ast.Name)
        and "str" in ast.unparse(item.annotation)
    )


#: The phase machine's identity pointers (`machine.pointers.current_guide`, …).
POINTER_ATTRIBUTES = _pointer_identity_attributes()
#: Attributes holding a physical path by construction (`Artifact.path`, a resume
#: chain segment's `physical`).
PHYSICAL_ATTRIBUTES = frozenset({"path", "physical"})
#: The physical resolvers: each maps an identity onto the one file under either root.
#: `round_close.artifact_file` is the worktree reader every new site uses.
PHYSICAL_RESOLVERS = {
    "artifact_file": "round_close: the worktree file under either root, exactly one",
    "_committed_text": "round_close: artifact_file, then the committed bytes",
    "_blob_at": "round_close: an identity's bytes at a commit under either root",
    "committed_artifact_path": "context_packet: the physical name at a commit",
    "_physical": "outcome_measurement_recovery: the physical name at a commit",
    "_blob": "outcome_measurement_recovery: _physical, then the bytes",
    "_first_commit": "outcome_measurement_recovery: _physical, then its first write",
}
#: `finding_guard.parse_artifact` opens the path it is handed. Every other opener is
#: derived per file: a function, method or nested loader whose `str` parameter
#: reaches an unresolved open, matched where that file calls it by name.
PATH_OPENERS = {"parse_artifact": 1}
_STRING_METHODS = frozenset(
    {
        "as_posix",
        "casefold",
        "group",
        "lower",
        "lstrip",
        "partition",
        "removeprefix",
        "removesuffix",
        "replace",
        "rpartition",
        "rsplit",
        "rstrip",
        "split",
        "strip",
    }
)
_CARRYING_CALLS = frozenset(
    {
        "Path",
        "PurePosixPath",
        "frozenset",
        "fromkeys",
        "fspath",
        "fullmatch",
        "iter",
        "list",
        "match",
        "next",
        "reversed",
        "search",
        "set",
        "sorted",
        "str",
        "tuple",
    }
)
_FILE_READS = frozenset({"exists", "is_file", "open", "read_bytes", "read_text"})
#: The toolkit code plus every staged gate reader module.
PHYSICAL_CENSUS_FILES = (
    "tools/*.py",
    "references/*.py",
    "tests/test_falsifiable_card_contract.py",
    "tests/test_finding_guard.py",
    "tests/test_finding_guard_2.py",
    "tests/test_gate_reader_scope_contract.py",
    "tests/test_goal_loop_contract.py",
    "tests/test_lightweight_contract.py",
    "tests/test_report_content_contract.py",
    "tests/test_report_content_contract_2.py",
    "tests/test_report_content_contract_3.py",
    "tests/test_review_cycle_change_brief_contract.py",
    "tests/test_runtime_execution_contract.py",
)


def _ref_bearing(node: ast.AST, tainted: set[str], aliases: set[str]) -> bool:
    """Whether *node* evaluates to a lifecycle identity not yet resolved to a file."""
    if isinstance(node, ast.Compare | ast.Lambda):
        return False
    if isinstance(node, ast.Call):
        name = _call_name(node)
        if name in PHYSICAL_RESOLVERS:
            return False
        if name in REF_CALLS or name in aliases:
            return True
        if isinstance(node.func, ast.Attribute) and name in _STRING_METHODS:
            return _ref_bearing(node.func.value, tainted, aliases)
        return name in _CARRYING_CALLS and any(
            _ref_bearing(argument, tainted, aliases)
            for argument in [*node.args, *(item.value for item in node.keywords)]
        )
    if isinstance(node, ast.Attribute):
        if node.attr in PHYSICAL_ATTRIBUTES:
            return False
        if node.attr in REF_ATTRIBUTES or node.attr in POINTER_ATTRIBUTES:
            return True
    if isinstance(node, ast.ListComp | ast.SetComp | ast.GeneratorExp | ast.DictComp):
        local = set(tainted)
        for generator in node.generators:
            if _ref_bearing(generator.iter, local, aliases):
                local.update(
                    sub.id
                    for sub in ast.walk(generator.target)
                    if isinstance(sub, ast.Name)
                )
        elements = (
            [node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt]
        )
        return any(_ref_bearing(element, local, aliases) for element in elements)
    if isinstance(node, ast.Name):
        return node.id in tainted
    return any(
        _ref_bearing(child, tainted, aliases) for child in ast.iter_child_nodes(node)
    )


def _ref_aliases(nodes: list[ast.AST]) -> set[str]:
    """Local names bound to an identity reader (`canonical = guard._canonical…`)."""
    return {
        target.id
        for node in nodes
        if isinstance(node, ast.Assign)
        and isinstance(node.value, ast.Attribute | ast.Name)
        and (
            node.value.attr if isinstance(node.value, ast.Attribute) else node.value.id
        )
        in REF_CALLS
        for target in node.targets
        if isinstance(target, ast.Name)
    }


def _ref_names(nodes: list[ast.AST], aliases: set[str]) -> set[str]:
    return _ref_names_from(nodes, set(), aliases)


def _ref_names_from(
    nodes: list[ast.AST], seed: set[str], aliases: set[str]
) -> set[str]:
    tainted = set(seed)
    while True:
        before = len(tainted)
        for node in nodes:
            pairs: list[tuple[ast.AST, ast.AST]] = []
            if isinstance(node, ast.Assign):
                pairs = [(target, node.value) for target in node.targets]
            elif isinstance(node, ast.AnnAssign | ast.NamedExpr) and node.value:
                pairs = [(node.target, node.value)]
            elif isinstance(node, ast.For | ast.comprehension):
                pairs = [(node.target, node.iter)]
            for target, value in pairs:
                if _ref_bearing(value, tainted, aliases):
                    tainted.update(
                        sub.id for sub in ast.walk(target) if isinstance(sub, ast.Name)
                    )
        if len(tainted) == before:
            return tainted


def _unresolved_opens(
    nodes: list[ast.AST],
    tainted: set[str],
    aliases: set[str],
    openers: dict[str, set[int]],
) -> list[int]:
    """Lines joining, reading or naming to Git an identity as if it were a file."""

    def bearing(node: ast.AST) -> bool:
        return _ref_bearing(node, tainted, aliases)

    found: list[int] = []
    for node in nodes:
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            if bearing(node.right) and not bearing(node.left):
                found.append(node.lineno)
        elif isinstance(node, ast.JoinedStr):
            found.extend(
                node.lineno
                for previous, part in zip(node.values, node.values[1:], strict=False)
                if isinstance(previous, ast.Constant)
                and str(previous.value).endswith(":")
                and isinstance(part, ast.FormattedValue)
                and bearing(part.value)
            )
        elif isinstance(node, ast.Call):
            name = _call_name(node)
            arguments = node.args
            if (
                any(
                    position < len(arguments) and bearing(arguments[position])
                    for position in openers.get(name or "", ())
                )
                or (
                    isinstance(node.func, ast.Attribute)
                    and name in _FILE_READS
                    and bearing(node.func.value)
                )
                or (name == "open" and arguments and bearing(arguments[0]))
                or any(
                    isinstance(argument, ast.Constant)
                    and argument.value == "--"
                    and any(bearing(rest) for rest in arguments[index + 1 :])
                    for index, argument in enumerate(arguments)
                )
            ):
                found.append(node.lineno)
    return found


def physical_open_census(root: Path) -> list[str]:
    """Sites opening a lifecycle identity as a path instead of resolving its file.

    `CLAUDE.md`: "Alias folding belongs to identity comparisons and open-set
    digests; Git reads use the uniquely resolved physical artifact path." A value
    from the Source and card readers or an identity helper reaching a path join, a
    file read, a `rev:path` object name, a `-- path` pathspec or a path opener
    without passing a `PHYSICAL_RESOLVERS` call is one site.
    """
    paths = sorted(
        {path for pattern in PHYSICAL_CENSUS_FILES for path in root.glob(pattern)}
    )
    found: set[str] = set()
    for path in paths:
        relative = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        scopes = [
            (scope, _own_nodes(scope))
            for name, scope in _scopes(tree)
            if name not in PHYSICAL_RESOLVERS
        ]
        openers = {name: {position} for name, position in PATH_OPENERS.items()}
        candidates = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name not in PHYSICAL_RESOLVERS
        ]
        while True:
            before = sum(map(len, openers.values()))
            for function in candidates:
                nodes = _own_nodes(function)
                aliases = _ref_aliases(nodes)
                parameters = [
                    item
                    for item in [*function.args.posonlyargs, *function.args.args]
                    if item.arg not in {"self", "cls"}
                ]
                for position, parameter in enumerate(parameters):
                    if ast.unparse(parameter.annotation or ast.Constant(None)) != "str":
                        continue
                    tainted = _ref_names_from(nodes, {parameter.arg}, aliases)
                    if _unresolved_opens(nodes, tainted, aliases, openers):
                        openers.setdefault(function.name, set()).add(position)
            if sum(map(len, openers.values())) == before:
                break
        for _, nodes in scopes:
            aliases = _ref_aliases(nodes)
            found.update(
                f"{relative}:{line}"
                for line in _unresolved_opens(
                    nodes, _ref_names(nodes, aliases), aliases, openers
                )
            )
    return sorted(
        found, key=lambda site: (site.rpartition(":")[0], int(site.rpartition(":")[2]))
    )


#: `docs/audits/pragmatic-review-report-v150.md#CR-03`, the other direction: a
#: resolved physical path handed to the phase machine, whose fields hold folded
#: identities, compares unequal to its own pointer in a layout-`new` tree.
PHYSICAL_PRODUCERS = frozenset({"_committed_text", "artifact_file"})
#: The phase machine's receivers in the toolkit code.
PHASE_RECEIVERS = frozenset({"contract", "machine"})
#: Contract calls that take physical paths by design. `plan_implementation_invocation`
#: renders the exact command a caller passes, from physical paths.
PHYSICAL_CONTRACT_CALLS = frozenset({"plan_implementation_invocation"})


def _physical_names(nodes: list[ast.AST]) -> set[str]:
    """Local names bound to a resolved physical path (`physical, text = _committed_text(...)`)."""
    names: set[str] = set()
    for node in nodes:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        value, target = node.value, node.targets[0]
        resolved = isinstance(value, ast.Attribute) and value.attr == "physical"
        while isinstance(value, ast.Call):
            if _call_name(value) in PHYSICAL_PRODUCERS:
                resolved = True
                break
            if not isinstance(value.func, ast.Attribute) or value.func.attr not in {
                "as_posix",
                "relative_to",
            }:
                break
            value = value.func.value
        if not resolved:
            continue
        if isinstance(target, ast.Tuple) and target.elts:
            target = target.elts[0]
        if isinstance(target, ast.Name):
            names.add(target.id)
    return names


#: `docs/audits/pragmatic-review-report-v150.md#CR-03`. A ref read from a committed
#: report's text keeps the spelling its author wrote, either root's form; the folded
#: identities below compare equal to it only after `canonical_ref` folds it too.
WRITTEN_REF_CALLS = frozenset({"findall", "_package_field", "_field"})
#: Folded identities: the identity helpers, and the attributes holding one.
IDENTITY_CALLS = frozenset({"canonical_ref", "_canonical_artifact_path"})
IDENTITY_ATTRIBUTES = frozenset(
    {"key", "sources", "ref_path", "outcome_report", "cards", "finding_refs"}
)
_UNWRAP_CALLS = frozenset({"frozenset", "list", "set", "sorted", "tuple"})


def _identity_value(node: ast.AST, identities: set[str]) -> bool:
    """Whether *node* is a folded identity, or a collection of them."""
    if isinstance(node, ast.Call):
        name = _call_name(node)
        if name in IDENTITY_CALLS:
            return True
        if name == "map" and len(node.args) == 2:
            return _call_name_of(node.args[0]) in IDENTITY_CALLS
        if name in _UNWRAP_CALLS and len(node.args) == 1:
            return _identity_value(node.args[0], identities)
        if name in {"items", "keys"} and isinstance(node.func, ast.Attribute):
            return _identity_value(node.func.value, identities)
        return False
    if isinstance(node, ast.Attribute):
        return node.attr in IDENTITY_ATTRIBUTES or node.attr in POINTER_ATTRIBUTES
    if isinstance(node, ast.Name):
        return node.id in identities
    if isinstance(node, ast.List | ast.Set | ast.Tuple):
        return bool(node.elts) and all(
            _identity_value(element, identities) for element in node.elts
        )
    if isinstance(node, ast.ListComp | ast.SetComp | ast.GeneratorExp):
        return _identity_value(
            node.elt, identities | _comprehension_identities(node, identities)
        )
    if isinstance(node, ast.DictComp):
        return _identity_value(
            node.key, identities | _comprehension_identities(node, identities)
        )
    return False


def _call_name_of(node: ast.AST) -> str | None:
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    return None


def _comprehension_identities(node: ast.AST, identities: set[str]) -> set[str]:
    local: set[str] = set()
    for generator in getattr(node, "generators", ()):
        if _identity_value(generator.iter, identities | local):
            target = generator.target
            if isinstance(target, ast.Tuple) and target.elts:
                target = target.elts[0]
            if isinstance(target, ast.Name):
                local.add(target.id)
    return local


def _written_value(node: ast.AST, written: set[str]) -> bool:
    """Whether *node* is a ref spelled as a committed report wrote it."""
    if isinstance(node, ast.Call):
        name = _call_name(node)
        if name in IDENTITY_CALLS:
            return False
        if name in WRITTEN_REF_CALLS:
            return True
        if name in _UNWRAP_CALLS and len(node.args) == 1:
            return _written_value(node.args[0], written)
        if name in {"strip", "rstrip", "lstrip"} and isinstance(
            node.func, ast.Attribute
        ):
            return _written_value(node.func.value, written)
        return False
    if isinstance(node, ast.BoolOp):
        return any(_written_value(value, written) for value in node.values)
    if isinstance(node, ast.Name):
        return node.id in written
    if isinstance(node, ast.ListComp | ast.SetComp | ast.GeneratorExp):
        return not _identity_value(node.elt, set()) and any(
            _written_value(generator.iter, written) for generator in node.generators
        )
    return False


def _spelling_mismatches(nodes: list[ast.AST]) -> list[int]:
    """Comparisons of a written ref with a folded identity, in line order."""
    events: list[tuple[int, int, ast.AST]] = sorted(
        (
            (getattr(node, "lineno", 0), getattr(node, "col_offset", 0), node)
            for node in nodes
            if isinstance(
                node,
                ast.Assign
                | ast.For
                | ast.Compare
                | ast.Call
                | ast.ListComp
                | ast.SetComp
                | ast.GeneratorExp,
            )
        ),
        key=lambda item: (item[0], item[1]),
    )
    written: set[str] = set()
    identities: set[str] = set()
    found: list[int] = []
    for _, _, node in events:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Tuple) and target.elts:
                target = target.elts[0]
            if isinstance(target, ast.Name):
                written.discard(target.id)
                identities.discard(target.id)
                if _written_value(node.value, written):
                    written.add(target.id)
                elif _identity_value(node.value, identities):
                    identities.add(target.id)
        elif isinstance(node, ast.For):
            target = node.target
            if isinstance(target, ast.Tuple) and target.elts:
                target = target.elts[0]
            if isinstance(target, ast.Name) and _identity_value(node.iter, identities):
                identities.add(target.id)
        elif isinstance(node, ast.ListComp | ast.SetComp | ast.GeneratorExp):
            identities |= _comprehension_identities(node, identities)
        elif isinstance(node, ast.Compare) and len(node.ops) == 1:
            left, right = node.left, node.comparators[0]
            if isinstance(node.ops[0], ast.Eq | ast.NotEq):
                if (
                    _written_value(left, written) and _identity_value(right, identities)
                ) or (
                    _written_value(right, written) and _identity_value(left, identities)
                ):
                    found.append(node.lineno)
            elif (
                isinstance(node.ops[0], ast.In | ast.NotIn)
                and _written_value(right, written)
                and _identity_value(left, identities)
            ):
                found.append(node.lineno)
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "find"
            and node.args
            and _written_value(node.func.value, written)
            and _identity_value(node.args[0], identities)
        ):
            found.append(node.lineno)
    return found


def identity_spelling_census(root: Path) -> list[str]:
    """Sites comparing a lifecycle path in another spelling with a folded identity.

    Two shapes: a resolved physical path handed to the phase machine, and a ref
    read from a committed report's text compared with a folded identity.
    """
    found: set[str] = set()
    for path in sorted(root.glob("tools/*.py")):
        relative = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for _, scope in _scopes(tree):
            nodes = _own_nodes(scope)
            found.update(f"{relative}:{line}" for line in _spelling_mismatches(nodes))
            physical = _physical_names(nodes)
            for node in nodes:
                if (
                    not isinstance(node, ast.Call)
                    or _receiver(node) not in PHASE_RECEIVERS
                    or _call_name(node) in PHYSICAL_CONTRACT_CALLS
                ):
                    continue
                found.update(
                    f"{relative}:{value.lineno}"
                    for value in [*node.args, *(item.value for item in node.keywords)]
                    if (isinstance(value, ast.Name) and value.id in physical)
                    or (isinstance(value, ast.Attribute) and value.attr == "physical")
                )
    return sorted(
        found, key=lambda site: (site.rpartition(":")[0], int(site.rpartition(":")[2]))
    )


class SourceFieldCensusTests(unittest.TestCase):
    def test_no_source_value_is_read_by_a_code_span_only_route(self) -> None:
        code_span, line_readers = census(ROOT)
        self.assertEqual([], code_span)
        self.assertEqual([], line_readers)

    def test_no_source_label_is_read_as_one_physical_line(self) -> None:
        self.assertEqual([], single_line_reads(ROOT))

    def test_the_single_line_census_sees_a_planted_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory)
            (planted / "tools").mkdir()
            (planted / "tools" / "planted.py").write_text(
                "def guide(text):\n"
                '    return _entries(_first_fields(text).get("Source") or "")\n'
                "def goal(text):\n"
                '    return goal_source_roots(_field(text, "Source reports"))\n'
                "def fine(text):\n"
                '    return source_field(text, "Source reports")\n',
                encoding="utf-8",
            )
            self.assertEqual(
                ["tools/planted.py:2", "tools/planted.py:4"],
                single_line_reads(planted),
            )

    def test_the_census_sees_each_divergent_shape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory)
            (planted / "tools").mkdir()
            (planted / "tools" / "planted.py").write_text(
                "def guide(text):\n"
                '    return BACKTICKED.findall(_field(text, "Source") or "")\n'
                "def report(text):\n"
                "    for value in standalone_sources(text):\n"
                "        yield BACKTICKED.findall(value)\n"
                "def roots(text):\n"
                '    declared = _field(text, "Source reports")\n'
                '    return re.findall(r"`([^`]+)`", declared)\n'
                "def card(lines):\n"
                '    return [line for line in lines if line.startswith("**Source:** ")]\n'
                "def fine(text):\n"
                '    return source_entries(_field(text, "Source"))\n',
                encoding="utf-8",
            )
            self.assertEqual(
                (
                    [
                        "tools/planted.py:2",
                        "tools/planted.py:5",
                        "tools/planted.py:8",
                    ],
                    ["tools/planted.py:10"],
                ),
                census(planted),
            )


class PhysicalOpenCensusTests(unittest.TestCase):
    """`docs/audits/pragmatic-review-report-v149.md#CR-01`: identities open no file."""

    def test_no_lifecycle_identity_is_opened_as_a_path(self) -> None:
        self.assertEqual([], physical_open_census(ROOT))

    def test_the_physical_census_sees_each_unresolved_shape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory)
            (planted / "tools").mkdir()
            (planted / "tools" / "planted.py").write_text(
                "def cards(root, text):\n"
                "    for card in _guide_cards(text):\n"
                "        for ref in card.sources:\n"
                '            (root / ref.rsplit("#", 1)[0]).read_text()\n'
                "def feedback(root, text):\n"
                '    head = source_field(text)[0].partition("#")[0]\n'
                '    return _git_show_optional(root, f"HEAD:{head}")\n'
                "def history(root, value):\n"
                '    return git(root, "log", "--", canonical_ref(value))\n'
                "class Reader:\n"
                "    @staticmethod\n"
                "    def read_target_file(target, relative: str):\n"
                "        return (target / relative).read_text()\n"
                "    @classmethod\n"
                "    def opener(cls, target, text):\n"
                "        for ref in source_entries(text):\n"
                "            cls.read_target_file(target, ref)\n"
                "            safe(target, ref)\n"
                "def safe(target, relative: str):\n"
                "    return artifact_file(target, relative).read_text()\n"
                "def resolved(root, text, artifact):\n"
                "    for card in _guide_cards(text):\n"
                "        for ref in card.sources:\n"
                "            artifact_file(root, ref).read_text()\n"
                '            _blob_at(root, "HEAD", canonical_ref(ref))\n'
                "    (root / artifact.path).read_text()\n",
                encoding="utf-8",
            )
            self.assertEqual(
                [
                    "tools/planted.py:4",
                    "tools/planted.py:7",
                    "tools/planted.py:9",
                    "tools/planted.py:17",
                ],
                physical_open_census(planted),
            )

    def test_the_physical_census_sees_a_phase_pointer_handed_to_git_history(
        self,
    ) -> None:
        self.assertEqual(
            set(), {"verification_chain_head", "current_guide"} - POINTER_ATTRIBUTES
        )
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory)
            (planted / "tools").mkdir()
            (planted / "tools" / "planted.py").write_text(
                "def _history(root, head, path: str):\n"
                '    return git(root, "log", "--follow", head, "--", path)\n'
                "def _adding_commit(root, head, path: str):\n"
                "    return _history(root, head, path)[0]\n"
                "def replay(root, head, machine):\n"
                "    report = machine.pointers.verification_chain_head\n"
                "    _adding_commit(root, head, report)\n"
                "    physical, _ = _committed_text(root, report)\n"
                "    _adding_commit(root, head, physical)\n"
                "    _adding_commit(root, head, artifact_file(root, report).as_posix())\n",
                encoding="utf-8",
            )
            self.assertEqual(["tools/planted.py:7"], physical_open_census(planted))

    def test_no_physical_path_enters_a_phase_machine_identity(self) -> None:
        self.assertEqual([], identity_spelling_census(ROOT))

    def test_the_spelling_census_sees_each_unfolded_comparison(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory)
            (planted / "tools").mkdir()
            (planted / "tools" / "planted.py").write_text(
                "def closing(root, head, machine):\n"
                "    closing_path, _ = _committed_text(root, head)\n"
                "    contract.ScopedScopeChange(closing_verification_report=closing_path)\n"
                "    machine.begin_next_outcome(closing_path)\n"
                "    contract.ScopedScopeChange(\n"
                "        closing_verification_report=canonical_ref(closing_path)\n"
                "    )\n"
                "    guide = artifact_file(root, head).relative_to(root).as_posix()\n"
                "    contract.plan_implementation_invocation(guide=guide)\n"
                "def segment_guide(segment):\n"
                "    contract.EffectReplanEvidence(guide=segment.physical)\n"
                "def reused(row, expected, text, raw, cards):\n"
                "    reports = BACKTICKED.findall(row)\n"
                "    if reports != [expected.outcome_report]:\n"
                "        return False\n"
                '    evidence = _package_field(text, "Scoped card evidence") or ""\n'
                "    finding_refs = frozenset(map(canonical_ref, raw))\n"
                "    card_sources = {card.key: card.sources for card in cards}\n"
                "    for ref in finding_refs:\n"
                "        if ref not in evidence:\n"
                "            return False\n"
                "    covering = [card for card, refs in card_sources.items()]\n"
                "    for card in covering:\n"
                "        evidence.find(card)\n"
                "    folded = list(map(canonical_ref, BACKTICKED.findall(row)))\n"
                "    evidence = BACKTICKED.sub(fold, evidence)\n"
                "    return folded == [expected.outcome_report] and card in evidence\n",
                encoding="utf-8",
            )
            self.assertEqual(
                [
                    "tools/planted.py:3",
                    "tools/planted.py:4",
                    "tools/planted.py:11",
                    "tools/planted.py:14",
                    "tools/planted.py:20",
                    "tools/planted.py:24",
                ],
                identity_spelling_census(planted),
            )


class SourceFieldFormTests(unittest.TestCase):
    PATH_A = "docs/impl-guides/a-verify-report-20261128-1200.md"
    PATH_B = "docs/impl-guides/b-impl-report-20261128-1100.md"

    def test_every_written_form_of_a_path_tuple_reads_the_same(self) -> None:
        a, b = self.PATH_A, self.PATH_B
        for form in (
            f"**Source:** `{a}`, `{b}`\n",
            f"**Source:** {a}, {b}\n",
            f"**Source:** `{a}`,\n`{b}`\n",
            f"**Source:** {a},\n  {b}\n",
            f"- **Source:** `{a}`, `{b}`\n",
        ):
            with self.subTest(form=form):
                self.assertEqual(
                    (a, b),
                    round_close.source_field(f"# Guide\n\n{form}\n**Wave:** 1\n"),
                )

    def test_a_continuation_stops_at_the_next_field_and_at_a_blank_line(self) -> None:
        a = self.PATH_A
        self.assertEqual(
            (a,),
            round_close.source_field(f"**Source:** {a}\n**Generated:** `x`, `y`\n"),
        )
        self.assertEqual(
            (a,), round_close.source_field(f"**Source:** {a}\n\n- `docs/x.md`\n")
        )
        self.assertEqual((), round_close.source_field("# No source\n"))

    def test_progress_and_goal_readers_join_a_wrapped_source(self) -> None:
        a, b = self.PATH_A, self.PATH_B
        text = (
            f"# Guide\n\n**Source:** {a},\n  {b}\n\n**Source reports:** `{a}`,\n`{b}`\n"
        )
        self.assertEqual([[a, b]], list(round_close._source_tuples(text)))
        self.assertEqual(
            [f"`{a}`, `{b}`"], round_close._visible_fields(text, "Source reports")
        )
        self.assertEqual((a, b), round_close.source_field(text, "Source reports"))

    def test_progress_and_resume_read_one_grammar(self) -> None:
        value = f"{self.PATH_A}, {self.PATH_B}"
        self.assertEqual(
            list(round_close.source_entries(value)), round_close._entries(value)
        )
        self.assertEqual(
            round_close.source_entries(value), round_close.goal_source_roots(value)
        )


CLASS_SOURCE = "docs/audits/class-report.md"
CLASS_REPORT = f"""# Code review

## Findings

| ID | Area | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| CR-01 | 1 | med. | `src/a.py` | Class: readers share one grammar; sweep: `git grep -n x -- src`; instances: 2 | fix |
| CR-02 | 1 | med. | `src/c.py` | Class: writers share one grammar; sweep: `git grep -n y -- src`; instances: 1 | fix |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `{CLASS_SOURCE}#CR-01` | readers | `git grep -n x -- src` | 2 instances: `src/a.py`, `src/b.py`; target: 0 |
| `{CLASS_SOURCE}#CR-02` | writers | `git grep -n y -- src` | 1 instances: `src/c.py`; target: 0 |
"""


class CardSourceFormTests(unittest.TestCase):
    """A card's Source refs read as `finding_guard` reads them, in every form."""

    def guide(self, source_lines: str) -> str:
        return (
            "# Guide\n\n## Cards\n\n### IMPL-1: one\n\n"
            f"{source_lines}\n**Wave:** 1\n\n#### Scope\n- Files: `src/a.py`\n\n"
            "#### Definition of Done\n- done\n"
        )

    def test_every_written_card_source_form_names_its_refs(self) -> None:
        one, two = f"{CLASS_SOURCE}#CR-01", f"{CLASS_SOURCE}#CR-02"
        for form in (
            f"**Source:** `{one}`, `{two}`",
            f"**Source:** {one}, {two}",
            f"**Source:** `{one}`,\n`{two}`",
            f"**Source:** `{CLASS_SOURCE}#{{CR-01,CR-02}}`",
            f"**Source:** `{one}`, `#CR-02`",
            f"**Source:** `{one}`\n**Source:** `{two}`",
        ):
            with self.subTest(form=form):
                cards = report_preflight._guide_cards(self.guide(form))
                self.assertEqual([(one, two)], [card.sources for card in cards])

    def test_a_wrapped_or_grouped_class_source_cannot_escape_its_card_check(
        self,
    ) -> None:
        for form in (
            f"**Source:** `docs/audits/other.md#CR-09`,\n`{CLASS_SOURCE}#CR-01`",
            f"**Source:** `{CLASS_SOURCE}#{{CR-01,CR-02}}`",
            f"**Source:** {CLASS_SOURCE}#CR-01",
        ):
            with self.subTest(form=form):
                errors = report_preflight.class_card_errors(
                    self.guide(form), {CLASS_SOURCE: CLASS_REPORT}
                )
                self.assertIn(
                    f"IMPL-1: Scope omits src/b.py from {CLASS_SOURCE}#CR-01", errors
                )


class PacketCardSourceFormTests(unittest.TestCase):
    """A protected context packet reads a card's Source as `finding_guard` does."""

    def setUp(self) -> None:
        helper = packet_tests.LosslessContextPacketTests()
        helper.setUp()
        self.addCleanup(helper.tearDown)
        self.helper = helper

    def included(self, card_source: str) -> tuple[str, list[str]]:
        helper = self.helper
        helper.write(
            "docs/impl-guides/guide.md",
            packet_tests.GUIDE.replace(
                "**Source:** `docs/audits/source.md#OP-01`", card_source
            ),
        )
        helper.git("add", "docs/impl-guides/guide.md")
        helper.git("commit", "-qm", "card source form")
        commit = helper.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(helper.root, commit, [helper.request])
        return str(decision["decision"]), sorted(
            selection["ref"]
            for selection in decision.get("coverage", {}).get("included", [])
            if "#OP-" in selection["ref"]
        )

    def test_a_bare_card_source_packets_its_finding(self) -> None:
        self.assertEqual(
            ("packet", ["docs/audits/source.md#OP-01"]),
            self.included("**Source:** docs/audits/source.md#OP-01"),
        )

    def test_a_grouped_card_source_fails_closed_to_a_full_read(self) -> None:
        # The packet's own cross-reference scan refuses a grouped token: the
        # packet degrades to a full read of the originals, never a silent drop.
        self.assertEqual(
            ("full-read", []),
            self.included("**Source:** `docs/audits/source.md#{OP-01}`"),
        )


OLD = "docs/impl-guides/old-impl-guide-20261128-1000.md"
OLD_IMPL = "docs/impl-guides/old-impl-guide-20261128-1000-impl-report-20261128-1100.md"
HEAD = "docs/impl-guides/old-impl-guide-20261128-1000-verify-report-20261128-1200.md"
REPLAN = (
    "docs/impl-guides/old-impl-guide-20261128-1000-verify-report-20261128-1200"
    "-impl-guide-20261128-1300.md"
)


class TargetIVReplanFirstPassTests(redispatch.RedispatchFixture):
    """End to end: a target-IV replan guide's first wave prepares from a bare Source.

    The first pass of a target-IV replan is fed by the verification report the
    guide's Source names, before the guide has any verification of its own:

        wave_driver.py prepare <guide> <N> <base> --execution-budget <request>
            --verification <head> --cards <wave N's cards>

    with the request's `feedback` set to that same `<head>`.
    """

    def replan(self, source: str) -> Path:
        folder = self.root / "docs" / "impl-guides"
        folder.mkdir(parents=True, exist_ok=True)
        (self.root / OLD).write_text(
            "# Old guide\n\n## Cards\n\n### IMPL-1: one\n\n"
            "**Source:** `docs/audits/r.md#CR-01`\n\n#### Scope\n- Files: `src/a.py`\n"
        )
        (self.root / HEAD).write_text(
            f"# Verification report\n\n**Source:** `{OLD}`, `{OLD_IMPL}`, `none`\n\n"
            "## Verification moment\n"
            f"- **Impl guide:** `{OLD}`\n- **Implementation report:** `{OLD_IMPL}`\n"
            "- **Previous verification-chain head:** `none`\n\n"
            "## Card verification\n\n| Card | Status |\n|---|---|\n"
            f"| `{OLD}#IMPL-1` | partial |\n\n"
            "## Findings\n\n| ID | Class | Severity | Card | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|\n"
            f"| IV-01 | regression | med. | `{OLD}#IMPL-1` | broke. Reach: a | fix |\n\n"
            f"## Handoff\n- Source: `{OLD}`, `{OLD_IMPL}`, `none`\n- Scope: `IV-01`\n"
            "- State: verified\n- Evidence: uncommitted\n- Next: none\n"
        )
        body = LAUNCHABLE_GUIDE.replace(
            "**Wave:** ", f"**Source:** {HEAD}#IV-01\n**Wave:** "
        )
        guide = self.root / REPLAN
        guide.write_text(
            f"**Parent cycle:** `cycle.md`\n**Source:** {source}\n\n{body}"
        )
        (self.root / "cycle.md").write_text(f"# Cycle\n\n**First guide:** `{OLD}`\n")
        self.commit()
        return guide

    def prepare(self, guide: Path, **arguments: object) -> dict[str, object]:
        runs = tempfile.TemporaryDirectory()
        self.addCleanup(runs.cleanup)
        return wave_driver.prepare(
            claude_catalogue=self.model_catalogue,
            root=self.root.resolve(),
            guide=guide.resolve(),
            wave=1,
            base=self.git("rev-parse", "HEAD"),
            records_root=Path(runs.name).resolve() / "records",
            run_id="wave1",
            **arguments,  # type: ignore[arg-type]
        )

    def first_wave(self, source: str) -> list[tuple[str, ...]]:
        guide = self.replan(source)
        self.prepare(
            guide,
            execution_budget=self.request(feedback=HEAD),
            verification=HEAD,
            cards=("IMPL-1", "IMPL-2"),
        )
        return [
            (row[0], row[1], row[4], row[6])
            for row in inner_redispatch._rows(self.ledger.read_text())
        ]

    def test_a_bare_source_replan_prepares_its_first_wave(self) -> None:
        self.assertEqual(
            [(REPLAN, HEAD, "planned", "Agent 1,Agent 2")], self.first_wave(HEAD)
        )

    def test_a_backticked_source_replan_prepares_the_same_first_wave(self) -> None:
        self.assertEqual(
            [(REPLAN, HEAD, "planned", "Agent 1,Agent 2")], self.first_wave(f"`{HEAD}`")
        )

    def test_a_bare_source_resolves_the_initial_first_pass_feedback(self) -> None:
        guide = self.replan(HEAD)
        self.assertEqual(
            HEAD,
            wave_driver._initial_target_iv_feedback(
                self.root,
                guide,
                guide.read_text(),
                {"feedback": "initial", "record": "ledger.md"},
            ),
        )

    def test_an_alias_source_resolves_the_physical_first_pass_feedback(self) -> None:
        """A replan Source spelled as `finding_guard open` prints it, files moved.

        `docs/audits/pragmatic-review-report-v149.md#CR-01`: after the artifacts
        moved under `docs/plumbrule/`, the guide's Source still names the folded
        `docs/impl-guides/…` head; the first pass reads and returns the physical one.
        """
        self.replan(HEAD)
        moved = self.root / "docs" / "plumbrule"
        moved.mkdir(parents=True)
        shutil.move(self.root / "docs" / "impl-guides", moved / "impl-guides")
        self.commit()
        guide = self.root / REPLAN.replace("docs/", "docs/plumbrule/", 1)
        self.assertEqual(
            HEAD.replace("docs/", "docs/plumbrule/", 1),
            wave_driver._initial_target_iv_feedback(
                self.root,
                guide,
                guide.read_text(),
                {"feedback": "initial", "record": "ledger.md"},
            ),
        )


class BareSourceReplanResumeTests(unittest.TestCase):
    """`round_close.py resume` follows a target-IV replan whose Source is bare."""

    def setUp(self) -> None:
        helper = round_close_base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root

    def bare(self, paths: dict[str, str]) -> None:
        guide = self.root / paths["g1"]
        guide.write_text(
            guide.read_text().replace(
                f"**Source:** `{paths['v5']}`", f"**Source:** {paths['v5']}", 1
            )
        )
        subprocess.run(
            ["git", "-C", str(self.root), "commit", "-qa", "--amend", "--no-edit"],
            check=True,
        )

    def resume(self, guide: str, verification: str) -> dict[str, object]:
        with patch.object(round_close, "validate_record_bytes", return_value=[]):
            return round_close.resume_machine(
                root=self.root,
                guide=guide,
                verification=verification,
                ledger=self.helper.ledger,
            )[1]

    def test_resume_admits_a_bare_source_replans_first_attempt(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        self.bare(paths)
        result = self.resume(paths["g1"], paths["v5"])
        self.assertEqual(
            ("implement", 5, 6, 6),
            tuple(
                result[key]
                for key in ("phase", "spent_rounds", "round_bound", "next_attempt")
            ),
        )

    def test_a_bare_source_replan_still_retires_its_predecessor_head(self) -> None:
        paths = build_replan_history(self.helper)
        self.bare(paths)
        with self.assertRaisesRegex(
            round_close.RoundCloseError, "already starts the replan guide"
        ):
            self.resume(paths["g0"], paths["v5"])

    def test_progress_reads_the_same_bare_source(self) -> None:
        paths = build_replan_history(self.helper)
        self.bare(paths)
        self.assertEqual(
            [paths["v5"]],
            [
                entry
                for named in round_close._source_tuples(
                    (self.root / paths["g1"]).read_text()
                )
                for entry in named[:1]
            ][:1],
        )


if __name__ == "__main__":
    unittest.main()
