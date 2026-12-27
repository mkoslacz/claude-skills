"""Census the remaining attempt-identity sites outside the shared owner."""

from __future__ import annotations

import ast
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
OWNER = "tools/attempt_identity.py"
IDENTITY_WORDS = (
    "attempt",
    "dispatch",
    "cycle_identit",
    "reservation",
    "reserved",
    "successor",
    "superseded",
)
READING_NAMES: dict[str, tuple[str, ...]] = {
    "tools/report_kit.py": ("generate",),
    "tools/round_evidence.py": ("repair_preflight",),
    "tools/inner_redispatch.py": ("_feedback_source", "admit", "amend"),
    "tools/report_preflight.py": ("chain_head_errors",),
    "tools/wave_driver.py": ("evidence_only_admission", "_combined_round_cards"),
}
OWNER_EXCLUSIONS: dict[str, tuple[str, ...] | int] = {
    "tools/attempt_identity.py": 0,
    "tools/lifecycle_gate_dispatch.py": 0,
    "tools/codex_thread.py": ("protected_dispatch_prompt",),
    "tools/protected_runtime_record.py": ("_dispatch_binding_errors",),
    "tools/wave_driver.py": ("publish_bound_dispatch", "publish_agy_dispatch"),
    "references/scratch_workspace.py": ("allocation_attempted",),
}

CLASSIFIED: dict[str, str] = {
    "references/finding_guard.py:_parse_attempted_card_subset": (
        "Parses the report's attempted-card declaration for the reference guard; "
        "the tools owner consumes this lower-layer parser."
    ),
    "references/finding_guard.py:_attempted_card_set_errors": (
        "Validates the attempted-card field against report rows and scope; the "
        "reference guard remains below the tools owner."
    ),
    "references/finding_guard.py:effective_attempted_cards": (
        "Reads the effective report-card set used by attempt consumers; the "
        "reference guard cannot import the tools owner."
    ),
    "references/finding_guard.py:_attempted_subset_errors": (
        "Checks authored-report attempted-card scope inside the reference guard; "
        "it is a validation input to the owner-facing readers."
    ),
    "references/review-cycle-phase-contract.py:begin_implementation_attempt": (
        "Applies the phase oracle's round and card admission before an "
        "implementation attempt starts."
    ),
    "references/review-cycle-phase-contract.py:admit_package_attempt": (
        "Admits a package's first attempt by its cards and spent rounds."
    ),
    "references/review-cycle-phase-contract.py:_require_attempt_selection": (
        "Compares one attempt's exact cards with the selection it owes."
    ),
    "tools/launch_preconditions.py:is_terminal_dispatch": (
        "Reads the capability of a retained terminal launch, not an attempt."
    ),
    "tools/cycle_fold.py:attempt_scope": "Checks the scope of one wave or of the whole attempt.",
    "tools/cycle_fold.py:attempt_selection": "Projects selectable cards from cycle state.",
    "tools/cycle_fold.py:attempt_admission": (
        "Checks launch scope and cost from cycle state before a dispatch is declared."
    ),
    "tools/codex_wave.py:_require_reservation": (
        "Checks that this wave starts from its already committed budget "
        "reservation and matching brief base."
    ),
    "tools/inner_redispatch.py:_calls_carry_dispatch": (
        "Checks whether a Workflow calls record carries the requested "
        "execution_budget.dispatch label."
    ),
    "tools/inner_redispatch.py:_commit_reservation": (
        "Commits the previously formed reservation record through the checked "
        "lifecycle dispatcher."
    ),
    "tools/inner_redispatch.py:_refused_prepare_evidence": (
        "Finds retained Workflow call evidence carrying a dispatch label so a "
        "refused prepare can identify the existing run."
    ),
    "tools/round_close.py:attempt_measurement_corrections": (
        "Reads the report's measurement-repair supplement and validates its "
        "correction inputs."
    ),
    "tools/round_close.py:_superseded_paragraphs": (
        "Extracts paragraphs from the visible Superseded report section."
    ),
    "tools/round_close.py:superseded_report": (
        "Parses a declared superseded report path; same-attempt validation is "
        "delegated to _same_attempt."
    ),
    "tools/round_close.py:_declared_successors": (
        "Enumerates reports declaring this path as superseded; it does not "
        "decide whether their contents are the same attempt."
    ),
    "tools/round_close.py:attempt_lineage": (
        "Walks validated supersession links nearest-first and delegates attempt "
        "comparison to _same_attempt."
    ),
    "tools/round_close.py:committed_successor": (
        "Finds a committed report that names this exact report path as superseded."
    ),
    "tools/round_close.py:_refuse_verification_successor": (
        "Refuses a verification head the chain reader shows another verification "
        "following, not an implementation attempt."
    ),
    "tools/round_close.py:_attempt_successors": (
        "Builds report-supersession edges and delegates each same-attempt "
        "comparison to _same_attempt."
    ),
    "tools/round_close.py:_named_attempts": (
        "Extracts implementation-report references from Source and report "
        "fields; the minute-stamped paths identify artifacts."
    ),
    "tools/round_evidence.py:_attempt_refs": (
        "Builds the phase oracle's selected guide-card refs using the guide's spelling."
    ),
    "tools/round_evidence.py:_oracle_dispatch_reading": (
        "Reads resume_machine's phase-oracle admission for a proposed dispatch."
    ),
    "tools/round_evidence.py:oracle_attempt_errors": (
        "Checks a declared card set against the phase oracle's admission and "
        "returns its refusal details."
    ),
    "tools/round_evidence.py:prepare_attempt_cards": (
        "Filters the plan's wave by the fold's writer scope and checks its admission."
    ),
    "tools/wave_driver.py:writer_dispatch": (
        "Serializes the writer call's base, brief, test scope and optional "
        "decisions input; dispatch names launch metadata."
    ),
    "tools/wave_driver.py:_launch_attempt": (
        "Numbers a matching Workflow task or reattachment within a transcript; "
        "this is a launch ordinal."
    ),
    "tools/wave_driver.py:evidence_only_admission": (
        "Reads the previously declared attempt_context launch-admitted flag for "
        "an evidence-only repair."
    ),
    "tools/wave_driver.py:_attempt_writers": (
        "Builds writer-delivery results from earlier wave collections keyed by "
        "Workflow run IDs."
    ),
    "tools/wave_driver.py:retain_workflow_records": (
        "Its nested current_attempt, attempts_at and unique_attempts helpers "
        "count Workflow launch records for the generated prompt."
    ),
}

NOT_ROUTED: dict[str, str] = {}

#: The attempt record's keys only the owner reads (v166 `CR-05`): a function that
#: names `attempt_identity` and still subscripts or `.get`s one is unrouted.
RECORD_KEYS = frozenset({"cards", "wave", "attempt_context", "feedback", "dispatch"})
CLASS_HISTORY_SEEDS = (
    {
        "commit": "e7db19a52a66522e6f2baef7fec4e94311e8c781",
        "paths": ("tools/report_kit.py",),
        "sites": ("tools/report_kit.py:337",),
    },
    {
        "commit": "9c90028983151bfe82bc9425d0b3796473add058",
        "paths": (
            "tools/inner_redispatch.py",
            "tools/report_kit.py",
            "tools/wave_driver.py",
        ),
        "sites": (
            "tools/inner_redispatch.py:939",
            "tools/inner_redispatch.py:1384",
            "tools/inner_redispatch.py:1874",
            "tools/report_kit.py:337",
            "tools/wave_driver.py:572",
            "tools/wave_driver.py:6254",
            "tools/wave_driver.py:6318",
            "tools/wave_driver.py:6473",
        ),
    },
)


def _function_names(tree: ast.AST) -> dict[int, str]:
    names: dict[int, str] = {}
    functions = [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    for function in reversed(functions):
        for node in ast.walk(function):
            names[id(node)] = function.name
    return names


def _matches_name(name: str, relative: str) -> bool:
    return any(word in name for word in IDENTITY_WORDS) or name in READING_NAMES.get(
        relative, ()
    )


def _parent_nodes(tree: ast.AST) -> dict[int, ast.AST]:
    return {
        id(child): parent
        for parent in ast.walk(tree)
        for child in ast.iter_child_nodes(parent)
    }


def _is_module_level(node: ast.AST, parents: dict[int, ast.AST]) -> bool:
    parent = parents.get(id(node))
    while parent is not None:
        if isinstance(
            parent,
            (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef),
        ):
            return False
        parent = parents.get(id(parent))
    return True


def _module_site(node: ast.AST, relative: str) -> bool:
    if isinstance(node, ast.Assign):
        targets = node.targets
        value = node.value
    elif isinstance(node, ast.AnnAssign):
        targets = [node.target]
        value = node.value
    elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
        return any(
            _matches_name(
                child.id if isinstance(child, ast.Name) else child.attr, relative
            )
            for child in ast.walk(node.value.func)
            if isinstance(child, (ast.Name, ast.Attribute))
        )
    else:
        return False
    if value is None or not isinstance(
        value, (ast.Call, ast.Compare, ast.BinOp, ast.IfExp)
    ):
        return False
    return any(
        isinstance(child, ast.Name)
        and isinstance(child.ctx, ast.Store)
        and _matches_name(child.id, relative)
        for target in targets
        for child in ast.walk(target)
    )


def _excluded(relative: str, function: str) -> bool:
    names = OWNER_EXCLUSIONS.get(relative)
    return names == 0 or (names is not None and function in names)


def _source_paths(root: Path) -> list[Path]:
    return sorted([*root.glob("tools/*.py"), *root.glob("references/*.py")])


def _raw_sites(root: Path) -> list[tuple[str, int, str]]:
    sites: list[tuple[str, int, str]] = []
    for path in _source_paths(root):
        relative = path.relative_to(root).as_posix()
        if relative == OWNER:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        function_names = _function_names(tree)
        parents = _parent_nodes(tree)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not _matches_name(node.name, relative) or _excluded(
                    relative, node.name
                ):
                    continue
                function = function_names.get(id(node), "<module>")
                sites.append((relative, node.lineno, f"{relative}:{function}"))
            elif _is_module_level(node, parents) and _module_site(node, relative):
                sites.append((relative, node.lineno, f"{relative}:<module>"))
    return sites


def _raw_record_read(node: ast.AST) -> bool:
    """A subscript or `.get` of one of `RECORD_KEYS` by its constant name."""

    return (
        isinstance(node, ast.Subscript)
        and isinstance(node.slice, ast.Constant)
        and node.slice.value in RECORD_KEYS
    ) or (
        isinstance(node, ast.Call)
        and getattr(node.func, "attr", "") == "get"
        and bool(node.args)
        and isinstance(node.args[0], ast.Constant)
        and node.args[0].value in RECORD_KEYS
    )


def _unrouted_sites(root: Path) -> set[tuple[str, int]]:
    """Each outermost function naming the owner that still reads a record key raw."""

    sites: set[tuple[str, int]] = set()
    for path in _source_paths(root):
        relative = path.relative_to(root).as_posix()
        if relative == OWNER:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        function_names = _function_names(tree)
        for node in ast.walk(tree):
            if (
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and function_names.get(id(node)) == node.name
                and any(
                    isinstance(child, ast.Name) and child.id == "attempt_identity"
                    for child in ast.walk(node)
                )
                and any(_raw_record_read(child) for child in ast.walk(node))
            ):
                sites.add((relative, node.lineno))
    return sites


def class_history_sites(root: Path) -> list[str]:
    """The unrouted owner-naming functions, as `path:line`."""

    return [f"{path}:{line}" for path, line in sorted(_unrouted_sites(root))]


def _owner_sites(root: Path) -> tuple[set[str], set[tuple[str, int]]]:
    """Functions and module sites routed through the owner, never an unrouted one."""

    unrouted = _unrouted_sites(root)
    functions: set[str] = set()
    modules: set[tuple[str, int]] = set()
    for path in _source_paths(root):
        relative = path.relative_to(root).as_posix()
        if relative == OWNER:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        function_names = _function_names(tree)
        parents = _parent_nodes(tree)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if function_names.get(id(node)) != node.name:
                    continue
                if (relative, node.lineno) not in unrouted and any(
                    isinstance(child, ast.Name) and child.id == "attempt_identity"
                    for child in ast.walk(node)
                ):
                    functions.add(f"{relative}:{node.name}")
            elif _is_module_level(node, parents) and _module_site(node, relative):
                if any(
                    isinstance(child, ast.Name) and child.id == "attempt_identity"
                    for child in ast.walk(node)
                ):
                    modules.add((relative, node.lineno))
    return functions, modules


def attempt_identity_census(root: Path) -> list[str]:
    """Return candidate sites without an owner call or recorded disposition."""
    raw_sites = _raw_sites(root)
    owner_functions, owner_modules = _owner_sites(root)
    outside_keys = {
        key
        for path, line, key in raw_sites
        if key not in owner_functions and (path, line) not in owner_modules
    }
    overlap = sorted(set(CLASSIFIED) & set(NOT_ROUTED))
    if overlap:
        raise ValueError("duplicate attempt-identity disposition: " + overlap[0])
    for name, table in (("CLASSIFIED", CLASSIFIED), ("NOT_ROUTED", NOT_ROUTED)):
        stale = sorted(set(table) - outside_keys)
        if stale:
            raise ValueError(f"stale {name} key: {stale[0]}")

    found = {
        (path, line)
        for path, line, key in raw_sites
        if key not in owner_functions
        and (path, line) not in owner_modules
        and not (isinstance(CLASSIFIED.get(key), str) and CLASSIFIED[key].strip())
        and not (isinstance(NOT_ROUTED.get(key), str) and NOT_ROUTED[key].strip())
    } | _unrouted_sites(root)
    return [f"{path}:{line}" for path, line in sorted(found)]


def _write(root: Path, relative: str, source: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")


class AttemptIdentityCensusTests(unittest.TestCase):
    def test_whole_tree_has_no_unaccounted_attempt_identity_site(self) -> None:
        self.assertEqual(attempt_identity_census(ROOT), [])

    def test_classifies_owner_site_and_returns_only_the_bare_site(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(
                root,
                "tools/a.py",
                "\n".join(
                    (
                        "def owner_attempt(left, right):",
                        "    return attempt_identity.same_attempt(left, right)",
                        "",
                        "def classified_attempt():",
                        "    return False",
                        "",
                        "def bare_attempt(left, right):",
                        "    return left == right",
                    )
                ),
            )
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                CLASSIFIED["tools/a.py:classified_attempt"] = (
                    "Uses an explicit test reason."
                )
                self.assertEqual(attempt_identity_census(root), ["tools/a.py:7"])

    def test_finds_a_planted_unclassified_function(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(
                root,
                "tools/a.py",
                "def same_attempt_planted(a, b): return a == b\n",
            )
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                self.assertEqual(attempt_identity_census(root), ["tools/a.py:1"])

    def test_owner_call_is_not_returned_for_the_planted_function(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(
                root,
                "tools/a.py",
                "def same_attempt_planted(a, b): "
                "return attempt_identity.same_attempt(a, b)\n",
            )
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                self.assertEqual(attempt_identity_census(root), [])

    def test_nested_site_maps_to_its_outermost_function(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(
                root,
                "tools/a.py",
                "def outer():\n"
                "    def same_attempt_planted(a, b):\n"
                "        return a == b\n",
            )
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                self.assertEqual(
                    _raw_sites(root), [("tools/a.py", 2, "tools/a.py:outer")]
                )
                self.assertEqual(attempt_identity_census(root), ["tools/a.py:2"])

    def test_finds_a_module_level_identity_site(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(root, "tools/a.py", "same_attempt = left == right\n")
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                self.assertEqual(
                    _raw_sites(root), [("tools/a.py", 1, "tools/a.py:<module>")]
                )
                self.assertEqual(attempt_identity_census(root), ["tools/a.py:1"])

    def test_a_docstring_mention_does_not_count_as_an_owner_call(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(
                root,
                "tools/a.py",
                "def same_attempt_planted(a, b):\n"
                '    "attempt_identity.same_report_revision"\n'
                "    return a == b\n",
            )
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                self.assertEqual(attempt_identity_census(root), ["tools/a.py:1"])

    def test_blank_reason_does_not_exempt_a_site(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(root, "tools/a.py", "def blank_attempt(): return False\n")
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                CLASSIFIED["tools/a.py:blank_attempt"] = "  "
                self.assertEqual(attempt_identity_census(root), ["tools/a.py:1"])

    def test_stale_classification_names_the_deleted_function(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                CLASSIFIED["tools/a.py:deleted_attempt"] = "An obsolete reason."
                with self.assertRaises(ValueError) as raised:
                    attempt_identity_census(root)
                self.assertEqual(
                    str(raised.exception),
                    "stale CLASSIFIED key: tools/a.py:deleted_attempt",
                )

    def test_a_function_naming_the_owner_that_reads_a_record_key_is_unrouted(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(
                root,
                "tools/wave_driver.py",
                "def planted_same_wave(other, declared, wave):\n"
                "    return attempt_identity.same_dispatch(other, declared) "
                "and other['wave'] == wave\n\n"
                "def routed_same_wave(other, declared, wave):\n"
                "    return attempt_identity.same_dispatch(other, declared) and "
                "attempt_identity.record_value(other, 'wave') == wave\n",
            )
            with (
                mock.patch.dict(CLASSIFIED, {}, clear=True),
                mock.patch.dict(NOT_ROUTED, {}, clear=True),
            ):
                self.assertEqual(
                    (["tools/wave_driver.py:1"], ["tools/wave_driver.py:1"]),
                    (attempt_identity_census(root), class_history_sites(root)),
                )

    def test_the_once_open_wave_driver_sites_call_the_owner(self) -> None:
        owner_functions, _modules = _owner_sites(ROOT)
        self.assertEqual(NOT_ROUTED, {})
        self.assertEqual(
            sorted(
                key
                for key in (
                    "tools/wave_driver.py:_unspent_reservation",
                    "tools/wave_driver.py:_attempt_earlier_runs",
                    "tools/wave_driver.py:_combined_round_cards",
                )
                if key in owner_functions and key not in CLASSIFIED
            ),
            [
                "tools/wave_driver.py:_attempt_earlier_runs",
                "tools/wave_driver.py:_combined_round_cards",
                "tools/wave_driver.py:_unspent_reservation",
            ],
        )


if __name__ == "__main__":
    unittest.main()
