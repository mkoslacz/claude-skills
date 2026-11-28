from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from tests.gate_scope import (
    E2E_LEVEL,
    INTEGRATION_LEVEL,
    PROSE_CONTRACT_SUBJECT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
    gate_scope_load_tests,
    test_level,
)
from tools import pr_export


ROOT = Path(__file__).resolve().parents[1]
load_tests = gate_scope_load_tests()


def git(root: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(root), *args],
        check=check,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def write(root: Path, path: str, content: str, *, mode: int | None = None) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    if mode is not None:
        target.chmod(mode)


def source_report(stamp: str) -> str:
    def row(*cells: str) -> str:
        return "|" + "|".join(cells) + "|\n"

    findings = (
        "## Findings\n"
        + row(" ID ", " Severity ", " Area ", " Finding ")
        + row("---", "---", "---", "---")
        + row(" OP-01 ", " low ", " a ", " b ")
    )
    effects = (
        "## Expected effects\n"
        + row(" Finding ", " Observable ", " Read how ", " Value at emission ")
        + row("---", "---", "---", "---")
        + row(
            f" docs/audits/operator-findings-{stamp}.md#OP-01 ", " o ", " true ", " v "
        )
    )
    handoff = (
        "## Handoff\n- Source: x\n- Scope: OP-01\n- State: reviewed\n"
        "- Evidence: x\n- Next: x\n"
    )
    return findings + effects + handoff


@contextmanager
def synthetic_repository() -> Iterator[tuple[Path, str, Path]]:
    with tempfile.TemporaryDirectory(prefix="pr-export-test-") as temporary:
        parent = Path(temporary)
        root = parent / "repo"
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        git(root, "config", "user.email", "pr-export@example.invalid")
        git(root, "config", "user.name", "PR Export Test")
        write(root, "README.md", "# product\n")
        write(root, "src/old.py", "LIMIT = 1\n")
        git(root, "add", "-A")
        git(root, "commit", "-qm", "base")
        base = git(root, "rev-parse", "HEAD")
        git(root, "switch", "-qc", "work")
        yield root, base, parent


def add_reading_fixture(root: Path, *, deletion: bool = True) -> None:
    files = {
        "docs/audits/operator-findings-20260101-1200-x.md": source_report(
            "20260101-1200-x"
        ),
        "docs/impl-guides/operator-findings-20260101-1200-x-impl-guide-20260101-1200.md": (
            "### IMPL-1: do it\n**Source:** "
            "docs/audits/operator-findings-20260101-1200-x.md#OP-01\n"
        ),
        "docs/plumbrule/audits/operator-findings-20260102-1200-y.md": source_report(
            "20260102-1200-y"
        ),
        "docs/cycle-state/x-ledger-20260101-1200.md": "# ledger\n",
        "docs/learnings/x.md": "# learning\n",
        "docs/context/x.md": "# context\n",
        "docs/specs/x-20260101-1200.md": "# spec\n",
        "docs/handover/x.md": "# handover\n",
        ".plumbrule/full-gate-boundary.json": "{}\n",
        "docs/audits/security-audit-2025.md": (
            "# Security audit 2025\n\nRotate the signing keys yearly.\n"
        ),
        "src/app.py": (
            "def total(items):\n"
            "    # measured in /Users/someone/work, see OP-07\n"
            "    return sum(items)\n"
        ),
        "src/clean.py": "def double(value):\n    return value + value\n",
    }
    for path, content in files.items():
        write(root, path, content)
    if deletion:
        (root / "src/old.py").unlink()
    git(root, "add", "-A")
    git(root, "commit", "-qm", "work on OP-01")


def message_file(root: Path, text: str = "Add order totals\n") -> Path:
    path = root.parent / "message.txt"
    path.write_text(text, encoding="utf-8")
    return path


def refs(root: Path) -> tuple[str, ...]:
    return tuple(git(root, "for-each-ref", "--format=%(refname)").splitlines())


def index_path(root: Path) -> Path:
    path = Path(git(root, "rev-parse", "--git-path", "index"))
    return path if path.is_absolute() else root / path


def invoke_build(
    root: Path,
    base: str,
    branch: str,
    message: Path,
    *extra: str,
    head: str = "HEAD",
) -> tuple[int, str, str]:
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        status = pr_export.main(
            [
                "build",
                "--root",
                str(root),
                "--base",
                base,
                "--head",
                head,
                "--branch",
                branch,
                "--message-file",
                str(message),
                *extra,
            ]
        )
    return status, stdout.getvalue(), stderr.getvalue()


@gate_scope(WHOLE_TREE_SCOPE)
class PrExportTests(unittest.TestCase):
    @test_level(INTEGRATION_LEVEL)
    def test_plan_matches_the_reading_and_preserves_product_docs_and_deletions(
        self,
    ) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            result = pr_export.plan_export(root, base, "HEAD")
            self.assertEqual(
                sorted(item["path"] for item in result["cut"]),
                [
                    ".plumbrule/full-gate-boundary.json",
                    "docs/audits/operator-findings-20260101-1200-x.md",
                    "docs/context/x.md",
                    "docs/cycle-state/x-ledger-20260101-1200.md",
                    "docs/handover/x.md",
                    "docs/impl-guides/operator-findings-20260101-1200-x-impl-guide-20260101-1200.md",
                    "docs/learnings/x.md",
                    "docs/plumbrule/audits/operator-findings-20260102-1200-y.md",
                    "docs/specs/x-20260101-1200.md",
                ],
            )
            self.assertEqual(
                sorted(item["path"] for item in result["kept"]),
                [
                    "docs/audits/security-audit-2025.md",
                    "src/app.py",
                    "src/clean.py",
                    "src/old.py",
                ],
            )
            self.assertEqual(
                {item["path"]: item["status"] for item in result["kept"]},
                {
                    "docs/audits/security-audit-2025.md": "A",
                    "src/app.py": "A",
                    "src/clean.py": "A",
                    "src/old.py": "D",
                },
            )
            self.assertEqual(
                sorted((item["path"], item["kind"]) for item in result["warnings"]),
                [("src/app.py", "absolute-path"), ("src/app.py", "finding-id")],
            )
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools/pr_export.py"),
                    "plan",
                    "--root",
                    str(root),
                    "--base",
                    base,
                    "--json",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual(json.loads(completed.stdout), result)

    @test_level(INTEGRATION_LEVEL)
    def test_lifecycle_markdown_under_legacy_roots_is_reader_classified(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            write(
                root, "docs/audits/product.md", "# Product audit\nNo lifecycle rows.\n"
            )
            malformed = source_report("20260101-1200-bad").replace("- Next: x\n", "")
            write(
                root,
                "docs/audits/operator-findings-20260101-1200-bad.md",
                malformed,
            )
            write(
                root,
                "docs/impl-guides/plain-product.md",
                "# Release notes\nKeep this.\n",
            )
            write(
                root,
                "docs/impl-guides/example-impl-guide.md",
                "### IMPL-1: ship\n**Source:** docs/audits/operator-findings-20260101-1200-x.md#OP-01\n",
            )
            git(root, "add", "-A")
            git(root, "commit", "-qm", "add documents")
            result = pr_export.plan_export(root, base, "HEAD")
            self.assertEqual(
                sorted(item["path"] for item in result["cut"]),
                [
                    "docs/audits/operator-findings-20260101-1200-bad.md",
                    "docs/impl-guides/example-impl-guide.md",
                ],
            )
            self.assertEqual(
                sorted(item["path"] for item in result["kept"]),
                ["docs/audits/product.md", "docs/impl-guides/plain-product.md"],
            )
            self.assertEqual(
                [(item["path"], item["kind"]) for item in result["warnings"]],
                [
                    (
                        "docs/audits/operator-findings-20260101-1200-bad.md",
                        "lifecycle-unparseable",
                    )
                ],
            )

    @test_level(INTEGRATION_LEVEL)
    def test_warning_count_uses_added_lines_and_one_warning_per_kind_per_line(
        self,
    ) -> None:
        with synthetic_repository() as (root, base, _parent):
            write(root, "src/context.py", "# /Users/old context OP-01\nvalue = 1\n")
            write(root, "src/deleted.py", "# /Users/deleted OP-02\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "record unchanged context")
            comparison_base = git(root, "rev-parse", "HEAD")
            write(root, "src/both.py", "# /Users/a OP-07\n")
            write(root, "src/duplicate.py", "# /Users/a and /Users/a\n")
            write(root, "src/session.py", "# claude.ai/code/session_abc\n")
            write(root, "src/evidence.py", "# .plumbrule/tmp.noindex/run\n")
            write(root, "docs/learnings/leak.md", "# /Users/cut OP-09\n")
            (root / "src/deleted.py").unlink()
            write(root, "src/context.py", "# /Users/old context OP-01\nvalue = 2\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "change nearby line")
            result = pr_export.plan_export(root, comparison_base, "HEAD")
            actual = sorted(
                (item["path"], item.get("line"), item["kind"])
                for item in result["warnings"]
            )
            self.assertEqual(
                actual,
                [
                    ("src/both.py", 1, "absolute-path"),
                    ("src/both.py", 1, "finding-id"),
                    ("src/duplicate.py", 1, "absolute-path"),
                    ("src/evidence.py", 1, "evidence-path"),
                    ("src/session.py", 1, "session-link"),
                ],
            )

    @test_level(INTEGRATION_LEVEL)
    def test_a_changed_path_with_pathspec_magic_is_read_literally(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            write(root, "app/[id]/page.tsx", "export const x = 1\n")
            write(root, "app/i/page.tsx", "// see /Users/someone\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "add pages")

            result = pr_export.plan_export(root, base, "HEAD")
            self.assertEqual(
                sorted(
                    (item["path"], item["line"], item["kind"])
                    for item in result["warnings"]
                ),
                [("app/i/page.tsx", 1, "absolute-path")],
            )

            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 0, stderr)
            for path in ("app/[id]/page.tsx", "app/i/page.tsx"):
                self.assertEqual(
                    git(root, "rev-parse", f"feature/totals:{path}"),
                    git(root, "rev-parse", f"HEAD:{path}"),
                )

    @test_level(INTEGRATION_LEVEL)
    def test_rename_from_uncoded_root_is_two_paths(self) -> None:
        with synthetic_repository() as (root, _base, _parent):
            write(root, "docs/learnings/keep-me.md", "# product note\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "add source document")
            base = git(root, "rev-parse", "HEAD")
            destination = root / "product/keep-me.md"
            destination.parent.mkdir(parents=True, exist_ok=True)
            (root / "docs/learnings/keep-me.md").rename(destination)
            git(root, "add", "-A")
            git(root, "commit", "-qm", "move product document")
            result = pr_export.plan_export(root, base, "HEAD")
            self.assertEqual(
                [(item["path"], item["reason"]) for item in result["cut"]],
                [
                    (
                        "docs/learnings/keep-me.md",
                        "root named by session-learnings/SKILL.md",
                    )
                ],
            )
            self.assertEqual(
                [(item["path"], item["status"]) for item in result["kept"]],
                [("product/keep-me.md", "A")],
            )

    @test_level(INTEGRATION_LEVEL)
    def test_plan_does_not_change_refs_status_index_or_current_branch(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            index = index_path(root)
            before = (
                refs(root),
                git(root, "status", "--porcelain"),
                index.read_bytes(),
                git(root, "branch", "--show-current"),
            )
            pr_export.plan_export(root, base, "HEAD")
            after = (
                refs(root),
                git(root, "status", "--porcelain"),
                index.read_bytes(),
                git(root, "branch", "--show-current"),
            )
            self.assertEqual(after, before)

    @test_level(INTEGRATION_LEVEL)
    def test_build_refuses_every_marker_case_insensitively_without_creating_refs(
        self,
    ) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            before = refs(root)
            for branch in (
                "codex/export",
                "Claude/x",
                "chatgpt/export",
                "openclaw/export",
            ):
                with self.subTest(branch=branch):
                    status, _stdout, stderr = invoke_build(
                        root, base, branch, message_file(root)
                    )
                    self.assertEqual(status, 2)
                    self.assertEqual("forbidden marker" in stderr, True)
                    self.assertEqual(refs(root), before)

    @test_level(INTEGRATION_LEVEL)
    def test_tool_substring_is_allowed_and_named_marker_still_refuses(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            message = message_file(root)
            before = refs(root)
            allowed_status, _stdout, allowed_stderr = invoke_build(
                root, base, "feature/toolbar", message
            )
            allowed_refs = refs(root)
            self.assertEqual(allowed_status, 0)
            self.assertEqual(allowed_stderr, "")
            self.assertEqual(
                allowed_refs,
                tuple(sorted((*before, "refs/heads/feature/toolbar"))),
            )

            refused_status, refused_stdout, refused_stderr = invoke_build(
                root, base, "feat/claude-x", message
            )
            self.assertEqual(refused_status, 2)
            self.assertEqual(refused_stdout, "")
            self.assertEqual(
                refused_stderr,
                "refused: branch name contains forbidden marker: claude\n",
            )
            self.assertEqual(refs(root), allowed_refs)

    @test_level(INTEGRATION_LEVEL)
    def test_existing_branch_without_update_refuses_without_writing(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            git(root, "branch", "feature/totals", base)
            before = refs(root)
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 2)
            self.assertEqual("branch already exists" in stderr, True)
            self.assertEqual(refs(root), before)

    @test_level(INTEGRATION_LEVEL)
    def test_leaky_message_and_marker_report_both_refusals(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            before = refs(root)
            status, _stdout, stderr = invoke_build(
                root,
                base,
                "Claude/totals",
                message_file(root, "Fix OP-01 from /Users/someone\n"),
            )
            self.assertEqual(status, 2)
            self.assertEqual("forbidden marker" in stderr, True)
            self.assertEqual("commit message contains a leak pattern" in stderr, True)
            self.assertEqual(refs(root), before)

    @test_level(INTEGRATION_LEVEL)
    def test_message_scan_uses_each_content_leak_kind(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            messages = (
                "Fix CR-01\n",
                "See claude.ai/code/session_abc\n",
                "See .plumbrule/tmp.noindex/run\n",
                "See /Users/person/file\n",
            )
            for index, text in enumerate(messages):
                with self.subTest(index=index):
                    status, _stdout, stderr = invoke_build(
                        root,
                        base,
                        f"feature/message-{index}",
                        message_file(root, text),
                    )
                    self.assertEqual(status, 2)
                    self.assertEqual(
                        "commit message contains a leak pattern" in stderr, True
                    )

    @test_level(INTEGRATION_LEVEL)
    def test_base_must_be_an_ancestor_of_head(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            tree = git(root, "rev-parse", "HEAD^{tree}")
            unrelated = git(root, "commit-tree", tree, "-m", "unrelated root")
            before = refs(root)
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root), head=unrelated
            )
            self.assertEqual(status, 2)
            self.assertEqual("base is not an ancestor of head" in stderr, True)
            self.assertEqual(refs(root), before)

    @test_level(INTEGRATION_LEVEL)
    def test_success_builds_only_base_plus_kept_changes_and_preserves_mode(
        self,
    ) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            write(root, "bin/run.sh", "#!/bin/sh\necho run\n", mode=0o755)
            git(root, "add", "-A")
            git(root, "commit", "-qm", "add executable")
            git(root, "config", "core.splitIndex", "true")
            index = index_path(root)
            shared_indexes = sorted(
                path.name for path in (root / ".git").glob("sharedindex.*")
            )
            before = (
                git(root, "rev-parse", "HEAD"),
                index.read_bytes(),
                git(root, "status", "--porcelain"),
                git(root, "branch", "--show-current"),
                git(root, "config", "--local", "--list"),
                refs(root),
            )
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 0, stderr)
            after = (
                git(root, "rev-parse", "HEAD"),
                index.read_bytes(),
                git(root, "status", "--porcelain"),
                git(root, "branch", "--show-current"),
                git(root, "config", "--local", "--list"),
            )
            self.assertEqual(after, before[:5])
            self.assertEqual(len(refs(root)), len(before[5]) + 1)
            self.assertEqual(
                sorted(path.name for path in (root / ".git").glob("sharedindex.*")),
                shared_indexes,
            )
            tree_paths = git(
                root, "ls-tree", "-r", "--name-only", "feature/totals"
            ).splitlines()
            self.assertEqual(
                tree_paths,
                [
                    "README.md",
                    "bin/run.sh",
                    "docs/audits/security-audit-2025.md",
                    "src/app.py",
                    "src/clean.py",
                ],
            )
            self.assertEqual(
                git(root, "ls-tree", "feature/totals", "bin/run.sh").split()[0],
                "100755",
            )
            self.assertEqual(
                git(root, "log", "-1", "--format=%B", "feature/totals"),
                "Add order totals",
            )

    @test_level(INTEGRATION_LEVEL)
    def test_update_has_old_tip_as_only_parent_and_missing_update_refuses(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root, deletion=False)
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 0, stderr)
            old_tip = git(root, "rev-parse", "feature/totals")
            write(root, "src/next.py", "VALUE = 2\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "second product change")
            status, _stdout, stderr = invoke_build(
                root,
                base,
                "feature/totals",
                message_file(root),
                "--update",
            )
            self.assertEqual(status, 0, stderr)
            new_tip = git(root, "rev-parse", "feature/totals")
            parents = git(root, "rev-list", "--parents", "-n", "1", new_tip).split()
            self.assertEqual(parents[1:], [old_tip])
            ancestry = subprocess.run(
                [
                    "git",
                    "--no-optional-locks",
                    "-C",
                    str(root),
                    "merge-base",
                    "--is-ancestor",
                    old_tip,
                    new_tip,
                ],
                capture_output=True,
                check=False,
            )
            self.assertEqual(ancestry.returncode, 0)
            missing_status, _stdout, missing_stderr = invoke_build(
                root,
                base,
                "missing/totals",
                message_file(root),
                "--update",
            )
            self.assertEqual(missing_status, 2)
            self.assertEqual(
                "--update requires an existing branch" in missing_stderr, True
            )

    @test_level(INTEGRATION_LEVEL)
    def test_update_requires_base_ancestor_and_refuses_a_concurrent_move(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root, deletion=False)
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 0, stderr)
            old_tip = git(root, "rev-parse", "feature/totals")
            write(root, "src/concurrent.py", "VALUE = 3\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "source update")
            current_tree = git(root, "rev-parse", "HEAD^{tree}")
            concurrent_tip = git(
                root,
                "commit-tree",
                current_tree,
                "-p",
                old_tip,
                "-m",
                "concurrent update",
            )
            original_git = pr_export._git

            def move_branch_then_run(
                git_root: Path,
                *args: str,
                env: dict[str, str] | None = None,
                check: bool = True,
            ) -> subprocess.CompletedProcess[bytes]:
                if args[:1] == ("update-ref",):
                    original_git(
                        git_root,
                        "update-ref",
                        "refs/heads/feature/totals",
                        concurrent_tip,
                        old_tip,
                    )
                return original_git(git_root, *args, env=env, check=check)

            with (
                patch("tools.pr_export._git", side_effect=move_branch_then_run),
                self.assertRaises(pr_export.ExportError),
            ):
                pr_export.build_export(
                    root,
                    base,
                    "HEAD",
                    "feature/totals",
                    message_file(root),
                    True,
                )
            self.assertEqual(git(root, "rev-parse", "feature/totals"), concurrent_tip)

            unrelated_tree = git(root, "rev-parse", "HEAD^{tree}")
            unrelated = git(root, "commit-tree", unrelated_tree, "-m", "unrelated")
            git(root, "branch", "feature/unrelated", unrelated)
            unrelated_status, _stdout, unrelated_stderr = invoke_build(
                root,
                base,
                "feature/unrelated",
                message_file(root),
                "--update",
            )
            self.assertEqual(unrelated_status, 2)
            self.assertEqual(
                "base is not an ancestor of the existing branch" in unrelated_stderr,
                True,
            )

    @test_level(INTEGRATION_LEVEL)
    def test_plan_json_has_exact_lists_and_human_plan_prints_all_three(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            output, error = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
                status = pr_export.main(
                    ["plan", "--root", str(root), "--base", base, "--json"]
                )
            self.assertEqual(status, 0, error.getvalue())
            self.assertEqual(
                sorted(json.loads(output.getvalue())), ["cut", "kept", "warnings"]
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = pr_export.main(["plan", "--root", str(root), "--base", base])
            printed = output.getvalue()
            self.assertEqual(status, 0)
            self.assertEqual(
                all(label in printed for label in ("Cut:", "Kept:", "Warnings:")), True
            )

    @test_level(E2E_LEVEL)
    def test_script_mode_help_works_without_the_repository_on_pythonpath(self) -> None:
        with synthetic_repository() as (root, _base, parent):
            environment = os.environ.copy()
            kept = [
                item
                for item in environment.get("PYTHONPATH", "").split(os.pathsep)
                if item and Path(item).resolve() != ROOT.resolve()
            ]
            if kept:
                environment["PYTHONPATH"] = os.pathsep.join(kept)
            else:
                environment.pop("PYTHONPATH", None)
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/pr_export.py"), "plan", "--help"],
                cwd=parent,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual("--json" in result.stdout, True)
            self.assertEqual("--base" in result.stdout, True)
            self.assertEqual((root / ".git").is_dir(), True)


@gate_scope(WHOLE_TREE_SCOPE)
class PrExportSkillAndToolTextTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @test_level(INTEGRATION_LEVEL)
    def test_uncoded_roots_are_bound_to_their_reader_files(self) -> None:
        with synthetic_repository():
            source = (ROOT / "tools/pr_export.py").read_text(encoding="utf-8")
            owners = {
                "docs/learnings/": "session-learnings/SKILL.md",
                "docs/context/": "learn-project/SKILL.md",
                "docs/specs/": "operator-brief/SKILL.md",
                "docs/handover/": "tools/terminal_recovery.py",
            }
            for prefix, owner in owners.items():
                with self.subTest(prefix=prefix):
                    owner_text = (ROOT / owner).read_text(encoding="utf-8")
                    self.assertEqual(source.count(prefix), 1)
                    self.assertEqual(prefix in owner_text, True)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @test_level(INTEGRATION_LEVEL)
    def test_skill_names_the_user_review_and_publish_boundary(self) -> None:
        with synthetic_repository():
            skill_path = ROOT / "pr-export/SKILL.md"
            skill = skill_path.read_text(encoding="utf-8")
            self.assertEqual(skill.startswith("---\nname: pr-export\n"), True)
            self.assertEqual(len(skill.encode("utf-8")) < 8_000, True)
            self.assertEqual(
                "No existing skill prepares this export branch" in skill, True
            )
            self.assertEqual("references/version-display.md" in skill, True)
            self.assertEqual("first line of the printed summary" in skill, True)
            self.assertEqual("references/untrusted-content.md" in skill, True)
            review_arguments = [
                line.split("/latest-changes-review ", 1)[1].split("`", 1)[0]
                for line in skill.splitlines()
                if "/latest-changes-review " in line
            ]
            self.assertEqual(review_arguments, ["<branch>"])
            self.assertEqual("## Open at planning" in skill, False)
            self.assertEqual("Never publish" in skill, False)
            self.assertEqual("git push -u origin <branch>" in skill, True)
            self.assertEqual("gh pr create" in skill, True)
            self.assertEqual((skill_path.parent / "references").is_symlink(), True)
            self.assertEqual(
                os.readlink(skill_path.parent / "references"), "../references"
            )
            self.assertEqual("references/artifact-roots.md" in skill, False)
            self.assertEqual("docs/audits" in skill, False)
            self.assertEqual("docs/impl-guides" in skill, False)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @test_level(INTEGRATION_LEVEL)
    def test_tool_contains_no_remote_mutation_subcommands(self) -> None:
        tool = (ROOT / "tools/pr_export.py").read_text(encoding="utf-8")
        forbidden = [
            node.value
            for node in ast.walk(ast.parse(tool))
            if isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and node.value in {"push", "fetch", "pull", "remote"}
        ]
        self.assertEqual(forbidden, [])
