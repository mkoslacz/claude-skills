from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from collections.abc import Sequence
from pathlib import Path
from unittest.mock import patch

from tools import evidence_retention as subject

TOOL = Path(__file__).resolve().parents[1] / "tools" / "evidence_retention.py"
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_OPTIONAL_LOCKS": "0",
    "GIT_AUTHOR_NAME": "fixture",
    "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
    "GIT_COMMITTER_NAME": "fixture",
    "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
}


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        cwd=cwd,
        env={**GIT_ENV, "HOME": os.environ["HOME"]},
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def repository(path: Path) -> Path:
    path.mkdir(parents=True)
    git(path, "init", "--quiet", "-b", "main")
    (path / "tracked.txt").write_text("base\n", encoding="utf-8")
    git(path, "add", "tracked.txt")
    git(path, "commit", "--quiet", "-m", "base")
    return path


def clone(source: Path, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    git(source.parent, "clone", "--quiet", "--shared", str(source), str(destination))
    return destination


def cite(repo: Path, *paths: Path) -> None:
    citations = "".join(f"{path}/tracked.txt\n" for path in paths)
    (repo / "citations.md").write_text(citations, encoding="utf-8")
    git(repo, "add", "citations.md")
    git(repo, "commit", "--quiet", "-m", "citations")


def worktree(source: Path, destination: Path, *, locked: bool = False) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    git(source, "worktree", "add", "--quiet", "--detach", str(destination), "HEAD")
    if locked:
        git(source, "worktree", "lock", str(destination))
    return destination


def make_run(root: Path, name: str, state: str = "closed") -> Path:
    run = root / name
    run.mkdir(parents=True)
    if state == "closed":
        (run / "STATE.md").write_text(
            "# Run\nEvidence status: closed\n", encoding="utf-8"
        )
    elif state == "active":
        (run / "STATE.md").write_text(
            "# Run\nEvidence status: active\n", encoding="utf-8"
        )
    return run


def file_digest(path: Path) -> str:
    entries: list[str] = []
    for directory, dirs, files in os.walk(path, followlinks=False):
        names = files + [
            name for name in dirs if os.path.islink(os.path.join(directory, name))
        ]
        for name in names:
            full = Path(directory) / name
            relative = full.relative_to(path).as_posix()
            info = os.lstat(full)
            if stat.S_ISLNK(info.st_mode):
                entries.append(f"L {relative} {os.readlink(full)}")
            elif stat.S_ISREG(info.st_mode):
                entries.append(
                    f"F {relative} {hashlib.sha256(full.read_bytes()).hexdigest()}"
                )
    return hashlib.sha256("\n".join(sorted(entries)).encode()).hexdigest()


def registrations(repo: Path) -> str:
    return git(repo, "worktree", "list", "--porcelain")


class CountingPaths(list[str]):
    def __init__(self, paths: Sequence[str]) -> None:
        super().__init__(paths)
        self.iterations = 0

    def __iter__(self):
        self.iterations += 1
        return super().__iter__()


class EvidenceRetentionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="evidence-retention-test-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.home = self.base / "home"
        self.home.mkdir()
        home_environment = patch.dict(os.environ, {"HOME": str(self.home)})
        home_environment.start()
        self.addCleanup(home_environment.stop)
        self.root = self.base / "root"
        self.root.mkdir()
        self.outside = self.base / "outside"
        self.outside.mkdir()

    def invoke(
        self,
        *args: str | Path,
        home: Path | None = None,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        environment = {**os.environ, "PYTHONPATH": ""}
        if home is not None:
            environment["HOME"] = str(home)
        return subprocess.run(
            [sys.executable, str(TOOL), *(str(argument) for argument in args)],
            cwd=cwd or self.base,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )

    def stub_lsof(self) -> Path:
        binary_directory = self.base / "bin"
        binary_directory.mkdir()
        lsof = binary_directory / "lsof"
        lsof.write_text("#!/bin/sh\nprintf 'p1\\n'\n", encoding="utf-8")
        lsof.chmod(0o755)
        return binary_directory

    def main(self, *args: str | Path) -> tuple[int, str]:
        output = io.StringIO()
        with (
            patch.object(subject, "open_handle_paths", return_value=[]),
            redirect_stdout(output),
        ):
            status = subject.main([str(argument) for argument in args])
        return status, output.getvalue()

    def classified(
        self,
        *repos: Path,
        root: Path | None = None,
        process_paths: Sequence[str] = (),
    ) -> dict[str, object]:
        return subject.classify(
            [root or self.root],
            repos,
            process_table_reader=lambda: list(process_paths),
        )

    @staticmethod
    def entry(document: dict[str, object], name: str) -> dict[str, object]:
        entries = document["runs"]
        assert isinstance(entries, list)
        return next(
            item for item in entries if isinstance(item, dict) and item["name"] == name
        )

    def three_commit_repository(self) -> tuple[Path, list[str]]:
        source = repository(self.base / "source")
        commits = [git(source, "rev-parse", "HEAD")]
        for name in ("second", "third"):
            (source / f"{name}.txt").write_text(name, encoding="utf-8")
            git(source, "add", f"{name}.txt")
            git(source, "commit", "--quiet", "-m", name)
            commits.append(git(source, "rev-parse", "HEAD"))
        return source, commits

    def checkout_info_with_contains(
        self, checkout: Path
    ) -> tuple[dict[str, object], list[tuple[Path, tuple[str, ...]]]]:
        original_git = subject._git
        contains: list[tuple[Path, tuple[str, ...]]] = []

        def counted_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
            if "--contains" in args:
                contains.append((cwd, args))
            return original_git(cwd, *args)

        with patch.object(subject, "_git", side_effect=counted_git):
            info = subject._checkout_info(checkout)
        return info, contains

    def test_logical_byte_walk_does_not_follow_symlinks(self) -> None:
        run = self.root / "run"
        run.mkdir()
        (run / "ten-bytes.txt").write_bytes(b"0123456789")
        (self.outside / "large.bin").write_bytes(b"x" * 1000)
        (run / "link").symlink_to(self.outside / "large.bin")
        self.assertEqual(subject.regular_bytes(run), 10)

    def test_classify_can_skip_byte_measurement_without_changing_decisions(
        self,
    ) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "cited")
        (source / "citations.md").write_text(f"Evidence: {run}/\n", encoding="utf-8")
        git(source, "add", "citations.md")
        git(source, "commit", "--quiet", "-m", "cite run")
        clone(source, run / "clone")
        with patch.object(
            subject, "regular_bytes", wraps=subject.regular_bytes
        ) as walk:
            without_sizes = subject.classify(
                [self.root], [source], process_table_reader=list, sizes=False
            )
            self.assertEqual(walk.call_count, 0)
            with_sizes = subject.classify(
                [self.root], [source], process_table_reader=list
            )

        without_entry = self.entry(without_sizes, "cited")
        with_entry = self.entry(with_sizes, "cited")
        self.assertEqual(walk.call_count, 2)
        self.assertIsNone(without_entry["bytes"])
        self.assertIsInstance(with_entry["bytes"], int)
        self.assertEqual(without_entry["status"], with_entry["status"])
        self.assertEqual(without_entry["reasons"], with_entry["reasons"])
        without_checkout = without_entry["_checkouts"][0]
        with_checkout = with_entry["_checkouts"][0]
        self.assertIsNone(without_checkout["bytes"])
        self.assertIsInstance(with_checkout["bytes"], int)
        self.assertEqual(
            [
                {key: value for key, value in row.items() if key != "bytes"}
                for row in without_entry["prunable"]
            ],
            [
                {key: value for key, value in row.items() if key != "bytes"}
                for row in with_entry["prunable"]
            ],
        )

    def test_list_and_prune_keep_integer_bytes_for_runs_and_checkouts(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "cited")
        (source / "citations.md").write_text(f"Evidence: {run}/\n", encoding="utf-8")
        git(source, "add", "citations.md")
        git(source, "commit", "--quiet", "-m", "cite run")
        clone(source, run / "clone")

        list_status, listed = self.main("list", "--root", self.root, "--repo", source)
        prune_status, planned = self.main(
            "prune", "--root", self.root, "--repo", source
        )

        list_entry = self.entry(json.loads(listed), "cited")
        removed = json.loads(planned)["removed"]
        self.assertEqual((list_status, prune_status), (0, 0))
        self.assertIsInstance(list_entry["bytes"], int)
        self.assertEqual(len(list_entry["prunable"]), 1)
        self.assertIsInstance(list_entry["prunable"][0]["bytes"], int)
        self.assertEqual(len(removed), 1)
        self.assertIsInstance(removed[0]["bytes"], int)

    def test_list_names_only_direct_child_directories(self) -> None:
        names = {make_run(self.root, name).name for name in ("one", "two", "three")}
        (self.root / "loose.txt").write_text("loose\n", encoding="utf-8")
        (self.root / "linked-run").symlink_to(self.outside, target_is_directory=True)
        status, output = self.main("list", "--root", self.root)
        self.assertEqual(status, 0)
        document = json.loads(output)
        self.assertEqual({entry["name"] for entry in document["runs"]}, names)

    def test_list_reports_bytes_and_keeps_root_and_worktree_registration_unchanged(
        self,
    ) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "run")
        (run / "ten-bytes.txt").write_bytes(b"0123456789")
        (self.outside / "large.bin").write_bytes(b"x" * 1000)
        (run / "link").symlink_to(self.outside / "large.bin")
        worktree(source, run / "worktrees" / "A")
        before = (file_digest(self.root), registrations(source))
        output = io.StringIO()
        with (
            patch.object(subject, "open_handle_paths", return_value=[]),
            redirect_stdout(output),
        ):
            status = subject.main(
                ["list", "--root", str(self.root), "--repo", str(source)]
            )
        after = (file_digest(self.root), registrations(source))
        document = json.loads(output.getvalue())
        entry = self.entry(document, "run")
        self.assertEqual(status, 0)
        self.assertEqual(entry["bytes"], subject.regular_bytes(run))
        self.assertEqual(entry["status"], "prunable")
        self.assertEqual(before, after)

    def test_list_subprocess_runs_outside_repository_with_repository_pythonpath_filtered(
        self,
    ) -> None:
        share = self.home / ".local" / "share" / "plumbrule"
        evidence = share / "delivery-evidence"
        waves = share / "waves"
        run = make_run(evidence, "run")
        (run / "result.txt").write_text("result\n", encoding="utf-8")
        outside_repo = self.base / "outside-repository"
        outside_repo.mkdir()
        result = self.invoke("list", cwd=outside_repo, home=self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [entry["name"] for entry in json.loads(result.stdout)["runs"]], ["run"]
        )
        self.assertEqual(
            json.loads(result.stdout)["roots"], [str(evidence), str(waves)]
        )

    def test_active_state_reason_keeps_run(self) -> None:
        make_run(self.root, "active", state="active")
        entry = self.entry(self.classified(), "active")
        self.assertEqual(entry["status"], "keep")
        self.assertEqual(entry["reasons"], ["active-state"])

    def test_not_closed_reason_keeps_run_without_state_files(self) -> None:
        make_run(self.root, "no-state", state="none")
        entry = self.entry(self.classified(), "no-state")
        self.assertEqual(entry["reasons"], ["not-closed"])

    def test_open_handle_reason_keeps_run_named_by_process_table(self) -> None:
        run = make_run(self.root, "held")
        (run / "held.txt").write_text("held\n", encoding="utf-8")
        entry = self.entry(
            self.classified(process_paths=[str(run / "held.txt")]), "held"
        )
        self.assertEqual(entry["reasons"], ["open-handle"])

    def test_unreadable_process_table_keeps_every_run(self) -> None:
        make_run(self.root, "closed")
        make_run(self.root, "active", state="active")
        document = subject.classify([self.root], process_table_reader=lambda: None)
        closed = self.entry(document, "closed")
        active = self.entry(document, "active")
        self.assertEqual(closed["reasons"], ["open-handle"])
        self.assertEqual(active["reasons"], ["active-state", "open-handle"])

    def test_the_process_table_is_read_once_not_once_per_run(self) -> None:
        for index in range(5):
            make_run(self.root, f"run-{index}")
        paths = CountingPaths(
            [str(self.outside / f"process-{index}") for index in range(100)]
        )

        subject.classify([self.root], process_table_reader=lambda: paths)

        self.assertEqual(paths.iterations, 1)

    def test_process_table_paths_match_lexically_by_components(self) -> None:
        run = make_run(self.root, "run")
        held_path = str(run / "x")
        for handle in (
            held_path,
            str(run),
            str(run / "missing-file"),
        ):
            with self.subTest(handle=handle):
                entry = self.entry(self.classified(process_paths=(handle,)), "run")
                self.assertEqual(entry["reasons"], ["open-handle"])

        for handle in (str(self.root / "run-other" / "x"), "run/x"):
            with self.subTest(handle=handle):
                entry = self.entry(self.classified(process_paths=(handle,)), "run")
                self.assertEqual(entry["reasons"], [])

        once = self.entry(self.classified(process_paths=(held_path,)), "run")
        twice = self.entry(self.classified(process_paths=(held_path, held_path)), "run")
        self.assertEqual(twice["reasons"], once["reasons"])
        empty = self.entry(self.classified(process_paths=()), "run")
        self.assertEqual(empty["reasons"], [])

    def test_process_table_paths_keep_lexical_symlink_semantics(self) -> None:
        run = make_run(self.root, "run")
        target = make_run(self.root, "target")
        (run / "link").symlink_to(target, target_is_directory=True)

        document = self.classified(process_paths=(str(run / "link" / "x"),))

        self.assertEqual(self.entry(document, "run")["reasons"], ["open-handle"])
        self.assertEqual(self.entry(document, "target")["reasons"], [])

    def test_sweep_reads_a_counting_process_table_at_most_twice(self) -> None:
        iterations = []
        for count in (1, 4):
            root = self.base / f"sweep-{count}"
            root.mkdir()
            source = repository(self.base / f"source-{count}")
            for index in range(count):
                run = make_run(root, f"run-{index}")
                (run / "launch-input.json").write_text(
                    json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
                )
                worktree(source, run / "worktrees" / "A")
            paths = CountingPaths(
                [str(self.outside / f"sweep-process-{index}") for index in range(100)]
            )

            subject.sweep(
                source,
                [root],
                process_table_reader=lambda paths=paths: paths,
            )

            with self.subTest(runs=count):
                self.assertLessEqual(paths.iterations, 2)
            iterations.append(paths.iterations)
        self.assertEqual(iterations[0], iterations[1])

    def test_lsof_reader_parses_process_paths_and_fails_closed_on_bad_tables(
        self,
    ) -> None:
        held = str(self.root / "held" / "file.txt")
        output = f"p{os.getpid()}\nn/own-file\np1234567\nn{held}\n"
        success = subprocess.CompletedProcess(["lsof"], 0, stdout=output, stderr="")
        with patch.object(subject.subprocess, "run", return_value=success):
            self.assertEqual(subject.open_handle_paths(), [held])
        for result in (
            subprocess.CompletedProcess(
                ["lsof"], 1, stdout="p1234567\n", stderr="denied"
            ),
            subprocess.CompletedProcess(["lsof"], 0, stdout="", stderr=""),
            subprocess.CompletedProcess(["lsof"], 0, stdout="pnot-a-pid\n", stderr=""),
        ):
            with patch.object(subject.subprocess, "run", return_value=result):
                self.assertIsNone(subject.open_handle_paths())
        for refusal in (
            PermissionError("denied"),
            subprocess.TimeoutExpired(["lsof"], 20),
        ):
            with patch.object(subject.subprocess, "run", side_effect=refusal):
                self.assertIsNone(subject.open_handle_paths())

    def test_real_process_working_directory_is_detected(self) -> None:
        run = make_run(self.root, "held")
        (run / "held.txt").write_text("held\n", encoding="utf-8")
        holder = subprocess.Popen(
            [
                sys.executable,
                "-c",
                "import sys,time; stream=open('held.txt', 'rb'); print('ready', flush=True); time.sleep(60)",
            ],
            cwd=run,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            assert holder.stdout is not None
            self.assertEqual(holder.stdout.readline(), "ready\n")
            document = subject.classify(
                [self.root], process_table_reader=subject.open_handle_paths
            )
            self.assertEqual(self.entry(document, "held")["reasons"], ["open-handle"])
        finally:
            holder.terminate()
            holder.wait(timeout=10)
            if holder.stdout is not None:
                holder.stdout.close()
            if holder.stderr is not None:
                holder.stderr.close()

    def test_citations_cover_head_and_nonignored_working_tree_but_not_root_or_ignored_files(
        self,
    ) -> None:
        first = make_run(self.root, "committed")
        untracked = make_run(self.root, "untracked")
        ignored = make_run(self.root, "ignored")
        modified = make_run(self.root, "modified")
        source = repository(self.base / "cite")
        (source / ".gitignore").write_text("ignored.md\n", encoding="utf-8")
        (source / "tracked.md").write_text(
            f"committed citation {first}/file.txt\nroot citation {self.root}/\n",
            encoding="utf-8",
        )
        git(source, "add", ".gitignore", "tracked.md")
        git(source, "commit", "--quiet", "-m", "citations")
        (source / "tracked.md").write_text(
            "working-tree citation " + str(modified) + "/note.md\n", encoding="utf-8"
        )
        (source / "draft.md").write_text(
            f"untracked citation {untracked}/note.md\n", encoding="utf-8"
        )
        (source / "ignored.md").write_text(
            f"ignored citation {ignored}/note.md\n", encoding="utf-8"
        )
        document = self.classified(source)
        self.assertIn("cited", self.entry(document, "committed")["reasons"])
        self.assertIn("cited", self.entry(document, "untracked")["reasons"])
        self.assertIn("cited", self.entry(document, "modified")["reasons"])
        self.assertNotIn("cited", self.entry(document, "ignored")["reasons"])

    def test_dirty_clone_adds_unregenerable_checkout_reason(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "dirty")
        checkout = clone(source, run / "clone")
        (checkout / "tracked.txt").write_text("dirty\n", encoding="utf-8")
        entry = self.entry(self.classified(), "dirty")
        self.assertIn("unregenerable-checkout", entry["reasons"])

    def test_clone_with_local_only_commit_is_unregenerable(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "local-only")
        checkout = clone(source, run / "clone")
        (checkout / "local.txt").write_text("local\n", encoding="utf-8")
        git(checkout, "add", "local.txt")
        git(checkout, "commit", "--quiet", "-m", "local-only")
        entry = self.entry(self.classified(), "local-only")
        self.assertIn("unregenerable-checkout", entry["reasons"])

    def test_patch_equivalent_clone_commit_is_unregenerable(self) -> None:
        source = repository(self.base / "source")
        base = git(source, "rev-parse", "HEAD")
        (source / "tracked.txt").write_text("source change\n", encoding="utf-8")
        git(source, "commit", "--quiet", "-am", "source change")
        source_change = git(source, "rev-parse", "HEAD")
        time.sleep(1.1)
        run = make_run(self.root, "patch-equivalent")
        checkout = clone(source, run / "clone")
        git(checkout, "checkout", "--quiet", "--detach", base)
        git(checkout, "cherry-pick", "--quiet", source_change)
        self.assertNotEqual(git(checkout, "rev-parse", "HEAD"), source_change)
        entry = self.entry(self.classified(), "patch-equivalent")
        self.assertIn("unregenerable-checkout", entry["reasons"])

    def test_locked_worktree_is_unregenerable(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "locked")
        worktree(source, run / "wt", locked=True)
        entry = self.entry(self.classified(), "locked")
        self.assertIn("unregenerable-checkout", entry["reasons"])

    def test_checkout_without_resolvable_source_is_unregenerable(self) -> None:
        run = make_run(self.root, "no-source")
        checkout = run / "checkout"
        checkout.mkdir()
        git(checkout, "init", "--quiet", "-b", "main")
        (checkout / "tracked.txt").write_text("standalone\n", encoding="utf-8")
        git(checkout, "add", "tracked.txt")
        git(checkout, "commit", "--quiet", "-m", "standalone")
        entry = self.entry(self.classified(), "no-source")
        self.assertIn("unregenerable-checkout", entry["reasons"])

    def test_a_clone_tag_the_source_holds_costs_no_containment_query(self) -> None:
        source = repository(self.base / "source")
        for index in range(20):
            git(source, "tag", f"release-{index}")
        run = make_run(self.root, "tagged-clone")
        clone(source, run / "clone")
        original_git = subject._git
        calls: list[tuple[Path, tuple[str, ...]]] = []
        source_tip_reads: list[tuple[str, ...]] = []

        def counted_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
            if "--contains" in args:
                calls.append((cwd, args))
            if cwd == source and args == (
                "for-each-ref",
                "--format=%(objectname)",
            ):
                source_tip_reads.append(args)
            return original_git(cwd, *args)

        with patch.object(subject, "_git", side_effect=counted_git):
            document = self.classified(source)

        entry = self.entry(document, "tagged-clone")
        self.assertEqual(calls, [])
        self.assertEqual(len(source_tip_reads), 1)
        self.assertEqual(entry["status"], "prunable")
        self.assertEqual(entry["reasons"], [])

    def test_clone_distinct_non_tip_head_and_branch_cost_two_contains_queries(
        self,
    ) -> None:
        source, commits = self.three_commit_repository()
        checkout = clone(source, self.root / "clone")
        git(checkout, "checkout", "--quiet", "--detach", commits[0])
        git(checkout, "branch", "other", commits[1])

        info, contains = self.checkout_info_with_contains(checkout)

        self.assertEqual(len(contains), 2)
        self.assertTrue(info["regenerable"])

    def test_clone_same_non_tip_head_and_branch_cost_one_contains_query(self) -> None:
        source, commits = self.three_commit_repository()
        checkout = clone(source, self.root / "clone")
        git(checkout, "checkout", "--quiet", "--detach", commits[0])
        git(checkout, "branch", "other", commits[0])

        info, contains = self.checkout_info_with_contains(checkout)

        self.assertEqual(len(contains), 1)
        self.assertTrue(info["regenerable"])

    def test_annotated_tag_copied_from_source_costs_no_contains_query(self) -> None:
        source = repository(self.base / "source")
        git(source, "tag", "-a", "release", "-m", "release")
        checkout = clone(source, self.root / "clone")

        info, contains = self.checkout_info_with_contains(checkout)

        self.assertEqual(contains, [])
        self.assertTrue(info["regenerable"])

    def test_a_local_tag_on_a_local_commit_is_unregenerable_though_head_is_a_tip(
        self,
    ) -> None:
        source, commits = self.three_commit_repository()
        run = make_run(self.root, "local-tag")
        checkout = clone(source, run / "clone")
        git(checkout, "switch", "--quiet", "-c", "local-only")
        (checkout / "local.txt").write_text("local\n", encoding="utf-8")
        git(checkout, "add", "local.txt")
        git(checkout, "commit", "--quiet", "-m", "local-only")
        git(checkout, "tag", "local-only-tag")
        git(checkout, "checkout", "--quiet", "--detach", commits[2])

        info, contains = self.checkout_info_with_contains(checkout)

        self.assertEqual(git(checkout, "rev-parse", "HEAD"), commits[2])
        self.assertEqual(len(contains), 1)
        self.assertFalse(info["regenerable"])

    def test_failed_source_tip_read_keeps_clone_unregenerable(self) -> None:
        source = repository(self.base / "source")
        checkout = clone(source, self.root / "clone")
        original_git = subject._git
        contains: list[tuple[Path, tuple[str, ...]]] = []

        def failing_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
            if "--contains" in args:
                contains.append((cwd, args))
            if cwd == source and args == (
                "for-each-ref",
                "--format=%(objectname)",
            ):
                return subprocess.CompletedProcess(["git", *args], 1, "", "failed")
            return original_git(cwd, *args)

        with patch.object(subject, "_git", side_effect=failing_git):
            info = subject._checkout_info(checkout)

        self.assertFalse(info["regenerable"])
        self.assertEqual(contains, [])

    def test_clone_remote_tracking_refs_are_not_containment_queries(self) -> None:
        source, commits = self.three_commit_repository()
        checkout = clone(source, self.root / "clone")
        git(checkout, "update-ref", "refs/remotes/origin/older", commits[0])

        info, contains = self.checkout_info_with_contains(checkout)

        self.assertEqual(contains, [])
        self.assertTrue(info["regenerable"])

    def test_worktree_head_still_costs_one_containment_query(self) -> None:
        source = repository(self.base / "source")
        checkout = worktree(source, self.root / "worktree")

        info, contains = self.checkout_info_with_contains(checkout)

        self.assertEqual(len(contains), 1)
        self.assertTrue(info["regenerable"])

    def test_closed_marker_requires_exact_line_in_every_state_file(self) -> None:
        run = make_run(self.root, "mixed")
        (run / "RESUME-1.0.md").write_text(
            " Evidence status: closed\n", encoding="utf-8"
        )
        self.assertFalse(subject.closed_state(run))
        entry = self.entry(self.classified(), "mixed")
        self.assertEqual(entry["reasons"], ["active-state"])

    def test_a_committed_citation_frees_a_repo_clone_even_in_a_live_run(self) -> None:
        source = repository(self.base / "source")
        other = repository(self.base / "other")
        run = make_run(self.root, "live", state="active")
        target = clone(source, run / "outcome-target-1")
        clone(source, run / "outcome-target-2")
        foreign = clone(other, run / "foreign")
        held = clone(source, run / "held")
        cited_worktree = worktree(source, run / "worktrees" / "A")
        cite(source, target, foreign, held, cited_worktree)

        entry = self.entry(
            self.classified(source, process_paths=[str(held / "tracked.txt")]),
            "live",
        )

        self.assertEqual(entry["reasons"], ["active-state", "cited", "open-handle"])
        self.assertEqual(
            [item["path"] for item in entry["prunable"]],
            [str(target.relative_to(self.root))],
        )

    def test_cited_whole_run_returns_only_clean_uncited_checkouts(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "cited-whole")
        named_path = run / "clones" / "named"
        (source / "citations.md").write_text(
            f"whole run {run}/\n",
            encoding="utf-8",
        )
        git(source, "add", "citations.md")
        git(source, "commit", "--quiet", "-m", "cite run and clone")
        (source / "draft.md").write_text(
            f"checkout path {named_path}/tracked.txt\n", encoding="utf-8"
        )
        first = clone(source, run / "clones" / "free")
        named = clone(source, named_path)
        worktree_path = worktree(source, run / "worktrees" / "A")
        entry = self.entry(self.classified(source), "cited-whole")
        self.assertEqual(entry["reasons"], ["cited"])
        self.assertEqual(
            {(item["path"], item["kind"]) for item in entry["prunable"]},
            {
                (str(first.relative_to(self.root)), "clone"),
                (str(worktree_path.relative_to(self.root)), "worktree"),
            },
        )
        self.assertNotIn(
            str(named.relative_to(self.root)),
            {item["path"] for item in entry["prunable"]},
        )

    def test_a_clone_another_kept_clone_borrows_from_is_never_free(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "borrowed")
        target = clone(source, run / "target")
        dirty = clone(target, run / "dirty")
        (dirty / "tracked.txt").write_text("dirty\n", encoding="utf-8")
        free = clone(source, run / "free")

        entry = self.entry(self.classified(), "borrowed")

        self.assertEqual(entry["status"], "keep")
        self.assertEqual(
            entry["reasons"], ["borrowed-checkout", "unregenerable-checkout"]
        )
        self.assertEqual(
            [item["path"] for item in entry["prunable"]],
            [str(free.relative_to(self.root))],
        )
        self.assertNotIn(
            str(target.relative_to(self.root)),
            {item["path"] for item in entry["prunable"]},
        )
        self.assertTrue(target.exists())

    def test_a_control_clone_goes_with_the_committed_clone_it_chains_to(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "live", state="active")
        target = clone(source, run / "outcome-target-1")
        sibling_target = clone(source, run / "outcome-target-2")
        held_target = clone(source, run / "outcome-target-3")
        lost_target = clone(source, run / "outcome-target-4")
        chain_rc = clone(target, run / "records" / "outcome-1" / "rc")
        chain_ctl = clone(chain_rc, run / "records" / "outcome-1" / "ctl")
        sibling_rc = clone(sibling_target, run / "records" / "outcome-2" / "rc")
        dirty_gc = clone(sibling_target, run / "records" / "outcome-2" / "gc")
        (dirty_gc / "tracked.txt").write_text("dirty\n", encoding="utf-8")
        held_rc = clone(held_target, run / "records" / "outcome-3" / "rc")

        git(lost_target, "switch", "--quiet", "-c", "lost-only")
        (lost_target / "lost.txt").write_text("lost\n", encoding="utf-8")
        git(lost_target, "add", "lost.txt")
        git(lost_target, "commit", "--quiet", "-m", "lost head")
        lost_head = git(lost_target, "rev-parse", "HEAD")
        git(lost_target, "switch", "--quiet", "main")
        git(lost_target, "branch", "--quiet", "-D", "lost-only")
        git(lost_target, "update-ref", "refs/remotes/origin/lost", lost_head)
        lost_rc = clone(lost_target, run / "records" / "outcome-4" / "rc")
        git(lost_rc, "checkout", "--quiet", "--detach", lost_head)
        cite(source, target, sibling_target, held_target, lost_target)

        entry = self.entry(
            self.classified(source, process_paths=[str(held_rc / "tracked.txt")]),
            "live",
        )
        paths = [item["path"] for item in entry["prunable"]]
        chain_order = [
            str(chain_ctl.relative_to(self.root)),
            str(chain_rc.relative_to(self.root)),
            str(target.relative_to(self.root)),
        ]

        self.assertEqual(entry["status"], "keep")
        self.assertEqual(
            entry["reasons"],
            [
                "active-state",
                "borrowed-checkout",
                "cited",
                "open-handle",
                "unregenerable-checkout",
            ],
        )
        self.assertEqual(
            set(paths),
            {
                *chain_order,
                str(sibling_rc.relative_to(self.root)),
            },
        )
        self.assertEqual(len(paths), len(set(paths)))
        self.assertEqual([path for path in paths if path in chain_order], chain_order)

    def test_a_run_whose_borrowers_all_go_stays_prunable_whole(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "all-go")
        target = clone(source, run / "target")
        clone(target, run / "borrower")

        entry = self.entry(self.classified(), "all-go")

        self.assertEqual(entry["status"], "prunable")
        self.assertEqual(entry["reasons"], [])

    def test_borrowed_source_protection_propagates_through_checkout_chains(
        self,
    ) -> None:
        source = repository(self.base / "source")
        run_a = make_run(self.root, "a")
        run_b = make_run(self.root, "b")
        run_c = make_run(self.root, "c")
        checkout_a = clone(source, run_a / "checkout")
        checkout_b = clone(checkout_a, run_b / "checkout")
        checkout_c = clone(checkout_b, run_c / "checkout")
        (checkout_c / "tracked.txt").write_text("dirty\n", encoding="utf-8")

        document = self.classified()

        for name in ("a", "b"):
            with self.subTest(run=name):
                entry = self.entry(document, name)
                self.assertEqual(entry["status"], "keep")
                self.assertEqual(entry["reasons"], ["borrowed-checkout"])

    def test_a_surviving_worktree_keeps_the_checkout_it_uses_as_source(self) -> None:
        source = repository(self.base / "source")
        target_run = make_run(self.root, "target")
        target = clone(source, target_run / "clone")
        borrower_run = make_run(self.root, "borrower", state="active")
        worktree(target, borrower_run / "worktree")

        entry = self.entry(self.classified(), "target")

        self.assertEqual(entry["status"], "keep")
        self.assertEqual(entry["reasons"], ["borrowed-checkout"])

    def test_borrowed_source_is_kept_by_classify_list_and_prune(self) -> None:
        source = repository(self.base / "source")
        target_run = make_run(self.root, "target-run")
        target = clone(source, target_run / "target")
        borrower_run = make_run(self.root, "borrower-run")
        dirty = clone(target, borrower_run / "dirty")
        (dirty / "tracked.txt").write_text("dirty\n", encoding="utf-8")

        classified = self.entry(self.classified(), "target-run")
        list_status, listed = self.main("list", "--root", self.root, "--repo", source)
        pruned = subject.prune(
            [self.root], [source], apply=True, process_table_reader=list
        )
        listed_target = self.entry(json.loads(listed), "target-run")

        self.assertEqual(classified["reasons"], ["borrowed-checkout"])
        self.assertEqual(list_status, 0)
        self.assertEqual(listed_target["reasons"], ["borrowed-checkout"])
        self.assertEqual(pruned["removed"], [])
        self.assertTrue(target.exists())

    def test_sweep_preserves_source_for_borrower_kept_only_by_sweep(self) -> None:
        source = repository(self.base / "source")
        attributed = make_run(self.root, "attributed")
        (attributed / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        target = clone(source, attributed / "target")
        borrower_run = make_run(self.root, "borrower")
        borrower = clone(target, borrower_run / "rehearsal")

        dry = subject.sweep(source, [self.root], process_table_reader=list)
        applied = subject.sweep(
            source, [self.root], apply=True, process_table_reader=list
        )

        for result in (dry, applied):
            evidence = next(
                step for step in result["steps"] if step["name"] == "evidence-runs"
            )
            removed = {(row["path"], row["kind"]) for row in evidence["removed"]}
            kept = {row["run"]: row["reasons"] for row in evidence["kept"]}
            self.assertNotIn(("attributed", "run"), removed)
            self.assertNotIn(("attributed/target", "clone"), removed)
            self.assertEqual(kept["attributed"], ["borrowed-checkout"])
            self.assertEqual(kept["borrower"], ["unattributed"])
        self.assertTrue(target.exists())
        self.assertEqual(
            git(borrower, "rev-parse", "HEAD"), git(target, "rev-parse", "HEAD")
        )

    def test_prune_dry_run_exits_zero_without_changing_files_or_registrations(
        self,
    ) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "free")
        worktree(source, run / "worktrees" / "A")
        before = (file_digest(self.root), registrations(source))
        status, output = self.main("prune", "--root", self.root, "--repo", source)
        after = (file_digest(self.root), registrations(source))
        self.assertEqual(status, 0)
        self.assertFalse(json.loads(output)["applied"])
        self.assertEqual(before, after)

    def test_removal_record_writer_writes_two_units_to_one_top_level_file(self) -> None:
        removed = [
            {"path": "run", "kind": "run", "bytes": 11},
            {
                "path": "run/wt",
                "kind": "worktree",
                "bytes": 7,
                "head": "a" * 40,
                "source": str(self.base),
            },
        ]
        path = subject._removal_record(self.root, removed)
        self.assertEqual(path.parent, self.root)
        self.assertTrue(path.name.startswith("removal-"))
        self.assertEqual(
            json.loads(path.read_text(encoding="utf-8")), {"removed": removed}
        )

    def test_apply_removes_worktree_through_source_keeps_locked_and_records_preapply_metadata(
        self,
    ) -> None:
        source = repository(self.base / "source")
        removed_run = make_run(self.root, "removed")
        free_worktree = worktree(source, removed_run / "worktrees" / "A")
        locked_run = make_run(self.root, "locked")
        locked_worktree = worktree(source, locked_run / "worktrees" / "B", locked=True)
        head = git(free_worktree, "rev-parse", "HEAD")
        checkout_bytes = subject.regular_bytes(free_worktree)
        run_bytes = subject.regular_bytes(removed_run)
        status, output = self.main(
            "prune", "--root", self.root, "--repo", source, "--apply"
        )
        self.assertEqual(status, 0)
        self.assertFalse(removed_run.exists())
        self.assertFalse(free_worktree.exists())
        self.assertTrue(locked_worktree.exists())
        worktrees = registrations(source)
        self.assertNotIn(str(free_worktree), worktrees)
        self.assertIn(str(locked_worktree), worktrees)
        record = next(self.root.glob("removal-*.json"))
        removed = json.loads(record.read_text(encoding="utf-8"))["removed"]
        by_key = {(item["path"], item["kind"]): item for item in removed}
        run_item = by_key[("removed", "run")]
        checkout_item = by_key[("removed/worktrees/A", "worktree")]
        self.assertEqual(run_item["bytes"], run_bytes)
        self.assertEqual(checkout_item["bytes"], checkout_bytes)
        self.assertEqual(checkout_item["head"], head)
        self.assertEqual(Path(checkout_item["source"]).resolve(), source.resolve())
        printed = {
            (item["path"], item["kind"]) for item in json.loads(output)["removed"]
        }
        self.assertEqual(printed, set(by_key))

    def test_apply_removes_symlink_without_touching_outside_target_and_second_apply_is_idle(
        self,
    ) -> None:
        source = repository(self.base / "source")
        sentinel = self.outside / "sentinel.txt"
        sentinel.write_text("outside\n", encoding="utf-8")
        run = make_run(self.root, "free")
        (run / "outside-link").symlink_to(self.outside, target_is_directory=True)
        before = file_digest(self.outside)
        first, _ = self.main("prune", "--root", self.root, "--repo", source, "--apply")
        records_after_first = sorted(
            path.name for path in self.root.glob("removal-*.json")
        )
        kept = file_digest(self.root)
        second, _ = self.main("prune", "--root", self.root, "--repo", source, "--apply")
        self.assertEqual((first, second), (0, 0))
        self.assertFalse(run.exists())
        self.assertEqual(file_digest(self.outside), before)
        self.assertEqual(file_digest(self.root), kept)
        self.assertEqual(
            sorted(path.name for path in self.root.glob("removal-*.json")),
            records_after_first,
        )

    def test_close_marks_every_state_file_once_creates_missing_state_and_is_idempotent(
        self,
    ) -> None:
        source = repository(self.base / "source")
        waves = self.base / "waves"
        waves.mkdir()
        run = make_run(self.root, "cycle", state="none")
        (run / "RESUME-1.md").write_text("# Resume\n", encoding="utf-8")
        (run / "RESUME-2.md").write_text(
            f"{subject.CLOSED}\nexisting\n", encoding="utf-8"
        )
        resume = self.base / "complete.json"
        resume.write_text(
            json.dumps({"schema": "round-close-resume-v1", "cycle_complete": True}),
            encoding="utf-8",
        )
        command = (
            "close",
            run,
            "--resume",
            resume,
            "--repo",
            source,
            "--waves-root",
            waves,
        )
        first = self.invoke(*command)
        self.assertEqual(first.returncode, 0, first.stderr)
        for state in (run / "RESUME-1.md", run / "RESUME-2.md"):
            self.assertEqual(
                state.read_text(encoding="utf-8").splitlines().count(subject.CLOSED), 1
            )
        before_repeat = file_digest(run)
        repeated = self.invoke(*command)
        self.assertEqual(repeated.returncode, 0, repeated.stderr)
        self.assertEqual(file_digest(run), before_repeat)

    def test_close_creates_state_when_run_has_no_state_files(self) -> None:
        source = repository(self.base / "source")
        waves = self.base / "waves"
        waves.mkdir()
        run = make_run(self.root, "empty", state="none")
        resume = self.base / "complete.json"
        resume.write_text(
            json.dumps({"schema": "round-close-resume-v1", "cycle_complete": True})
        )
        result = self.invoke(
            "close", run, "--resume", resume, "--repo", source, "--waves-root", waves
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (run / "STATE.md").read_text(encoding="utf-8"), subject.CLOSED + "\n"
        )

    def test_close_refuses_incomplete_wrong_schema_malformed_and_unreadable_records_unchanged(
        self,
    ) -> None:
        source = repository(self.base / "source")
        waves = self.base / "waves"
        waves.mkdir()
        cases = {
            "blocked": json.dumps(
                {"schema": "round-close-resume-v1", "cycle_complete": False}
            ),
            "wrong": json.dumps(
                {"schema": "round-close-resume-v0", "cycle_complete": True}
            ),
            "malformed": "cycle_complete: true\n",
        }
        for name, payload in cases.items():
            run = make_run(self.root, name, state="active")
            record = self.base / f"{name}.json"
            record.write_text(payload, encoding="utf-8")
            before = file_digest(run)
            result = self.invoke(
                "close",
                run,
                "--resume",
                record,
                "--repo",
                source,
                "--waves-root",
                waves,
            )
            self.assertNotEqual(result.returncode, 0, name)
            self.assertEqual(file_digest(run), before, name)
        missing_run = make_run(self.root, "unreadable", state="active")
        before = file_digest(missing_run)
        result = self.invoke(
            "close",
            missing_run,
            "--resume",
            self.base / "missing.json",
            "--repo",
            source,
            "--waves-root",
            waves,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(file_digest(missing_run), before)

    def test_close_without_a_complete_cycle_names_the_operator_close_line(self) -> None:
        source = repository(self.base / "source")
        run = self.root / "blocked"
        run.mkdir()
        resume_state = run / "RESUME-16.11.0.md"
        resume_state.write_text("# Resume\n", encoding="utf-8")
        record = self.base / "incomplete.json"
        record.write_text(
            json.dumps({"schema": "round-close-resume-v1", "cycle_complete": False}),
            encoding="utf-8",
        )
        refusal = (
            "resume record does not report cycle_complete true; a cycle that ended "
            "BLOCKED, by an operator decision or before 16.7.0 is closed by the "
            'operator appending the line "Evidence status: closed" to each of the '
            "run's state files (STATE.md and every RESUME*.md; a run with none takes "
            "a STATE.md holding the line) (operator-findings-20261023-2127 C-01)"
        )

        before = file_digest(run)
        with self.assertRaises(RuntimeError) as raised:
            subject.close(run, record, source)
        self.assertEqual(str(raised.exception), refusal)
        self.assertEqual(file_digest(run), before)
        self.assertFalse((run / "STATE.md").exists())

        result = self.invoke("close", run, "--resume", record, "--repo", source)

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, f"EVIDENCE_RETENTION: {refusal}\n")
        self.assertEqual(file_digest(run), before)
        self.assertFalse((run / "STATE.md").exists())

        with resume_state.open("a", encoding="utf-8") as state:
            state.write(f"{subject.CLOSED}\n")
        (run / "STATE.md").write_text(f"# Run\n{subject.CLOSED}\n", encoding="utf-8")
        self.assertTrue(subject.closed_state(run))

    def test_default_roots_list_both_homes_and_explicit_root_replaces_them(
        self,
    ) -> None:
        home = self.home
        share = home / ".local" / "share" / "plumbrule"
        evidence = share / "delivery-evidence"
        waves = share / "waves"
        source = repository(self.base / "source")
        project = subject.work_root(source)
        project_evidence = project / "evidence"
        project_waves = project / "waves"
        project_evidence.mkdir(parents=True)
        project_waves.mkdir()
        evidence.mkdir(parents=True)
        waves.mkdir()
        make_run(project_evidence, "project-evidence", state="none")
        make_run(project_waves, "project-wave", state="none")
        make_run(evidence, "evidence-run", state="none")
        make_run(waves, "wave-run", state="none")
        roots = (project_evidence, project_waves, evidence, waves)
        with patch.object(subject, "DEFAULT_ROOTS", roots):
            status, output = self.main("list")
        self.assertEqual(status, 0)
        document = json.loads(output)
        found = {(entry["name"], entry["root"]) for entry in document["runs"]}
        self.assertEqual(
            found,
            {
                ("project-evidence", str(project_evidence)),
                ("project-wave", str(project_waves)),
                ("evidence-run", str(evidence)),
                ("wave-run", str(waves)),
            },
        )
        explicit = self.base / "explicit"
        explicit.mkdir()
        make_run(explicit, "only-run", state="none")
        replaced_status, replaced_output = self.main(
            "list", "--root", explicit, "--repo", source
        )
        self.assertEqual(replaced_status, 0)
        self.assertEqual(json.loads(replaced_output)["roots"], [str(explicit)])
        self.assertEqual(
            [
                (entry["name"], entry["root"])
                for entry in json.loads(replaced_output)["runs"]
            ],
            [("only-run", str(explicit))],
        )

    def test_missing_default_roots_produce_empty_list(self) -> None:
        share = self.home / ".local" / "share" / "plumbrule"
        with patch.object(
            subject,
            "DEFAULT_ROOTS",
            (share / "delivery-evidence", share / "waves"),
        ):
            status, output = self.main("list")
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output)["runs"], [])

    def test_default_list_reads_root_evidence_and_dry_prune_preserves_legacy_run(
        self,
    ) -> None:
        source = repository(self.base / "source")
        result = self.invoke("root", "evidence", "cycle", cwd=source, home=self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        cycle = Path(result.stdout.strip())
        (cycle / "STATE.md").write_text(
            f"# Cycle\n{subject.CLOSED}\n", encoding="utf-8"
        )
        legacy_evidence = (
            self.home / ".local" / "share" / "plumbrule" / "delivery-evidence"
        )
        legacy = make_run(legacy_evidence, "legacy-run")
        before = file_digest(legacy)

        legacy_share = self.home / ".local" / "share" / "plumbrule"
        previous = Path.cwd()
        try:
            os.chdir(source)
            with patch.object(subject, "SHARE", legacy_share):
                listed_status, listed_output = self.main("list", "--repo", source)
                planned_status, planned_output = self.main("prune", "--repo", source)
        finally:
            os.chdir(previous)
        self.assertEqual(listed_status, 0, listed_output)
        runs = {(row["root"], row["name"]) for row in json.loads(listed_output)["runs"]}
        self.assertIn((str(cycle.parent), "cycle"), runs)
        self.assertIn((str(legacy_evidence), "legacy-run"), runs)
        self.assertEqual(planned_status, 0, planned_output)
        self.assertEqual(file_digest(legacy), before)

    def test_list_repo_roots_are_ordered_and_deduplicate_shared_work_root(self) -> None:
        source = repository(self.base / "source")
        linked = worktree(source, self.base / "linked")
        with patch.object(subject, "classify", return_value={"runs": []}) as classify:
            status, _ = self.main("list", "--repo", source, "--repo", linked)

        project_root = subject.work_root(source)
        expected = (
            project_root / "evidence",
            project_root / "waves",
            subject.SHARE / "delivery-evidence",
            subject.SHARE / "waves",
        )
        self.assertEqual(status, 0)
        self.assertEqual(classify.call_args.args, (expected, [source, linked]))

    def test_list_repo_roots_follow_repo_not_cwd_and_deduplicate_shared_work_root(
        self,
    ) -> None:
        source = repository(self.base / "source")
        linked = worktree(source, self.base / "linked")
        binary_directory = self.stub_lsof()

        with patch.dict(
            os.environ,
            {"PATH": f"{binary_directory}{os.pathsep}{os.environ['PATH']}"},
        ):
            result = self.invoke(
                "list",
                "--repo",
                source,
                "--repo",
                linked,
                cwd=self.outside,
                home=self.home,
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        project_root = subject.work_root(source)
        legacy_share = self.home / ".local" / "share" / "plumbrule"
        self.assertEqual(
            json.loads(result.stdout)["roots"],
            [
                str(project_root / "evidence"),
                str(project_root / "waves"),
                str(legacy_share / "delivery-evidence"),
                str(legacy_share / "waves"),
            ],
        )

    def test_sweep_main_uses_repo_roots_when_cwd_is_outside_repo(self) -> None:
        source = repository(self.base / "source")
        previous = Path.cwd()
        try:
            os.chdir(self.outside)
            with patch.object(subject, "sweep", return_value={"roots": []}) as sweep:
                status, _ = self.main("sweep", "--repo", source)
        finally:
            os.chdir(previous)

        self.assertEqual(status, 0)
        self.assertEqual(sweep.call_args.args[1], subject._default_roots(source))

        explicit = self.base / "explicit"
        explicit.mkdir()
        with patch.object(subject, "sweep", return_value={"roots": []}) as sweep:
            explicit_status, _ = self.main(
                "sweep", "--repo", source, "--root", explicit
            )
        self.assertEqual(explicit_status, 0)
        self.assertEqual(sweep.call_args.args[1], [explicit])

    def test_sweep_function_defaults_to_repo_roots(self) -> None:
        source = repository(self.base / "source")
        legacy_share = self.home / ".local" / "share" / "plumbrule"
        with patch.object(subject, "SHARE", legacy_share):
            result = subject.sweep(source, process_table_reader=list)
            expected = subject._default_roots(source)

        self.assertEqual(
            result["roots"],
            [str(path.expanduser().resolve()) for path in expected],
        )

    def test_sweep_keeps_foreign_and_cited_runs_and_removes_only_safe_items(
        self,
    ) -> None:
        source = repository(self.base / "source")
        other = repository(self.base / "other")
        project_root = subject.work_root(source)
        project_evidence = project_root / "evidence"
        project_waves = project_root / "waves"
        legacy_evidence = (
            self.home / ".local" / "share" / "plumbrule" / "delivery-evidence"
        )
        legacy_waves = self.home / ".local" / "share" / "plumbrule" / "waves"
        for root in (project_evidence, project_waves, legacy_evidence, legacy_waves):
            root.mkdir(parents=True, exist_ok=True)

        foreign = make_run(legacy_evidence, "foreign-run")
        (foreign / "launch-input.json").write_text(
            json.dumps({"root": str(other)}) + "\n", encoding="utf-8"
        )
        (other / "report.md").write_text(f"Evidence: {foreign}\n", encoding="utf-8")
        git(other, "add", "report.md")
        git(other, "commit", "--quiet", "-m", "cite foreign evidence")

        foreign_worktree_run = make_run(legacy_waves, "foreign-worktree")
        (foreign_worktree_run / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        foreign_checkout = worktree(
            other, foreign_worktree_run / "worktrees" / "consumer"
        )

        unattributed = make_run(legacy_evidence, "unattributed-run")
        cited = make_run(legacy_evidence, "cited-run")
        (cited / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        (source / "citations.md").write_text(f"Evidence: {cited}\n", encoding="utf-8")
        git(source, "add", "citations.md")
        git(source, "commit", "--quiet", "-m", "cite own evidence")
        linked = worktree(source, self.base / "linked-source")
        git(linked, "switch", "-c", "wip/identity-link")
        (linked / "linked.txt").write_text("linked\n", encoding="utf-8")
        git(linked, "add", "linked.txt")
        git(linked, "commit", "--quiet", "-m", "keep identity worktree")
        (cited / "clones").mkdir()
        clone(source, cited / "clones" / "loose")

        project_run = make_run(project_evidence, "project-run")
        user_file = source / "user-untracked.txt"
        user_file.write_bytes(b"keep this user file\n")
        user_bytes = user_file.read_bytes()
        other_files_before = file_digest(other)
        other_worktrees_before = registrations(other)

        status, output = self.main(
            "sweep",
            "--repo",
            source,
            "--root",
            project_evidence,
            "--root",
            project_waves,
            "--root",
            legacy_evidence,
            "--root",
            legacy_waves,
            "--apply",
        )
        self.assertEqual(status, 0, output)
        document = json.loads(output)
        evidence_step = next(
            step for step in document["steps"] if step["name"] == "evidence-runs"
        )
        removed = {
            (Path(row["root"]) / row["path"], row["kind"])
            for row in evidence_step["removed"]
        }
        self.assertEqual(
            removed,
            {
                (project_run, "run"),
                (cited / "clones" / "loose", "clone"),
            },
        )
        kept = {row["run"]: row["reasons"] for row in evidence_step["kept"]}
        self.assertEqual(
            set(kept),
            {"foreign-run", "foreign-worktree", "unattributed-run", "cited-run"},
        )
        self.assertTrue(all(kept.values()))
        self.assertIn("foreign-run", kept["foreign-run"])
        self.assertIn("foreign-worktree", kept["foreign-worktree"])
        self.assertIn("unattributed", kept["unattributed-run"])
        self.assertIn("cited", kept["cited-run"])
        self.assertTrue(foreign.exists())
        self.assertTrue(foreign_worktree_run.exists())
        self.assertTrue(unattributed.exists())
        self.assertTrue(cited.exists())
        self.assertFalse(project_run.exists())
        self.assertFalse((cited / "clones" / "loose").exists())
        self.assertEqual(foreign_checkout.exists(), True)
        self.assertEqual(user_file.read_bytes(), user_bytes)
        self.assertEqual(file_digest(other), other_files_before)
        self.assertEqual(registrations(other), other_worktrees_before)

    def test_sweep_names_why_it_frees_a_committed_clone_of_a_live_run(self) -> None:
        source = repository(self.base / "source")
        project_evidence = subject.work_root(source) / "evidence"
        project_evidence.mkdir(parents=True)
        run = make_run(project_evidence, "live", state="active")
        target = clone(source, run / "outcome-target-1")
        cite(source, target)

        status, output = self.main(
            "sweep", "--repo", source, "--root", project_evidence
        )

        self.assertEqual(status, 0, output)
        evidence = next(
            step
            for step in json.loads(output)["steps"]
            if step["name"] == "evidence-runs"
        )
        self.assertEqual(
            [(row["path"], row["reason"]) for row in evidence["removed"]],
            [
                (
                    "live/outcome-target-1",
                    "regenerable clone a committed artifact names",
                )
            ],
        )
        self.assertTrue(target.exists())

    def test_sweep_names_why_it_frees_a_chained_control_clone(self) -> None:
        source = repository(self.base / "source")
        project_evidence = subject.work_root(source) / "evidence"
        project_evidence.mkdir(parents=True)
        run = make_run(project_evidence, "live", state="active")
        target = clone(source, run / "outcome-target-1")
        control = clone(target, run / "records" / "outcome-1" / "rc")
        cite(source, target)

        status, output = self.main(
            "sweep", "--repo", source, "--root", project_evidence
        )

        self.assertEqual(status, 0, output)
        evidence = next(
            step
            for step in json.loads(output)["steps"]
            if step["name"] == "evidence-runs"
        )
        self.assertEqual(
            [(row["path"], row["reason"]) for row in evidence["removed"]],
            [
                (
                    "live/records/outcome-1/rc",
                    "clone whose source chain ends at a clone a committed artifact names",
                ),
                (
                    "live/outcome-target-1",
                    "regenerable clone a committed artifact names",
                ),
            ],
        )
        self.assertTrue(control.exists())

    def test_sweep_measures_bytes_only_for_what_it_removes(self) -> None:
        source = repository(self.base / "source")
        kept = make_run(self.root, "kept", state="active")
        (kept / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        clone(source, kept / "clone")
        gone = make_run(self.root, "gone")
        (gone / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        (gone / "payload.txt").write_bytes(b"removed bytes")
        original_bytes = subject.regular_bytes
        walked: list[tuple[Path, int]] = []

        def counted_bytes(path: Path) -> int:
            size = original_bytes(path)
            walked.append((path, size))
            return size

        with patch.object(subject, "regular_bytes", side_effect=counted_bytes):
            result = subject.sweep(source, [self.root], process_table_reader=list)

        evidence = next(
            step for step in result["steps"] if step["name"] == "evidence-runs"
        )
        self.assertEqual(walked, [(gone, walked[0][1])])
        self.assertEqual(
            [(row["path"], row["bytes"]) for row in evidence["removed"]],
            [("gone", walked[0][1])],
        )

    def test_sweep_walks_each_removal_once_and_never_walks_kept_checkouts(self) -> None:
        source = repository(self.base / "source")
        plain = make_run(self.root, "a-plain")
        (plain / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        cited = make_run(self.root, "b-cited")
        (cited / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        (source / "citations.md").write_text(f"Evidence: {cited}/\n", encoding="utf-8")
        git(source, "add", "citations.md")
        git(source, "commit", "--quiet", "-m", "cite run")
        free_clone = clone(source, cited / "clone")
        kept = make_run(self.root, "c-kept", state="active")
        for name in ("one", "two"):
            clone(source, kept / name)
        original_bytes = subject.regular_bytes
        walked: list[tuple[Path, int]] = []

        def counted_bytes(path: Path) -> int:
            size = original_bytes(path)
            walked.append((path, size))
            return size

        with patch.object(subject, "regular_bytes", side_effect=counted_bytes):
            result = subject.sweep(source, [self.root], process_table_reader=list)

        evidence = next(
            step for step in result["steps"] if step["name"] == "evidence-runs"
        )
        self.assertEqual(
            walked,
            [
                (plain, walked[0][1]),
                (free_clone, walked[1][1]),
            ],
        )
        self.assertEqual(
            [row["path"] for row in evidence["removed"]],
            ["a-plain", "b-cited/clone"],
        )

    def test_sweep_apply_records_bytes_before_removing_the_path(self) -> None:
        source = repository(self.base / "source")
        gone = make_run(self.root, "gone")
        (gone / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        (gone / "payload.txt").write_bytes(b"before removal")
        expected = subject.regular_bytes(gone)

        result = subject.sweep(
            source, [self.root], apply=True, process_table_reader=list
        )

        evidence = next(
            step for step in result["steps"] if step["name"] == "evidence-runs"
        )
        self.assertFalse(gone.exists())
        self.assertEqual(len(evidence["removed"]), 1)
        self.assertEqual(evidence["removed"][0]["bytes"], expected)
        self.assertIsInstance(evidence["removed"][0]["bytes"], int)

    def test_sweep_aborts_before_removal_if_a_planned_path_disappears(self) -> None:
        source = repository(self.base / "source")
        first = make_run(self.root, "a-first")
        second = make_run(self.root, "z-disappears")
        for run in (first, second):
            (run / "launch-input.json").write_text(
                json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
            )
        original_plan = subject._removal_plan

        def remove_after_planning(
            document: dict[str, object],
        ) -> dict[Path, list[dict[str, object]]]:
            plans = original_plan(document)
            shutil.rmtree(second)
            return plans

        stderr = io.StringIO()
        with (
            patch.object(subject, "_removal_plan", side_effect=remove_after_planning),
            patch.object(subject, "_apply_removal_plan") as apply_plan,
            redirect_stderr(stderr),
        ):
            status, _ = self.main(
                "sweep", "--repo", source, "--root", self.root, "--apply"
            )

        self.assertEqual(status, 1)
        self.assertTrue(
            stderr.getvalue().startswith(
                "EVIDENCE_RETENTION: cannot measure bytes for removal "
            )
        )
        self.assertTrue(first.exists())
        self.assertFalse(second.exists())
        apply_plan.assert_not_called()

    def test_a_directory_that_vanishes_mid_walk_does_not_end_the_sweep(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "live", state="active")
        (run / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        doomed = run / "close-round" / "final-clone" / "www" / "gradient"
        original = os.path.islink

        def vanish(path: str) -> bool:
            if Path(path) == doomed and doomed.exists():
                shutil.rmtree(doomed)
            return original(path)

        readings: list[object] = []
        stderr = io.StringIO()
        with (
            patch.object(subject.os.path, "islink", side_effect=vanish),
            redirect_stderr(stderr),
        ):
            for walk in (subject.checkouts, subject._declared_repositories):
                doomed.mkdir(parents=True, exist_ok=True)
                try:
                    readings.append(len(walk(run)))
                except OSError as error:
                    readings.append(type(error).__name__)
            doomed.mkdir(parents=True, exist_ok=True)
            status, _ = self.main("sweep", "--repo", source, "--root", self.root)

        self.assertEqual((readings, status, stderr.getvalue()), ([0, 1], 0, ""))

    def test_a_run_cited_on_a_linked_worktree_s_branch_is_not_removed(self) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "cited-on-branch")
        (run / "launch-input.json").write_text(
            json.dumps({"root": str(source)}) + "\n", encoding="utf-8"
        )
        linked = worktree(source, self.base / "linked-review")
        git(linked, "switch", "--quiet", "-c", "review")
        (linked / "report.md").write_text(
            f"Evidence: {run}/STATE.md\n", encoding="utf-8"
        )
        git(linked, "add", "report.md")
        git(linked, "commit", "--quiet", "-m", "cite the run on the review branch")

        entry = self.entry(self.classified(source), "cited-on-branch")
        status, output = self.main("sweep", "--repo", source, "--root", self.root)
        removed = [item["path"] for item in json.loads(output)["steps"][0]["removed"]]

        self.assertEqual(
            (entry["status"], entry["reasons"], status, removed),
            ("keep", ["cited"], 0, []),
        )

    def test_sweep_cli_runs_dry_with_filtered_repository_pythonpath(self) -> None:
        source = repository(self.base / "source")
        pythonpath = os.pathsep.join(
            entry
            for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep)
            if entry and Path(entry).resolve() != TOOL.parents[1]
        )
        environment = {
            **os.environ,
            "HOME": str(self.home),
            "PYTHONPATH": pythonpath,
        }
        git(source, "branch", "worktree-wf_dry", "main")
        result = subprocess.run(
            [sys.executable, str(TOOL), "sweep", "--repo", str(source)],
            cwd=source,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        document = json.loads(result.stdout)
        self.assertFalse(document["applied"])
        writer_step = next(
            step for step in document["steps"] if step["name"] == "writer-residue"
        )
        self.assertIn(
            "worktree-wf_dry", {row["identity"] for row in writer_step["removed"]}
        )
        self.assertIn(
            "worktree-wf_dry",
            git(
                source, "for-each-ref", "--format=%(refname:short)", "refs/heads/"
            ).splitlines(),
        )

    def test_sweep_without_root_reads_the_roots_of_its_repo_not_the_cwd(self) -> None:
        source = repository(self.base / "source")
        binary_directory = self.stub_lsof()
        pythonpath = os.pathsep.join(
            entry
            for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep)
            if entry and Path(entry).resolve() != TOOL.parents[1]
        )
        environment = {
            **os.environ,
            "HOME": str(self.home),
            "PYTHONPATH": pythonpath,
            "PATH": f"{binary_directory}{os.pathsep}{os.environ['PATH']}",
        }
        result = subprocess.run(
            [sys.executable, str(TOOL), "sweep", "--repo", str(source)],
            cwd=self.outside,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        document = json.loads(result.stdout)
        project_root = subject.work_root(source)
        self.assertEqual(
            document["roots"][:2],
            [str(project_root / "evidence"), str(project_root / "waves")],
        )
        self.assertFalse(document["applied"])

    def test_sweep_keeps_registered_worktrees_when_process_table_is_unreadable(
        self,
    ) -> None:
        source = repository(self.base / "source")
        protected = worktree(source, self.base / "protected")
        result = subject.sweep(
            source,
            (),
            apply=True,
            process_table_reader=lambda: None,
        )
        writer_step = next(
            step for step in result["steps"] if step["name"] == "writer-residue"
        )
        kept = {row["identity"]: row["reason"] for row in writer_step["kept"]}
        self.assertEqual(kept[str(protected)], "process-table-unreadable")
        self.assertIn(str(protected), registrations(source))

    def test_sweep_keeps_worktree_named_by_open_handle(self) -> None:
        source = repository(self.base / "source")
        protected = worktree(source, self.base / "protected")
        result = subject.sweep(
            source,
            (),
            apply=True,
            process_table_reader=lambda: [str(protected / "tracked.txt")],
        )
        writer_step = next(
            step for step in result["steps"] if step["name"] == "writer-residue"
        )
        kept = {row["identity"]: row["reason"] for row in writer_step["kept"]}
        self.assertEqual(kept[str(protected)], "open-handle")
        self.assertIn(str(protected), registrations(source))

    def test_sweep_keeps_current_unique_and_codex_residue_and_deletes_integrated_branch(
        self,
    ) -> None:
        source = repository(self.base / "source")
        base = git(source, "rev-parse", "HEAD")
        current = worktree(source, self.base / "current")
        swept_root = self.base / "swept-root"
        under_swept_root = worktree(source, swept_root / "registered")
        codex = self.base / "codex-worktree"
        git(source, "worktree", "add", "-b", "codex/z", str(codex), base)
        git(source, "branch", "worktree-wf_x", base)
        unique_path = self.base / "unique-worktree"
        git(source, "worktree", "add", "-b", "worktree-wf_y", str(unique_path), base)
        (unique_path / "unique.txt").write_text("unique\n", encoding="utf-8")
        git(unique_path, "add", "unique.txt")
        git(unique_path, "commit", "--quiet", "-m", "unique writer")
        git(source, "worktree", "remove", str(unique_path))
        (source / "advance.txt").write_text("main\n", encoding="utf-8")
        git(source, "add", "advance.txt")
        git(source, "commit", "--quiet", "-m", "advance main")

        previous = Path.cwd()
        try:
            os.chdir(current)
            status, output = self.main(
                "sweep",
                "--repo",
                source,
                "--root",
                swept_root,
                "--upstream",
                "main",
                "--apply",
            )
        finally:
            os.chdir(previous)
        self.assertEqual(status, 0, output)
        writer_step = next(
            step
            for step in json.loads(output)["steps"]
            if step["name"] == "writer-residue"
        )
        self.assertEqual(
            [(row["identity"], row["reason"]) for row in writer_step["removed"]],
            [("worktree-wf_x", "merged or patch-equivalent")],
        )
        kept = {row["identity"]: row["reason"] for row in writer_step["kept"]}
        self.assertEqual(kept["worktree-wf_y"], "unique")
        self.assertEqual(kept[str(current)], "current")
        self.assertEqual(kept[str(under_swept_root)], "swept-root")
        self.assertIn("parked", kept[str(codex)])
        branches = git(
            source, "for-each-ref", "--format=%(refname:short)", "refs/heads/"
        ).splitlines()
        self.assertNotIn("worktree-wf_x", branches)
        self.assertIn("worktree-wf_y", branches)
        self.assertIn("codex/z", branches)
        self.assertIn(str(current), registrations(source))
        self.assertIn(str(under_swept_root), registrations(source))

    def test_close_marks_only_matching_cycle_wave_runs_and_prunes_default_waves_root(
        self,
    ) -> None:
        home = self.home
        share = home / ".local" / "share" / "plumbrule"
        evidence = share / "delivery-evidence"
        legacy_waves = share / "waves"
        evidence.mkdir(parents=True)
        source = repository(self.base / "source")
        other = repository(self.base / "other")
        project_evidence = subject.work_path(source, "evidence")
        project_waves = subject.work_path(source, "waves")
        project_evidence.mkdir(parents=True)
        project_waves.mkdir()
        legacy_waves.mkdir()
        cycle = make_run(evidence, "cycle", state="none")
        (cycle / "RESUME-16.7.0.md").write_text("# Resume\n", encoding="utf-8")

        def wave_run(
            root: Path, name: str, repo: Path | None, guide: str | None
        ) -> Path:
            run = root / name
            run.mkdir()
            (run / "records").mkdir()
            (run / "records" / "collect.json").write_text("{}\n", encoding="utf-8")
            if repo is not None and guide is not None:
                (run / "launch-input.json").write_text(
                    json.dumps({"root": str(repo), "guide": guide}) + "\n",
                    encoding="utf-8",
                )
            return run

        first = wave_run(legacy_waves, "wave1-cycle", source, "docs/impl-guides/g1.md")
        first_worktree = worktree(source, first / "worktrees" / "A")
        second = wave_run(
            project_waves, "wave2-cycle", source, "docs/impl-guides/g2.md"
        )
        other_cycle = wave_run(
            project_waves, "wave1-other-cycle", source, "docs/impl-guides/other.md"
        )
        foreign = wave_run(
            legacy_waves, "wave1-foreign", other, "docs/impl-guides/g1.md"
        )
        legacy = wave_run(legacy_waves, "legacy-no-input", None, None)
        untouched = {run: file_digest(run) for run in (other_cycle, foreign, legacy)}
        resume = self.base / "complete.json"
        resume.write_text(
            json.dumps(
                {
                    "schema": "round-close-resume-v1",
                    "cycle_complete": True,
                    "guide": "docs/impl-guides/g2.md",
                    "guide_chain": [
                        {"guide": "docs/impl-guides/g1.md"},
                        {"guide": "docs/impl-guides/g2.md"},
                    ],
                }
            ),
            encoding="utf-8",
        )
        with patch.object(subject, "SHARE", share):
            close_status, close_output = self.main(
                "close", cycle, "--resume", resume, "--repo", source
            )
        self.assertEqual(close_status, 0, close_output)
        marked_files = {
            cycle: [cycle / "RESUME-16.7.0.md"],
            first: [first / "STATE.md"],
            second: [second / "STATE.md"],
        }
        for files in marked_files.values():
            for state in files:
                self.assertTrue(state.is_file())
                self.assertEqual(
                    state.read_text(encoding="utf-8")
                    .splitlines()
                    .count(subject.CLOSED),
                    1,
                )
        self.assertEqual({run: file_digest(run) for run in untouched}, untouched)
        before_apply = {
            path for root in (project_waves, legacy_waves) for path in root.iterdir()
        }
        with patch.object(subject, "SHARE", share):
            apply_status, apply_output = self.main("prune", "--repo", source, "--apply")
            self.assertEqual(apply_status, 0, apply_output)
        self.assertFalse(first.exists())
        self.assertFalse(second.exists())
        self.assertTrue(other_cycle.exists())
        self.assertTrue(foreign.exists())
        self.assertTrue(legacy.exists())
        wave_records = [
            path
            for root in (project_waves, legacy_waves)
            for path in root.iterdir()
            if path not in before_apply and path.name.startswith("removal-")
        ]
        self.assertEqual(len(wave_records), 2)
        removed = [
            item
            for record in wave_records
            for item in json.loads(record.read_text(encoding="utf-8"))["removed"]
        ]
        keys = {(item["path"], item["kind"]) for item in removed}
        self.assertEqual(
            keys,
            {
                ("wave1-cycle", "run"),
                ("wave2-cycle", "run"),
                ("wave1-cycle/worktrees/A", "worktree"),
            },
        )
        self.assertNotIn(str(first_worktree), registrations(source))
        for run in (other_cycle, foreign, legacy):
            self.assertEqual(file_digest(run), untouched[run])


class WorkRootResolverTests(unittest.TestCase):
    """v38 CR-02: one resolver places scratch under the primary checkout."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="work-root-test-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.primary = repository(self.base / "primary")
        package = self.primary / "tools"
        package.mkdir()
        (package / "__init__.py").write_text("", encoding="utf-8")
        shutil.copy2(TOOL, package / "evidence_retention.py")
        git(self.primary, "add", "tools")
        git(self.primary, "commit", "--quiet", "-m", "add retention CLI")
        self.linked = worktree(self.primary, self.base / "linked")
        self.home = self.base / "home"
        self.home.mkdir()
        self.work = self.primary / ".plumbrule" / "tmp.noindex"
        self.exclude = self.primary / ".git" / "info" / "exclude"

    def read_default_roots(
        self, cwd: Path, pythonpath: Path | None = None
    ) -> list[str]:
        environment = {
            **os.environ,
            "HOME": str(self.home),
            "PYTHONPATH": str(pythonpath) if pythonpath is not None else "",
        }
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "import json; from tools import evidence_retention as e; print(json.dumps([str(p) for p in e.DEFAULT_ROOTS]))",
            ],
            cwd=cwd,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_default_roots_follow_fixture_and_linked_checkout_without_writing(
        self,
    ) -> None:
        legacy = [
            str(self.home / ".local" / "share" / "plumbrule" / "delivery-evidence"),
            str(self.home / ".local" / "share" / "plumbrule" / "waves"),
        ]
        expected = [
            str(self.work / "evidence"),
            str(self.work / "waves"),
            *legacy,
        ]
        exclude_before = self.exclude.read_bytes()
        self.assertEqual(self.read_default_roots(self.primary), expected)
        self.assertEqual(self.read_default_roots(self.linked), expected)
        outside = self.base / "outside"
        outside.mkdir()
        self.assertEqual(self.read_default_roots(outside, self.primary), legacy)
        self.assertFalse(self.work.exists())
        self.assertEqual(self.exclude.read_bytes(), exclude_before)

    def test_project_waves_root_matches_wave_driver_records_default(self) -> None:
        from tools import wave_driver

        args = wave_driver._parser().parse_args(
            ["prepare", "guide.md", "1", "base", "--root", str(self.primary)]
        )
        self.assertIsNone(args.records_root)
        self.assertEqual(
            subject.work_path(self.primary, "waves"), wave_driver._records_root(args)
        )

    def test_linked_worktree_resolves_the_primary_work_root(self) -> None:
        expected = self.work / "scratch" / "x"
        self.assertEqual(subject.work_path(self.primary, "scratch", "x"), expected)
        self.assertEqual(subject.work_path(self.linked, "scratch", "x"), expected)
        self.assertEqual(subject.provision(self.linked, "scratch", "x"), expected)
        self.assertTrue(expected.is_dir())

    def test_pure_path_function_creates_nothing(self) -> None:
        before = file_digest(self.primary / ".git")
        subject.work_path(self.primary, "evidence", "run")
        self.assertFalse((self.primary / ".plumbrule").exists())
        self.assertEqual(file_digest(self.primary / ".git"), before)

    def test_exclude_line_is_appended_once_and_an_existing_line_is_untouched(
        self,
    ) -> None:
        subject.provision(self.primary, "scratch", "one")
        subject.provision(self.linked, "clones", "two")
        lines = self.exclude.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines.count(subject.EXCLUDE_LINE), 1)
        self.assertEqual(
            git(self.primary, "status", "--porcelain", "--untracked-files=all"), ""
        )

        carried = b"# kept\n/.plumbrule/tmp.noindex/\n# no final newline"
        self.exclude.write_bytes(carried)
        subject.provision(self.primary, "waves", "three")
        self.assertEqual(self.exclude.read_bytes(), carried)

    def test_missing_info_directory_is_created_and_a_partial_line_is_completed(
        self,
    ) -> None:
        shutil.rmtree(self.exclude.parent)
        subject.provision(self.primary, "worktrees", "a")
        self.assertEqual(self.exclude.read_bytes(), b"/.plumbrule/tmp.noindex/\n")
        self.exclude.write_bytes(b"*.log")
        subject.provision(self.primary, "worktrees", "a")
        self.assertEqual(
            self.exclude.read_bytes(), b"*.log\n/.plumbrule/tmp.noindex/\n"
        )

    def test_owner_must_be_one_path_component_and_kind_must_be_known(self) -> None:
        for owner in ("", ".", "..", "a/b", "/abs"):
            with self.subTest(owner=owner):
                with self.assertRaisesRegex(RuntimeError, "one path component"):
                    subject.work_path(self.primary, "scratch", owner)
                with self.assertRaisesRegex(RuntimeError, "one path component"):
                    subject.provision(self.primary, "scratch", owner)
        with self.assertRaisesRegex(RuntimeError, "unknown work-root kind"):
            subject.provision(self.primary, "cache", "x")
        self.assertFalse((self.primary / ".plumbrule").exists())

    def test_owner_less_provisions_are_fresh_and_distinct(self) -> None:
        first = subject.provision(self.primary, "scratch")
        second = subject.provision(self.linked, "scratch")
        self.assertNotEqual(first, second)
        for path in (first, second):
            self.assertTrue(path.is_dir())
            self.assertEqual(path.parent, self.work / "scratch")

    def test_root_cli_prints_the_provisioned_path_as_a_real_subprocess(
        self,
    ) -> None:
        environment = {
            **os.environ,
            "PYTHONPATH": os.pathsep.join(
                entry
                for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep)
                if entry and Path(entry).resolve() != TOOL.parents[1]
            ),
        }
        result = subprocess.run(
            [sys.executable, str(TOOL), "root", "scratch", "cli-owner"],
            cwd=self.linked,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f"{self.work / 'scratch' / 'cli-owner'}\n")
        self.assertTrue((self.work / "scratch" / "cli-owner").is_dir())
        refused = subprocess.run(
            [
                sys.executable,
                str(TOOL),
                "root",
                "scratch",
                "..",
                "--repo",
                str(self.primary),
            ],
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
        self.assertEqual(refused.returncode, 1)
        self.assertEqual(refused.stdout, "")
