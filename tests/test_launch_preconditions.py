from __future__ import annotations

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import tools.launch_preconditions as launch_preconditions
from tools.launch_preconditions import (
    head_sha,
    is_ancestor,
    is_clean,
    main,
    overlapping_paths,
    ownership_errors,
    ownership_union,
    parse_ownership,
    resolve_head,
    resolves_to_commit,
)

ROOT = Path(__file__).resolve().parents[1]
TOOL_PATH = ROOT / "tools" / "launch_preconditions.py"


class ModuleContractTests(unittest.TestCase):
    def test_docstring_scopes_pre_dispatch_to_existing_workspaces(self) -> None:
        doc = " ".join((launch_preconditions.__doc__ or "").split())
        self.assertIn("existing shared/sequential workspace", doc)
        self.assertIn("Isolated agent workspaces do not exist before launch", doc)
        self.assertIn("copied post-launch HEAD/recovery block", doc)
        self.assertNotIn("every agent's workspace already sits", doc)


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"git {args} failed: {result.stderr}"
    return result


def _init_repo(repo: Path) -> None:
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "probe@example.com")
    _git(repo, "config", "user.name", "Probe")
    _git(repo, "config", "commit.gpgsign", "false")


def _commit(repo: Path, filename: str, content: str) -> str:
    (repo / filename).write_text(content, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", f"add {filename}")
    return head_sha(repo)


class OverlappingPathsTests(unittest.TestCase):
    """No literal count, no hardcoded agent name — the offending set is derived
    from whatever ownership dict the caller supplies."""

    def test_disjoint_ownership_finds_no_overlap(self) -> None:
        ownership = {"A": ["a.py", "b.py"], "B": ["c.py"], "C": []}
        self.assertEqual(overlapping_paths(ownership), {})

    def test_a_shared_path_is_reported_with_every_claiming_agent(self) -> None:
        ownership = {"A": ["shared.py", "a.py"], "B": ["shared.py"]}
        self.assertEqual(overlapping_paths(ownership), {"shared.py": ["A", "B"]})

    def test_a_path_claimed_by_three_agents_names_all_three(self) -> None:
        ownership = {"A": ["x"], "B": ["x"], "C": ["x", "y"]}
        self.assertEqual(overlapping_paths(ownership), {"x": ["A", "B", "C"]})

    def test_dropping_one_owner_from_a_shared_path_clears_the_overlap(self) -> None:
        """Non-vacuity: the overlap must actually track which agents claim a path,
        not just whether the path appears more than once in the raw structure."""
        ownership = {"A": ["shared.py"], "B": ["shared.py"]}
        self.assertNotEqual(overlapping_paths(ownership), {})
        narrowed = {"A": ["shared.py"], "B": []}
        self.assertEqual(overlapping_paths(narrowed), {})


class ParseOwnershipTests(unittest.TestCase):
    def test_one_group_per_agent(self) -> None:
        groups = [["A", "a.py", "b.py"], ["B", "c.py"]]
        self.assertEqual(
            parse_ownership(groups), {"A": ["a.py", "b.py"], "B": ["c.py"]}
        )

    def test_an_agent_with_no_paths_is_still_recorded(self) -> None:
        self.assertEqual(parse_ownership([["A"]]), {"A": []})

    def test_a_repeated_agent_accumulates_rather_than_overwrites(self) -> None:
        groups = [["A", "a.py"], ["A", "b.py"]]
        self.assertEqual(parse_ownership(groups), {"A": ["a.py", "b.py"]})

    def test_an_empty_group_list_yields_no_agents(self) -> None:
        self.assertEqual(parse_ownership([]), {})

    def test_an_empty_group_within_the_list_is_skipped_not_erroring(self) -> None:
        """Defensive: argparse's own `nargs="+"` never produces this shape from the
        CLI, but `parse_ownership` is called directly by tests too, so an empty
        group inside the list must not raise on the `agent, *paths = group`
        unpack."""
        self.assertEqual(parse_ownership([[], ["A", "x"]]), {"A": ["x"]})

    def test_ownership_union_is_global_and_exact(self) -> None:
        self.assertEqual(
            ownership_union({"A": ["a.py", "deleted.py"], "B": ["b.py"]}),
            {"a.py", "deleted.py", "b.py"},
        )

    def test_malformed_or_duplicate_owned_paths_are_rejected(self) -> None:
        errors = ownership_errors(
            {"bad owner": ["a.py", "a.py"], "A": ["../escape.py"]}
        )
        self.assertTrue(any("invalid owner" in error for error in errors))
        self.assertTrue(any("duplicate owned path" in error for error in errors))
        self.assertTrue(any("repository-relative" in error for error in errors))


class HeadResolutionTests(unittest.TestCase):
    """The Mandatory HEAD precondition's one authorised recovery, against real git
    repositories built fresh per test."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name) / "repo"
        _init_repo(self.repo)

    def test_a_matching_head_needs_no_recovery(self) -> None:
        head = _commit(self.repo, "a.txt", "a")
        self.assertTrue(resolves_to_commit(self.repo, head))
        final_head, note = resolve_head(self.repo, head)
        self.assertEqual(final_head, head)
        self.assertIsNone(note)

    def test_a_well_formed_but_absent_sha_does_not_resolve(self) -> None:
        _commit(self.repo, "a.txt", "a")
        self.assertFalse(resolves_to_commit(self.repo, "0" * 40))

    def test_a_clean_ancestor_tree_fast_forwards(self) -> None:
        first = _commit(self.repo, "a.txt", "a")
        second = _commit(self.repo, "b.txt", "b")
        _git(self.repo, "checkout", "-q", first)
        self.assertEqual(head_sha(self.repo), first)
        final_head, note = resolve_head(self.repo, second)
        self.assertEqual(final_head, second)
        self.assertIsNotNone(note)
        assert note is not None
        self.assertIn(first, note)
        self.assertIn(second, note)
        self.assertEqual(head_sha(self.repo), second)

    def test_a_dirty_ancestor_tree_does_not_auto_recover(self) -> None:
        first = _commit(self.repo, "a.txt", "a")
        second = _commit(self.repo, "b.txt", "b")
        _git(self.repo, "checkout", "-q", first)
        (self.repo / "a.txt").write_text("uncommitted edit", encoding="utf-8")
        self.assertFalse(is_clean(self.repo))
        final_head, note = resolve_head(self.repo, second)
        self.assertEqual(final_head, first)
        self.assertIsNone(note)
        self.assertNotEqual(final_head, second)

    def test_a_divergent_tree_does_not_auto_recover(self) -> None:
        _commit(self.repo, "a.txt", "a")
        divergent_head = head_sha(self.repo)
        _git(self.repo, "checkout", "-q", "--orphan", "other")
        (self.repo / "c.txt").write_text("c", encoding="utf-8")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "-m", "unrelated root")
        expected_base = head_sha(self.repo)
        self.assertFalse(is_ancestor(self.repo, expected_base, divergent_head))
        self.assertFalse(is_ancestor(self.repo, divergent_head, expected_base))
        final_head, note = resolve_head(self.repo, divergent_head)
        self.assertEqual(final_head, expected_base)
        self.assertIsNone(note)
        self.assertNotEqual(final_head, divergent_head)


class MainCliInProcessTests(unittest.TestCase):
    """`main()` called directly with an argv list — the in-process harness."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name) / "repo"
        _init_repo(self.repo)

    def run_main(self, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_exits_zero_on_a_matching_head_and_disjoint_ownership(self) -> None:
        head = _commit(self.repo, "a.txt", "a")
        code, _, err = self.run_main(
            [
                "--expected-base",
                head,
                "--root",
                str(self.repo),
                "--owner",
                "A",
                "a.py",
                "--owner",
                "B",
                "b.py",
            ]
        )
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")

    def test_exits_nonzero_and_names_the_offending_path_on_overlap(self) -> None:
        head = _commit(self.repo, "a.txt", "a")
        code, _, err = self.run_main(
            [
                "--expected-base",
                head,
                "--root",
                str(self.repo),
                "--owner",
                "A",
                "shared.py",
                "--owner",
                "B",
                "shared.py",
            ]
        )
        self.assertEqual(code, 1)
        self.assertIn("ownership overlap", err)
        self.assertIn("shared.py", err)
        self.assertIn("A", err)
        self.assertIn("B", err)

    def test_exits_nonzero_and_names_both_shas_on_a_divergent_mismatch(self) -> None:
        expected_base = _commit(self.repo, "a.txt", "a")
        _git(self.repo, "checkout", "-q", "--orphan", "other")
        actual_head = _commit(self.repo, "b.txt", "b")
        self.assertTrue(resolves_to_commit(self.repo, expected_base))
        self.assertFalse(is_ancestor(self.repo, actual_head, expected_base))
        code, _, err = self.run_main(
            ["--expected-base", expected_base, "--root", str(self.repo)]
        )
        self.assertEqual(code, 1)
        self.assertIn("base mismatch", err)
        self.assertIn(expected_base, err)
        self.assertIn(actual_head, err)
        self.assertNotIn("does not resolve to a commit", err)

    def test_exits_nonzero_with_a_distinct_unresolvable_base_diagnostic(self) -> None:
        actual_head = _commit(self.repo, "a.txt", "a")
        absent_base = "0" * 40
        code, _, err = self.run_main(
            ["--expected-base", absent_base, "--root", str(self.repo)]
        )
        self.assertEqual(code, 1)
        self.assertIn("expected base does not resolve to a commit", err)
        self.assertIn(absent_base, err)
        self.assertNotIn("base mismatch", err)
        self.assertNotIn(actual_head, err)

    def test_a_fast_forward_recovery_still_exits_zero_and_reports_the_move(
        self,
    ) -> None:
        first = _commit(self.repo, "a.txt", "a")
        second = _commit(self.repo, "b.txt", "b")
        _git(self.repo, "checkout", "-q", first)
        code, _, err = self.run_main(
            ["--expected-base", second, "--root", str(self.repo)]
        )
        self.assertEqual(code, 0, err)
        self.assertIn("fast-forwarded", err)
        self.assertIn(first, err)
        self.assertIn(second, err)
        self.assertEqual(head_sha(self.repo), second)


class ShippedEntryPointSubprocessTests(unittest.TestCase):
    """Proves the entry point Claude Code will actually invoke runs as shipped —
    not only the functions it imports."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name) / "repo"
        _init_repo(self.repo)

    def test_the_module_runs_as_a_real_subprocess_and_exits_zero(self) -> None:
        head = _commit(self.repo, "a.txt", "a")
        result = subprocess.run(
            [
                sys.executable,
                str(TOOL_PATH),
                "--expected-base",
                head,
                "--root",
                str(self.repo),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_module_runs_as_a_real_subprocess_and_rejects_an_unresolvable_base(
        self,
    ) -> None:
        _commit(self.repo, "a.txt", "a")
        bogus_base = "1" * 40
        result = subprocess.run(
            [
                sys.executable,
                str(TOOL_PATH),
                "--expected-base",
                bogus_base,
                "--root",
                str(self.repo),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("expected base does not resolve to a commit", result.stderr)
        self.assertNotIn("base mismatch", result.stderr)

    def test_the_module_runs_as_a_real_subprocess_and_names_a_divergent_mismatch(
        self,
    ) -> None:
        expected_base = _commit(self.repo, "a.txt", "a")
        _git(self.repo, "checkout", "-q", "--orphan", "other")
        actual_head = _commit(self.repo, "b.txt", "b")
        result = subprocess.run(
            [
                sys.executable,
                str(TOOL_PATH),
                "--expected-base",
                expected_base,
                "--root",
                str(self.repo),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("base mismatch", result.stderr)
        self.assertIn(expected_base, result.stderr)
        self.assertIn(actual_head, result.stderr)


if __name__ == "__main__":
    unittest.main()
