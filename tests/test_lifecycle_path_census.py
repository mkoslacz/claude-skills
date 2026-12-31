"""The lifecycle path owner and its remaining raw sink sites."""

from __future__ import annotations

import ast
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
OWNER = "tools/lifecycle_paths.py"
OWNER_SINKS = ("blob_at", "history", "read_artifact")

NOT_LIFECYCLE: dict[str, str] = {
    "tools/codex_native.py:admit_workspace": "Reads the execution-budget ledger that admits a writer workspace.",
    "tools/critical_paths.py:check": "Reads the repository's critical-path record, a repository description outside every lifecycle role that the dispatcher classifies documentation.",
    "tools/gate_depth.py:test_reach": "Reads discovered Python test sources to derive import reach; never a lifecycle artifact.",
    "tools/cycle_fold.py:inline_cards": "Follows the older names of product files Git printed for an inline repair, whose bound refuses every lifecycle artifact.",
    "tools/cycle_fold.py:read": "Lists the tracked names under both roots and the cycle-state folders in one call; every name then becomes a folded identity.",
    "tools/global_gate_resumption.py:_check_kept_verdicts": "Checks the declared quality-gate source file at its named commit.",
    "tools/guardian_host.py:_host": "Combines the guardian's tmux session stamp and runtime address for a live pane binding.",
    "tools/implementation_authorship.py:_identity_contract": "Reads the toolkit runtime contract by its pinned source path.",
    "tools/implementation_authorship.py:resolve_route": "Builds a model-and-effort route label, not a Git object name.",
    "tools/inner_redispatch.py:batch_repair_cycle": "Reads the committed execution ledger that holds the reservations.",
    "tools/inner_redispatch.py:_commit_reservation": "Reads the mutable execution-budget ledger being reserved.",
    "tools/inner_redispatch.py:_reservation_row": "Reads the execution-budget ledger at the original reservation commit to bind the launch.",
    "tools/inner_redispatch.py:admit": "Reads the committed and indexed execution record for this dispatch.",
    "tools/inner_redispatch.py:amend": "Reads and updates the execution-budget ledger for the pending attempt.",
    "tools/inner_redispatch.py:reserved_at": "Reads the reservation rows from the execution-budget ledger.",
    "tools/inner_redispatch.py:validate_hunt_brief": "Checks prior evidence paths named by a hunt brief before dispatch.",
    "tools/pr_export.py:_blob": "Reads a changed path exactly as git diff printed it at the source commit; a Git-printed physical name, never a folded identity.",
    "tools/pr_export.py:_schema_files_at": "Lists committed SQL schemas for change-summary column-type context, not lifecycle artifacts.",
    "tools/pr_export.py:_tree_entry": "Reads tree metadata for a changed path while preparing a source export.",
    "tools/protected_workspace.py:_dependency_overlays": "Checks whether a proposed dependency overlay is tracked in the target tree.",
    "tools/reader_adjudications.py:historical_adjudication_subject": "Reads the declared reader source file for a historical attestation.",
    "tools/reader_adjudications.py:validate_historical_attestation": "Checks the declared reader source file for an attestation digest.",
    "tools/reader_dependencies.py:_reader_repairs_at": "Checks whether the declared reader source file was tracked at its proof commit.",
    "tools/repair_scope.py:_lines": "Reads a product file an inline repair changed, whose bound refuses every lifecycle artifact.",
    "tools/repair_scope.py:read": "Names product files Git printed for an inline repair or found by a search that excludes every lifecycle folder.",
    "tools/report_kit.py:generate": "Writes the kit's own evidence file, outside the lifecycle artifact roots.",
    "tools/version_comparison.py:declared": "Asks whether a commit holds the comparison declaration, a repository setting outside every lifecycle role.",
    "tools/wave_driver.py:standing_judge": "Reads the toolkit's runtime contract by its pinned source path.",
    "tools/round_evidence.py:_arm_unread_tracking": "Reads one byte of a path Git printed, to see whether access times move here.",
    "tools/second_model.py:switched_off": "Looks for the owner's switch file, never a lifecycle artifact.",
    "tools/second_model.py:_goal": "Reads the Goal document at the physical path launch-outcome resolved.",
    "tools/report_kit.py:sign": "Reads the kit's own launch inputs, outside the lifecycle artifact roots.",
    "tools/report_kit.py:signed": "Reads the kit's own launch inputs, outside the lifecycle artifact roots.",
    "tools/review_evidence.py:_blob": "Reads a submodule gitlink payload while building review-evidence identity data.",
    "tools/review_evidence.py:_tree_entries": "Lists a committed tree to inventory review-evidence inputs.",
    "tools/review_facts.py:_text": "Reads a tracked source file for the review facts packet, never a lifecycle artifact.",
    "tools/plan_facts.py:_read_file": "Reads the operator-named source report and its cited working-tree files by their given paths; it resolves no lifecycle identity and reads no Git object.",
    "tools/round_close.py:_appended_registers": "Reads the cycle-state register and its pending index version.",
    "tools/round_close.py:_continued_initial_attempt": "Reads the execution-budget ledger; report artifacts use the lifecycle path owner.",
    "tools/round_close.py:_head_texts": "One cat-file --batch read of the names ls-tree printed at HEAD; Git-printed physical names (the guide's named batch residual).",
    "tools/round_close.py:_suspended": "Snapshots cycle-state register bytes during writer integration.",
    "tools/round_evidence.py:_all_plan_ownership": "Builds a wave-and-agent lookup key, not a Git object name.",
    "tools/round_evidence.py:_capture_unadmitted": "Builds an agent-evidence lookup key from a decision reference.",
    "tools/round_evidence.py:integration_gate": "Lists the integration-gate declaration file before reading its blob.",
    "tools/round_evidence.py:writer_cards": "Builds a wave-and-agent lookup key, not a Git object name.",
    "tools/round_evidence.py:tree": "Lists a commit tree for writer-provenance inventory.",
    "tools/round_evidence.py:unadmitted_writer_acts": "Lists operator decision registers, which are not lifecycle report artifacts.",
    "tools/tier_honouring.py:_launch_call": "Reads a launch-call declaration beside its workflow input.",
    "tools/tier_honouring.py:_launch_input": "Reads a runtime launch input beside its tier declaration.",
    "tools/wave_driver.py:_attempt_earlier_runs": "Reads prior launch-input records while checking a redispatch.",
    "tools/wave_driver.py:_attempt_writers": "Builds a run-and-owner lookup key, not a Git object name.",
    "tools/wave_driver.py:_initial_target_iv_feedback": "Reads the execution-budget ledger; feedback reports use the lifecycle path owner.",
    "tools/wave_driver.py:_operator_pair": "Reads the installed toolkit runtime contract, not a target artifact.",
    "tools/wave_driver.py:_pair_rungs": "Reads the installed toolkit runtime contract, not a target artifact.",
    "tools/wave_driver.py:publish": "Reads its launch directory's own inputs; each committed report is read through the lifecycle path owner.",
    "tools/wave_driver.py:_repair_spent": "Reads the prior run's launch-call JSON for its execution budget; the guide uses the lifecycle path owner.",
    "tools/wave_driver.py:_tree_bytes": "Measures blob sizes in a commit tree to estimate checkout storage.",
    "tools/wave_driver.py:_unspent_reservation": "Reads the execution-budget reservation record.",
    "tools/wave_driver.py:_worker_redispatch_arguments": "Reads the prior run’s launch-call JSON to preserve its execution budget and route.",
    "tools/wave_driver.py:close_round": "Builds an owner-run-and-agent lookup key, not a Git object name.",
    "tools/wave_driver.py:prepare": "Reads the installed toolkit runtime contract, not a target artifact.",
    "tools/wave_driver.py:resume_run": "Reads the prepared run's launch input and the execution ledger.",
    "tools/wave_driver.py:retain_workflow_records": "Reads launch-call JSON from the prepared workflow directory.",
    "tools/wave_driver.py:validate_worker_recovery": "Checks the launch calls, tier declaration and blocked close JSON in the prior run directory.",
    "tools/worker_terminal_record.py:_commit_tree": "Lists a writer commit tree to compare changed-path inventories.",
    "tools/worker_terminal_record.py:_regular_blob": "Checks tree metadata for a repository file used by a worker receipt.",
    "tools/worker_terminal_record.py:validate_harness_constraint": "Reads the target-owned harness instruction carrier, not a lifecycle report.",
    "tools/workflow_codex.py:_retained_route": "Reads launch-call JSON beside the prepared workflow specification.",
    "tools/workflow_codex.py:run_wave": "Reads the launch-input JSON beside the prepared run, not a lifecycle artifact.",
}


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


def _object_name(node: ast.AST) -> bool:
    if not isinstance(node, ast.JoinedStr):
        return False
    values = node.values
    if (
        len(values) == 3
        and isinstance(values[0], ast.FormattedValue)
        and isinstance(values[1], ast.Constant)
        and values[1].value == ":"
        and isinstance(values[2], ast.FormattedValue)
    ):
        return True
    return (
        len(values) == 2
        and isinstance(values[0], ast.Constant)
        and values[0].value in ("HEAD:", ":")
        and isinstance(values[1], ast.FormattedValue)
    )


def _root_join(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.BinOp)
        and isinstance(node.op, ast.Div)
        and not isinstance(node.right, ast.Constant)
    )


def _census_site(node: ast.AST) -> bool:
    if _object_name(node):
        return True
    if isinstance(node, ast.Constant) and node.value in ("--follow", "ls-tree"):
        return True
    if not isinstance(node, ast.Call):
        return False
    if (
        isinstance(node.func, ast.Attribute)
        and node.func.attr in ("read_text", "read_bytes", "open")
        and _root_join(node.func.value)
    ):
        return True
    return (
        isinstance(node.func, ast.Name)
        and node.func.id == "open"
        and bool(node.args)
        and _root_join(node.args[0])
    )


def _raw_sites(root: Path) -> list[tuple[str, int, str]]:
    sites: list[tuple[str, int, str]] = []
    for path in sorted((root / "tools").glob("*.py")):
        relative = path.relative_to(root).as_posix()
        if relative == OWNER:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        function_names = _function_names(tree)
        for node in ast.walk(tree):
            if _census_site(node):
                function = function_names.get(id(node), "<module>")
                sites.append((relative, node.lineno, f"{relative}:{function}"))
    return sites


def _owner_is_typed(root: Path) -> bool:
    path = root / OWNER
    if not path.is_file():
        return False
    tree = ast.parse(path.read_text(encoding="utf-8"))
    annotations = {
        function.name: [
            ast.unparse(argument.annotation)
            for argument in function.args.args
            if argument.arg == "path" and argument.annotation is not None
        ]
        for function in ast.walk(tree)
        if isinstance(function, ast.FunctionDef)
    }
    return all(annotations.get(name) == ["PhysicalPath"] for name in OWNER_SINKS)


def lifecycle_sink_census(root: Path) -> list[str]:
    """Return unclassified raw sites and any untyped lifecycle owner sinks."""
    table = NOT_LIFECYCLE
    raw_sites = _raw_sites(root)
    live_keys = {key for _path, _line, key in raw_sites}
    stale = sorted(set(table) - live_keys)
    if stale:
        raise ValueError("stale NOT_LIFECYCLE key: " + stale[0])

    found = {
        (path, line)
        for path, line, key in raw_sites
        if not isinstance(table.get(key), str) or not table[key].strip()
    }

    if not _owner_is_typed(root):
        found.add((OWNER, None))
    return [
        path if line is None else f"{path}:{line}"
        for path, line in sorted(found, key=lambda site: (site[0], site[1] or 0))
    ]


def _write(root: Path, relative: str, source: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")


def _typed_owner(root: Path) -> None:
    _write(
        root,
        OWNER,
        "from typing import NewType\n"
        'PhysicalPath = NewType("PhysicalPath", str)\n'
        "def blob_at(root, commit, path: PhysicalPath):\n    return b''\n"
        "def history(root, head, path: PhysicalPath):\n    return []\n"
        "def read_artifact(root, path: PhysicalPath):\n    return ''\n",
    )


class LifecycleSinkCensusTests(unittest.TestCase):
    def test_whole_tree_has_no_untyped_or_unclassified_lifecycle_sink(self) -> None:
        self.assertEqual(lifecycle_sink_census(ROOT), [])

    def test_finds_dynamic_literal_and_module_level_object_names(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _typed_owner(root)
            _write(
                root,
                "tools/a.py",
                "\n".join(
                    (
                        'OBJECT = f"{rev}:{path}"',
                        "",
                        "def dynamic(rev, path):",
                        '    return f"{rev}:{path}"',
                        "",
                        "def head(path):",
                        '    return f"HEAD:{path}"',
                        "",
                        "def index(path):",
                        '    return f":{path}"',
                        "",
                        "def verifier(nonce):",
                        '    return f"verifier:{nonce}"',
                        "",
                        "def digest(value):",
                        '    return f"sha256:{value}"',
                        "",
                    )
                ),
            )
            with mock.patch.dict(NOT_LIFECYCLE, {}, clear=True):
                self.assertEqual(
                    lifecycle_sink_census(root),
                    ["tools/a.py:1", "tools/a.py:4", "tools/a.py:7", "tools/a.py:10"],
                )
            with mock.patch.dict(
                NOT_LIFECYCLE,
                {"tools/a.py:<module>": "module-level metadata fixture"},
                clear=True,
            ):
                self.assertEqual(
                    lifecycle_sink_census(root),
                    ["tools/a.py:4", "tools/a.py:7", "tools/a.py:10"],
                )

    def test_finds_git_argv_and_root_join_reads(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _typed_owner(root)
            _write(
                root,
                "tools/a.py",
                "\n".join(
                    (
                        "def arguments():",
                        '    return ["--follow", "ls-tree"]',
                        "",
                        "def text(root, path):",
                        "    return (root / path).read_text()",
                        "",
                        "def fixed(root):",
                        '    return (root / "fixed.txt").read_text()',
                        "",
                        "def data(root, path):",
                        "    return (root / path).read_bytes()",
                        "",
                        "def builtin(root, path):",
                        "    return open(root / path)",
                        "",
                        "def method(root, path):",
                        "    return (root / path).open()",
                        "",
                    )
                ),
            )
            with mock.patch.dict(NOT_LIFECYCLE, {}, clear=True):
                self.assertEqual(
                    lifecycle_sink_census(root),
                    [
                        "tools/a.py:2",
                        "tools/a.py:5",
                        "tools/a.py:11",
                        "tools/a.py:14",
                        "tools/a.py:17",
                    ],
                )

    def test_planted_sibling_git_show_site_is_returned(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _typed_owner(root)
            _write(
                root,
                "tools/_planted.py",
                'def read_blob(commit, path):\n    return f"{commit}:{path}"\n',
            )
            with mock.patch.dict(NOT_LIFECYCLE, {}, clear=True):
                self.assertEqual(lifecycle_sink_census(root), ["tools/_planted.py:2"])

    def test_reads_the_table_at_call_time_and_blank_reasons_exempt_nothing(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _typed_owner(root)
            _write(
                root, "tools/a.py", 'def f(rev, path):\n    return f"{rev}:{path}"\n'
            )
            with mock.patch.dict(
                NOT_LIFECYCLE, {"tools/a.py:f": "test reason"}, clear=True
            ):
                self.assertEqual(lifecycle_sink_census(root), [])
                NOT_LIFECYCLE["tools/a.py:f"] = "  "
                self.assertEqual(lifecycle_sink_census(root), ["tools/a.py:2"])

    def test_maps_nested_sites_to_the_outermost_function(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _typed_owner(root)
            _write(
                root,
                "tools/a.py",
                'def outer():\n    def inner(rev, path):\n        return f"{rev}:{path}"\n',
            )
            with mock.patch.dict(
                NOT_LIFECYCLE,
                {"tools/a.py:outer": "nested helper is a test"},
                clear=True,
            ):
                self.assertEqual(lifecycle_sink_census(root), [])

    def test_refuses_a_stale_table_key(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(root, "tools/a.py", "def f():\n    return None\n")
            with (
                mock.patch.dict(
                    NOT_LIFECYCLE, {"tools/a.py:f": "stale reason"}, clear=True
                ),
                self.assertRaisesRegex(
                    ValueError, "stale NOT_LIFECYCLE key: tools/a.py:f"
                ),
            ):
                lifecycle_sink_census(root)

    def test_untyped_owner_sink_returns_the_owner(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _write(
                root,
                OWNER,
                "from typing import NewType\n"
                'PhysicalPath = NewType("PhysicalPath", str)\n'
                "def blob_at(root, commit, path: str):\n    return b''\n"
                "def history(root, head, path: PhysicalPath):\n    return []\n"
                "def read_artifact(root, path: PhysicalPath):\n    return ''\n",
            )
            with mock.patch.dict(NOT_LIFECYCLE, {}, clear=True):
                self.assertEqual(lifecycle_sink_census(root), [OWNER])


if __name__ == "__main__":
    unittest.main()
