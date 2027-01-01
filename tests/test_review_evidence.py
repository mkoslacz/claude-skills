"""Behavioural tests for `tools/review_evidence.py` (`IMPL-4`, `OP-04`).

The tool binds a review's comment measurements and four Karpathy judgments to one exact
committed Git diff. Every test below drives the public surface — `measure`,
`validate_record`, `extract_record`, `validate_report` and the in-process `main` — over a
disposable repository built here, never over this checkout, and every refusal is asserted
by the distinct reason the tool names. Removing the operative check for any one of them
turns its invalid control green, which is the falsification these controls exist for.
"""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from tools import review_evidence as rev

MOD_BASE = "import os\n\n\ndef f(x):\n    # short\n    return x + 1\n\n\nVALUE = 41\n"
MOD_HEAD = (
    "# module comment\n"
    "import os\n"
    "\n"
    "\n"
    "def f(x):\n"
    "    # short\n"
    "    return x + 1\n"
    "\n"
    "\n"
    "# why-block line A\n"
    "# why-block line B\n"
    "# why-block line C\n"
    "# why-block line D\n"
    "# why-block line E\n"
    "# why-block line F\n"
    "VALUE = 42\n"
)
NEW_SOURCE = "def helper(value):\n    return value * 2\n"
RENAMED_SOURCE = "def unchanged():\n    return None\n"


def _git(root: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *arguments],
        capture_output=True,
        check=True,
        text=True,
    ).stdout.strip()


def _commit(root: Path, message: str) -> str:
    _git(root, "add", "-A")
    _git(
        root,
        "-c",
        "user.name=Review Evidence Test",
        "-c",
        "user.email=review-evidence@example.invalid",
        "commit",
        "-qm",
        message,
    )
    return _git(root, "rev-parse", "HEAD")


def build_repository(root: Path) -> tuple[str, str]:
    """A base and a head that exercise modify, add, delete, rename and a non-source change."""

    _git(root, "init", "-q")
    (root / "mod.py").write_text(MOD_BASE, encoding="utf-8")
    (root / "gone.py").write_text("def gone():\n    return 0\n", encoding="utf-8")
    (root / "ren_old.py").write_text(RENAMED_SOURCE, encoding="utf-8")
    (root / "notes.md").write_text("# notes\n", encoding="utf-8")
    base = _commit(root, "base")
    (root / "mod.py").write_text(MOD_HEAD, encoding="utf-8")
    (root / "new.py").write_text(NEW_SOURCE, encoding="utf-8")
    (root / "gone.py").unlink()
    (root / "ren_old.py").rename(root / "ren_new.py")
    (root / "notes.md").write_text("# notes\n\nchanged\n", encoding="utf-8")
    head = _commit(root, "head")
    return base, head


def _per_path_blob(root: Path, commit: str, path: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), "show", f"{commit}:{path}"],
        capture_output=True,
        check=True,
    ).stdout


def _per_path_identity(root: Path, commit: str, path: str) -> dict[str, Any]:
    payload = _per_path_blob(root, commit, path)
    oid = subprocess.run(
        ["git", "-C", str(root), "rev-parse", f"{commit}:{path}"],
        capture_output=True,
        check=True,
        text=True,
        errors="surrogateescape",
    ).stdout.strip()
    return {
        "blob_oid": oid,
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def _per_path_measurement(root: Path, base: str, head: str) -> dict[str, Any]:
    """Reference the original per-path Git reads for the batch-measurement test."""

    base_sha = rev._commit(root, base, label="base")
    head_sha = rev._commit(root, head, label="head")
    changed = rev._changed_paths(root, base_sha, head_sha)
    for row in changed:
        old_path = row["old_path"]
        if old_path is not None:
            row["base"] = _per_path_identity(root, base_sha, str(old_path))
        if not str(row["status"]).startswith("D"):
            row["head"] = _per_path_identity(root, head_sha, str(row["path"]))

    sources: list[dict[str, Any]] = []
    for row in changed:
        path = str(row["path"])
        if row["head"] is None or Path(path).suffix.lower() not in rev.SOURCE_SUFFIXES:
            continue
        sources.append(
            {
                "path": path,
                "status": row["status"],
                "head": row["head"],
                "metrics": rev.source_metrics(
                    _per_path_blob(root, head_sha, path), path
                ),
            }
        )

    raw_paths = rev._git_bytes(
        root, "ls-tree", "-r", "-z", "--name-only", head_sha, "--"
    )
    tracked: list[dict[str, Any]] = []
    for item in raw_paths.split(b"\0"):
        if not item:
            continue
        path = item.decode("utf-8", "surrogateescape")
        if Path(path).suffix.lower() in rev.SOURCE_SUFFIXES:
            tracked.append(
                rev.source_metrics(_per_path_blob(root, head_sha, path), path)
            )
    return {
        "schema": rev.LEGACY_MEASUREMENT_SCHEMA,
        "base": base_sha,
        "head": head_sha,
        "changed_paths": changed,
        "changed_source": sources,
        "repository_distribution": rev._distribution(tracked),
    }


def _build_identity_repository(root: Path) -> tuple[str, str]:
    _git(root, "init", "-q")
    _git(root, "config", "core.symlinks", "true")
    (root / "seed.py").write_bytes(b"value = 0\n")
    seed = _commit(root, "seed")
    (root / "source with spaces.py").write_bytes(b"value = 1\n")
    (root / "source-link.py").symlink_to("target.py")
    (root / "gone source.py").write_bytes(b"value = 3\n")
    _git(root, "add", "-A")
    _git(root, "update-index", "--add", "--cacheinfo", f"160000,{seed},nested")
    _git(
        root,
        "-c",
        "user.name=Review Evidence Test",
        "-c",
        "user.email=review-evidence@example.invalid",
        "commit",
        "-qm",
        "base",
    )
    base = _git(root, "rev-parse", "HEAD")
    (root / "source with spaces.py").write_bytes(b"value = 4\n")
    (root / "gone source.py").unlink()
    _git(root, "add", "-A")
    blob = (
        subprocess.run(
            ["git", "-C", str(root), "hash-object", "-w", "--stdin"],
            input=b"# retained\nvalue = 2\n",
            capture_output=True,
            check=True,
        )
        .stdout.decode("ascii")
        .strip()
    )
    invalid_name = os.fsdecode(b"source-\xff.py")
    _git(root, "update-index", "--add", "--cacheinfo", f"100644,{blob},{invalid_name}")
    _git(root, "update-index", "--add", "--cacheinfo", f"160000,{base},nested")
    _git(
        root,
        "-c",
        "user.name=Review Evidence Test",
        "-c",
        "user.email=review-evidence@example.invalid",
        "commit",
        "-qm",
        "head",
    )
    head = _git(root, "rev-parse", "HEAD")
    return base, head


def _build_source_count_repository(root: Path, source_count: int) -> tuple[str, str]:
    _git(root, "init", "-q")
    for index in range(source_count):
        (root / f"source-{index}.py").write_text(f"value = {index}\n", encoding="utf-8")
    base = _commit(root, "base")
    (root / "source-0.py").write_text("value = -1\n", encoding="utf-8")
    head = _commit(root, "head")
    return base, head


def valid_record(root: Path, base: str, head: str) -> dict[str, Any]:
    """A record the tool accepts, built from its own measurement of the fixture diff."""

    measurement = rev.measure(root, base, head)
    metrics = {
        str(row["path"]): dict(row["metrics"]) for row in measurement["changed_source"]
    }
    block = dict(metrics["mod.py"]["longest_comment_block"])
    return {
        "schema": rev.RECORD_SCHEMA,
        "measurement": measurement,
        "judgments": [
            {
                "rule": "Think Before Coding",
                "subject": "mod.py why-block above VALUE",
                "decision": "pass",
                "evidence": "The why-block in mod.py states its assumption before VALUE changes.",
            },
            {
                "rule": "Simplicity First",
                "subject": "new.py helper function",
                "decision": "pass",
                "evidence": "new.py adds one two-line function and mod.py gains no abstraction.",
            },
            {
                "rule": "Surgical Changes",
                "subject": "gone.py removal and ren_old.py rename",
                "decision": "pass",
                "evidence": "Only gone.py was removed and ren_old.py renamed; mod.py changed in one place.",
            },
            {
                "rule": "Goal-Driven Execution",
                "subject": "mod.py VALUE without a test",
                "decision": "needs-change",
                "evidence": "No test asserts the new VALUE in mod.py, so the change owes one assertion.",
            },
        ],
        "comment_decisions": [
            {
                "path": "mod.py",
                "start": block["start"],
                "lines": block["lines"],
                "judgment": "legitimate-why",
                "decision": "Keep the block: it explains why VALUE is pinned, not what it is.",
            }
        ],
    }


def run_main(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        status = rev.main(argv)
    return status, out.getvalue(), err.getvalue()


class FixtureCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="review-evidence-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "repo"
        self.root.mkdir()
        self.base, self.head = build_repository(self.root)

    def refusal(self, record: dict[str, Any], fragment: str) -> None:
        with self.assertRaises(rev.ReviewEvidenceError) as refused:
            rev.validate_record(record, self.root)
        self.assertIn(fragment, str(refused.exception))


class MeasurementTests(FixtureCase):
    """`measure` is a deterministic, Git-backed identity of one diff."""

    def test_measurement_is_deterministic_and_names_exact_commits(self) -> None:
        first = rev.measure(self.root, self.base, self.head)
        second = rev.measure(self.root, "HEAD~1", "HEAD")
        self.assertEqual(rev.canonical_json(first), rev.canonical_json(second))
        self.assertEqual(rev.MEASUREMENT_SCHEMA, first["schema"])
        self.assertEqual((self.base, self.head), (first["base"], first["head"]))

    def test_changed_paths_cover_modify_add_delete_rename_and_non_source(self) -> None:
        rows = {
            str(row["path"]): row
            for row in rev.measure(self.root, self.base, self.head)["changed_paths"]
        }
        self.assertEqual(
            {"mod.py", "new.py", "gone.py", "ren_new.py", "notes.md"}, set(rows)
        )
        self.assertIsNone(rows["new.py"]["old_path"])
        self.assertIsNone(rows["new.py"]["base"])
        self.assertIsNone(rows["gone.py"]["head"])
        self.assertEqual("ren_old.py", rows["ren_new.py"]["old_path"])
        self.assertTrue(str(rows["ren_new.py"]["status"]).startswith("R"))
        for row in rows.values():
            for identity in (row["base"], row["head"]):
                if identity is not None:
                    self.assertEqual({"blob_oid", "bytes", "sha256"}, set(identity))

    def test_saved_evidence_is_a_count_and_a_digest_the_recomputation_guards(
        self,
    ) -> None:
        (self.root / "docs/runs").mkdir(parents=True)
        for number in range(40):
            (self.root / f"docs/runs/{number}.json").write_text(f"{number}\n")
        (self.root / "docs/conf.py").write_text("VALUE = 1\n")
        (self.root / "settings.json").write_text("{}\n")
        head = _commit(self.root, "evidence")
        full = rev.measure(self.root, self.head, head, schema=rev.FULL_LIST_SCHEMA)
        self.assertEqual(42, len(full["changed_paths"]))
        short = rev.measure(self.root, self.head, head)
        self.assertEqual(
            ["docs/conf.py", "settings.json"],
            [row["path"] for row in short["changed_paths"]],
        )
        self.assertEqual(40, short["unlisted_paths"]["count"])
        self.assertEqual(full["changed_source"], short["changed_source"])
        # Another content of an unlisted file is another digest.
        (self.root / "docs/runs/7.json").write_text("other\n")
        other = rev.measure(self.root, self.head, _commit(self.root, "edited"))
        self.assertEqual(40, other["unlisted_paths"]["count"])
        self.assertNotEqual(
            short["unlisted_paths"]["sha256"], other["unlisted_paths"]["sha256"]
        )
        # A judgment may still cite a document, and a report with the full list holds.
        record = valid_record(self.root, self.base, self.head)
        for judgment in record["judgments"]:
            judgment["subject"] = "the saved run docs/runs/7.json"
        record["comment_decisions"] = []
        for measurement in (short, full):
            record["measurement"] = measurement
            self.assertEqual(record, rev.validate_record(record, self.root))
        record["measurement"] = {
            **short,
            "unlisted_paths": {**short["unlisted_paths"], "count": 39},
        }
        with self.assertRaises(rev.ReviewEvidenceError):
            rev.validate_record(record, self.root)

    def test_changed_source_excludes_deleted_and_non_source_paths(self) -> None:
        sources = {
            str(row["path"]): row
            for row in rev.measure(self.root, self.base, self.head)["changed_source"]
        }
        self.assertEqual({"mod.py", "new.py", "ren_new.py"}, set(sources))
        block = dict(sources["mod.py"]["metrics"]["longest_comment_block"])
        self.assertEqual(6, block["lines"])
        self.assertEqual("python-tokenize", sources["mod.py"]["metrics"]["parser"])

    def test_repository_distribution_summarises_every_tracked_source(self) -> None:
        distribution = rev.measure(self.root, self.base, self.head)[
            "repository_distribution"
        ]
        self.assertEqual(3, distribution["ratio"]["count"])
        self.assertEqual(3, distribution["longest_comment_block"]["count"])
        self.assertEqual(6, distribution["longest_comment_block"]["max"])

    def test_empty_source_tree_skips_the_empty_cat_file_batch(self) -> None:
        with tempfile.TemporaryDirectory(prefix="review-evidence-empty-") as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            _git(root, "init", "-q")
            (root / "README.md").write_text("notes\n", encoding="utf-8")
            head = _commit(root, "docs only")

            measurement = rev.measure(root, head, head)

        self.assertEqual([], measurement["changed_paths"])
        self.assertEqual([], measurement["changed_source"])
        self.assertEqual(0, measurement["repository_distribution"]["ratio"]["count"])

    def test_malformed_tree_entry_refuses(self) -> None:
        original = rev._git_bytes

        def malformed_tree(root: Path, *arguments: str) -> bytes:
            if arguments and arguments[0] == "ls-tree":
                return b"malformed entry\0"
            return original(root, *arguments)

        with (
            mock.patch.object(rev, "_git_bytes", side_effect=malformed_tree),
            self.assertRaisesRegex(rev.ReviewEvidenceError, "malformed tree entry"),
        ):
            rev.measure(self.root, self.base, self.head)

    def test_measure_keeps_spa_php_comment_shapes_as_changed_code(self) -> None:
        (self.root / "ecs.php").write_text(
            "<?php\n"
            "$paths = [__DIR__ . '/lib/*/'];\n"
            "return ECSConfig::configure();\n"
            "->withPaths($paths);\n",
            encoding="utf-8",
        )
        (self.root / "MigrationSchemaParityTest.php").write_text(
            "foreach (glob($directory . '/*') ?: [] as $path) {\n"
            "    if (is_file($path)) {\n"
            "        unlink($path);\n"
            "    }\n"
            "}\n"
            "rmdir($directory);\n"
            "}\n"
            "}\n",
            encoding="utf-8",
        )
        head = _commit(self.root, "add SPA comment-shape fixtures")

        sources = {
            str(row["path"]): row["metrics"]
            for row in rev.measure(self.root, self.head, head)["changed_source"]
        }
        self.assertEqual({"ecs.php", "MigrationSchemaParityTest.php"}, set(sources))
        for path, code_lines in (("ecs.php", 4), ("MigrationSchemaParityTest.php", 8)):
            with self.subTest(path=path):
                self.assertEqual(0, sources[path]["comment_lines"])
                self.assertEqual(code_lines, sources[path]["code_lines"])

    def test_measure_process_count_is_independent_of_tracked_source_count(self) -> None:
        def process_count(source_count: int) -> int:
            with tempfile.TemporaryDirectory(prefix="review-evidence-count-") as tmp:
                root = Path(tmp) / "repo"
                root.mkdir()
                base, head = _build_source_count_repository(root, source_count)
                started: list[object] = []
                original_popen = subprocess.Popen

                class CountingPopen(original_popen):
                    def __init__(self, *args: Any, **kwargs: Any) -> None:
                        started.append(args[0])
                        super().__init__(*args, **kwargs)

                with mock.patch.object(subprocess, "Popen", CountingPopen):
                    rev.measure(root, base, head)
                return len(started)

        self.assertEqual(process_count(4), process_count(24))

    def test_measurement_matches_per_path_reads_for_special_git_paths(self) -> None:
        with tempfile.TemporaryDirectory(prefix="review-evidence-paths-") as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            base, head = _build_identity_repository(root)
            self.assertEqual(
                _per_path_measurement(root, base, head),
                rev.measure(root, base, head, schema=rev.LEGACY_MEASUREMENT_SCHEMA),
            )

    def test_changed_gitlink_with_source_suffix_is_skipped(self) -> None:
        _git(
            self.root,
            "update-index",
            "--add",
            "--cacheinfo",
            f"160000,{self.head},nested.py",
        )
        _git(
            self.root,
            "-c",
            "user.name=Review Evidence Test",
            "-c",
            "user.email=review-evidence@example.invalid",
            "commit",
            "-qm",
            "add gitlink",
        )
        head = _git(self.root, "rev-parse", "HEAD")
        self.assertEqual([], rev.measure(self.root, self.head, head)["changed_source"])

    def test_cat_file_failure_uses_the_git_refusal_error(self) -> None:
        original_run = subprocess.run

        cases = (
            ("exit", "git cat-file refused with exit 1: injected read failure"),
            ("missing", "git cat-file refused: object "),
        )
        for case, message in cases:

            def fail_cat_file(
                command: list[str], *args: Any, case_name: str = case, **kwargs: Any
            ) -> Any:
                if command[-2:] != ["cat-file", "--batch"]:
                    return original_run(command, *args, **kwargs)
                if case_name == "exit":
                    return subprocess.CompletedProcess(
                        command, 1, stdout=b"", stderr=b"injected read failure"
                    )
                oid = kwargs["input"].split(b"\n", 1)[0]
                stdout = oid + b" missing\n"
                return subprocess.CompletedProcess(
                    command, 0, stdout=stdout, stderr=b""
                )

            with (
                self.subTest(case=case),
                mock.patch.object(subprocess, "run", side_effect=fail_cat_file),
                self.assertRaisesRegex(rev.ReviewEvidenceError, message),
            ):
                rev.measure(self.root, self.base, self.head)

    def test_cat_file_malformed_responses_refuse(self) -> None:
        original_run = subprocess.run
        cases = (
            ("missing header", lambda oid: b"", "malformed batch response"),
            (
                "wrong object type",
                lambda oid: oid + b" tree 0\n\n",
                "unexpected batch response",
            ),
            (
                "invalid size",
                lambda oid: oid + b" blob invalid\n",
                "malformed object size",
            ),
            (
                "truncated payload",
                lambda oid: oid + b" blob 2\nx",
                "truncated batch response",
            ),
        )

        for case, response, message in cases:

            def malformed_cat_file(
                command: list[str],
                *args: Any,
                make_response: Any = response,
                **kwargs: Any,
            ) -> Any:
                if command[-2:] != ["cat-file", "--batch"]:
                    return original_run(command, *args, **kwargs)
                oid = kwargs["input"].split(b"\n", 1)[0]
                return subprocess.CompletedProcess(
                    command, 0, stdout=make_response(oid), stderr=b""
                )

            with (
                self.subTest(case=case),
                mock.patch.object(subprocess, "run", side_effect=malformed_cat_file),
                self.assertRaisesRegex(rev.ReviewEvidenceError, message),
            ):
                rev.measure(self.root, self.base, self.head)

    def test_an_unresolvable_ref_refuses_before_any_measurement(self) -> None:
        with self.assertRaises(rev.ReviewEvidenceError):
            rev.measure(self.root, self.base, "no-such-ref")


class SourceMetricTests(unittest.TestCase):
    """Comment measurement per source file, with the parser labelled."""

    def test_python_strings_holding_comment_text_are_not_comments(self) -> None:
        payload = (
            b'X = "# not a comment"\n'
            b"Y = '''\n"
            b"# also not a comment\n"
            b"'''\n"
            b"# real comment\n"
        )
        metrics = rev.source_metrics(payload, "strings.py")
        self.assertEqual("python-tokenize", metrics["parser"])
        self.assertEqual(1, metrics["comment_lines"])
        self.assertGreaterEqual(int(metrics["code_lines"]), 3)

    def test_a_zero_code_file_has_no_ratio(self) -> None:
        metrics = rev.source_metrics(b"# a\n# b\n", "only_comments.py")
        self.assertEqual(0, metrics["code_lines"])
        self.assertIsNone(metrics["comment_to_code"])
        self.assertEqual(
            {"lines": 2, "start": 1, "end": 2}, metrics["longest_comment_block"]
        )

    def test_unsupported_syntax_is_labelled_an_approximation(self) -> None:
        payload = b"// c\nconst a = 1;\n/* b\n b2 */\nlet z;\n"
        metrics = rev.source_metrics(payload, "script.js")
        self.assertEqual("line-prefix-approximation", metrics["parser"])
        self.assertEqual(3, metrics["comment_lines"])
        self.assertEqual(2, metrics["code_lines"])
        self.assertEqual(2, dict(metrics["longest_comment_block"])["lines"])

    def test_a_shell_glob_never_opens_a_block_comment(self) -> None:
        # Measured on the round-29 diff: `"$dir"/*.md` read as a block-comment
        # opener and the rest of setup.sh counted as one 74-line comment.
        payload = (
            b"#!/bin/sh\n"
            b"# collect the notes\n"
            b'for note in "$dir"/*.md; do\n'
            b"  count=$((count + 1))\n"
            b"done\n"
            b'printf "%s\\n" "$count"\n'
        )
        metrics = rev.source_metrics(payload, "collect.sh")
        self.assertEqual("line-prefix-approximation", metrics["parser"])
        self.assertEqual(2, metrics["comment_lines"])
        self.assertEqual(4, metrics["code_lines"])
        self.assertEqual(
            {"lines": 2, "start": 1, "end": 2}, metrics["longest_comment_block"]
        )

    def test_c_family_preprocessor_lines_and_star_lines_are_classified(self) -> None:
        payload = (
            b"#include <stdio.h>\n"
            b"/* opening\n"
            b" * continued\n"
            b" */\n"
            b"int x = 2 * 3;\n"
            b"// trailing\n"
        )
        metrics = rev.source_metrics(payload, "unit.c")
        self.assertEqual(4, metrics["comment_lines"])
        self.assertEqual(2, metrics["code_lines"])
        self.assertEqual(
            {"lines": 3, "start": 2, "end": 4}, metrics["longest_comment_block"]
        )

    def test_php_docblocks_are_comments_and_attributes_are_code(self) -> None:
        payload = (
            b"<?php\n"
            b"/**\n"
            b" * Lists items.\n"
            b" */\n"
            b"#[Route('/items/*')]\n"
            b"public function index(): void {}\n"
            b"# legacy route comment\n"
            b"// route note\n"
        )
        metrics = rev.source_metrics(payload, "Controller.php")
        self.assertEqual("line-prefix-approximation", metrics["parser"])
        self.assertEqual(5, metrics["comment_lines"])
        self.assertEqual(3, metrics["code_lines"])
        self.assertEqual(
            {"lines": 3, "start": 2, "end": 4}, metrics["longest_comment_block"]
        )

    def test_c_family_quoted_globs_do_not_open_comments(self) -> None:
        payload = (
            b"const single = '/lib/*/';\n"
            b'const double = "/lib/*/";\n'
            b"const backtick = `/lib/*/`;\n"
            b"const tail = 1;\n"
        )
        metrics = rev.source_metrics(payload, "paths.js")
        self.assertEqual(0, metrics["comment_lines"])
        self.assertEqual(4, metrics["code_lines"])
        self.assertEqual(
            {"lines": 0, "start": None, "end": None},
            metrics["longest_comment_block"],
        )

    def test_escaped_quote_keeps_markers_in_string_and_counts_real_block(self) -> None:
        payload = (
            b'const text = "escaped \\" // still a string /* still a string */";\n'
            b'const path = "/lib/*/"; /* real block\n'
            b" * continuation\n"
            b" */\n"
            b"const tail = 1;\n"
        )
        metrics = rev.source_metrics(payload, "paths.cpp")
        self.assertEqual(3, metrics["comment_lines"])
        self.assertEqual(2, metrics["code_lines"])
        self.assertEqual(
            {"lines": 3, "start": 2, "end": 4}, metrics["longest_comment_block"]
        )

    def test_multiline_backtick_string_holds_block_markers_as_code(self) -> None:
        payload = (
            b"const pattern = `\n"
            b"\n"
            b"/* not a comment */\n"
            b"still a string\n"
            b"`;\n"
            b"const tail = 1;\n"
        )
        metrics = rev.source_metrics(payload, "template.js")
        self.assertEqual(0, metrics["comment_lines"])
        self.assertEqual(5, metrics["code_lines"])

    def test_php_hash_inside_string_is_code_and_attributes_stay_code(self) -> None:
        payload = (
            b"<?php\n"
            b'$text = "# not a comment";\n'
            b"#[Route('/items/*')]\n"
            b"# real comment\n"
            b"doThing();\n"
        )
        metrics = rev.source_metrics(payload, "Example.php")
        self.assertEqual(1, metrics["comment_lines"])
        self.assertEqual(4, metrics["code_lines"])
        self.assertEqual(
            {"lines": 1, "start": 4, "end": 4}, metrics["longest_comment_block"]
        )

    def test_spa_glob_and_quoted_block_shapes_remain_executable(self) -> None:
        ecs_shape = (
            b"$paths = [__DIR__ . '/lib/*/'];\n"
            b"$config = new ECSConfig();\n"
            b"$config->init();\n"
        )
        migration_shape = (
            b"$marker = '/*';\nforeach ($items as $item) {\n    unlink($item);\n}\n"
        )
        for payload, path, code_lines in (
            (ecs_shape, "ecs.php", 3),
            (migration_shape, "MigrationSchemaParityTest.php", 4),
        ):
            with self.subTest(path=path):
                metrics = rev.source_metrics(payload, path)
                self.assertEqual(0, metrics["comment_lines"])
                self.assertEqual(code_lines, metrics["code_lines"])


class PhpSourceTests(FixtureCase):
    def test_a_changed_php_file_is_changed_source_and_admits_its_comment_decision(
        self,
    ) -> None:
        path = self.root / "src" / "Controller.php"
        path.parent.mkdir()
        path.write_text(
            "<?php\n"
            "/**\n"
            " * Lists items.\n"
            " */\n"
            "#[Route('/items/*')]\n"
            "public function index(): void {}\n"
            "# legacy route comment\n",
            encoding="utf-8",
        )
        head = _commit(self.root, "add PHP source")
        measurement = rev.measure(self.root, self.head, head)
        changed = {str(row["path"]): row for row in measurement["changed_source"]}
        self.assertIn("src/Controller.php", changed)
        metrics = changed["src/Controller.php"]["metrics"]
        block = metrics["longest_comment_block"]
        record = {
            "schema": rev.RECORD_SCHEMA,
            "measurement": measurement,
            "judgments": [
                {
                    "rule": "Think Before Coding",
                    "subject": "src/Controller.php route behavior",
                    "decision": "pass",
                    "evidence": "The route comment in src/Controller.php states its intent.",
                },
                {
                    "rule": "Simplicity First",
                    "subject": "src/Controller.php route attribute",
                    "decision": "pass",
                    "evidence": "The attribute in src/Controller.php adds no abstraction.",
                },
                {
                    "rule": "Surgical Changes",
                    "subject": "src/Controller.php handler",
                    "decision": "pass",
                    "evidence": "The diff changes only src/Controller.php in this fixture.",
                },
                {
                    "rule": "Goal-Driven Execution",
                    "subject": "src/Controller.php measured comment block",
                    "decision": "pass",
                    "evidence": "The comment decision binds to the measured block in src/Controller.php.",
                },
            ],
            "comment_decisions": [
                {
                    "path": "src/Controller.php",
                    "start": block["start"],
                    "lines": block["lines"],
                    "judgment": "legitimate-why",
                    "decision": "Keep the block: it explains the route handler's purpose.",
                }
            ],
        }
        rev.validate_record(record, self.root)

    def test_unparseable_python_refuses_rather_than_guessing(self) -> None:
        with self.assertRaises(rev.ReviewEvidenceError):
            rev.source_metrics(b"def broken(:\n", "broken.py")


class RecordValidationTests(FixtureCase):
    """`validate_record` recomputes the diff and refuses every incomplete shape by name."""

    def setUp(self) -> None:
        super().setUp()
        self.record = valid_record(self.root, self.base, self.head)

    def test_the_valid_record_is_accepted_unchanged(self) -> None:
        accepted = rev.validate_record(self.record, self.root)
        self.assertEqual(rev.canonical_json(self.record), rev.canonical_json(accepted))

    def test_a_tampered_measurement_refuses_against_the_recomputation(self) -> None:
        record = copy.deepcopy(self.record)
        record["measurement"]["changed_source"][0]["head"]["bytes"] += 1
        self.refusal(record, "differs from the Git-backed")

    def test_validate_against_refuses_metrics_that_differ_from_its_measurement(
        self,
    ) -> None:
        measurement = copy.deepcopy(self.record["measurement"])
        measurement["changed_source"][0]["head"]["bytes"] += 1
        with self.assertRaisesRegex(
            rev.ReviewEvidenceError, "differs from the Git-backed"
        ):
            rev._validate_against(self.record, measurement, self.root)

    def test_a_record_for_another_diff_refuses(self) -> None:
        record = copy.deepcopy(self.record)
        record["measurement"]["base"] = self.head
        self.refusal(record, "differs from the Git-backed")

    def test_top_level_shape_and_schema_are_exact(self) -> None:
        extra = copy.deepcopy(self.record)
        extra["note"] = "free text"
        self.refusal(extra, "review record fields differ")
        wrong = copy.deepcopy(self.record)
        wrong["schema"] = "review-evidence-v0"
        self.refusal(wrong, "not review-evidence-v1")

    def test_removing_measurements_while_keeping_rule_prose_refuses(self) -> None:
        record = copy.deepcopy(self.record)
        record["measurement"] = {"base": self.base, "head": self.head}
        self.refusal(record, "differs from the Git-backed")

    def test_exactly_four_ordered_judgments_are_required(self) -> None:
        short = copy.deepcopy(self.record)
        short["judgments"].pop()
        self.refusal(short, "exactly four")
        swapped = copy.deepcopy(self.record)
        swapped["judgments"][0], swapped["judgments"][1] = (
            swapped["judgments"][1],
            swapped["judgments"][0],
        )
        self.refusal(swapped, "rules/order differ")

    def test_a_generic_or_ungrounded_judgment_refuses(self) -> None:
        unknown = copy.deepcopy(self.record)
        unknown["judgments"][0]["decision"] = "ok"
        self.refusal(unknown, "unknown decision")
        generic = copy.deepcopy(self.record)
        generic["judgments"][1]["evidence"] = "ok"
        self.refusal(generic, "grounded evidence")
        uncited = copy.deepcopy(self.record)
        uncited["judgments"][2]["subject"] = "the whole change"
        uncited["judgments"][2]["evidence"] = "Every edit stayed inside the card scope."
        self.refusal(uncited, "cites no path")

    def test_comment_decisions_bind_to_the_measured_longest_block(self) -> None:
        moved = copy.deepcopy(self.record)
        moved["comment_decisions"][0]["start"] += 1
        self.refusal(moved, "its `changed_comment_block` is start 10, lines 6")
        foreign = copy.deepcopy(self.record)
        foreign["comment_decisions"][0]["path"] = "notes.md"
        self.refusal(foreign, "not changed source")
        duplicate = copy.deepcopy(self.record)
        duplicate["comment_decisions"].append(dict(duplicate["comment_decisions"][0]))
        self.refusal(duplicate, "duplicate comment decision")

    def test_a_comment_decision_needs_a_known_judgment_and_a_concrete_decision(
        self,
    ) -> None:
        unknown = copy.deepcopy(self.record)
        unknown["comment_decisions"][0]["judgment"] = "fine"
        self.refusal(unknown, "unknown comment judgment")
        vague = copy.deepcopy(self.record)
        vague["comment_decisions"][0]["decision"] = "keep it"
        self.refusal(vague, "not concrete")

    def test_a_long_legitimate_why_block_is_admissible_with_its_judgment(self) -> None:
        decision = self.record["comment_decisions"][0]
        self.assertEqual(6, decision["lines"])
        self.assertEqual("legitimate-why", decision["judgment"])
        rev.validate_record(self.record, self.root)


class EmptyDiffTests(FixtureCase):
    """An empty diff carries explicit non-applicability, never fabricated numbers."""

    def _record(self, decision: str) -> dict[str, Any]:
        measurement = rev.measure(self.root, self.head, self.head)
        self.assertEqual([], measurement["changed_paths"])
        return {
            "schema": rev.RECORD_SCHEMA,
            "measurement": measurement,
            "judgments": [
                {
                    "rule": rule,
                    "subject": "empty diff at the same commit",
                    "decision": decision,
                    "evidence": "The reviewed range is empty, so nothing changed for this rule.",
                }
                for rule in rev.RULES
            ],
            "comment_decisions": [],
        }

    def test_grounded_non_applicability_passes(self) -> None:
        rev.validate_record(self._record("not-applicable"), self.root)

    def test_a_pass_verdict_on_nothing_refuses(self) -> None:
        self.refusal(self._record("pass"), "grounded non-applicability")


class ReportExtractionTests(FixtureCase):
    """The report section is one JSON fence under one exact heading."""

    def _report(self, record: dict[str, Any]) -> str:
        return (
            "# Report\n\n## Summary\n- text\n\n## Diff review evidence\n\n```json\n"
            + rev.canonical_json(record).rstrip("\n")
            + "\n```\n\n## Handoff\n- Next: none\n"
        )

    def test_a_valid_report_section_validates_against_git(self) -> None:
        record = valid_record(self.root, self.base, self.head)
        accepted = rev.validate_report(self._report(record), self.root)
        self.assertEqual(rev.canonical_json(record), rev.canonical_json(accepted))

    def test_validate_report_measures_the_diff_once(self) -> None:
        record = valid_record(self.root, self.base, self.head)
        with mock.patch.object(rev, "measure", wraps=rev.measure) as measure:
            rev.validate_report(self._report(record), self.root)
        self.assertEqual(1, measure.call_count)

    def test_missing_duplicate_malformed_or_non_object_sections_refuse(self) -> None:
        record = valid_record(self.root, self.base, self.head)
        with self.assertRaises(rev.ReviewEvidenceError):
            rev.extract_record("# Report\n\nno evidence here\n")
        with self.assertRaises(rev.ReviewEvidenceError):
            rev.extract_record(self._report(record) + self._report(record))
        with self.assertRaises(rev.ReviewEvidenceError):
            rev.extract_record("## Diff review evidence\n\n```json\n{not json}\n```\n")
        with self.assertRaises(rev.ReviewEvidenceError):
            rev.extract_record("## Diff review evidence\n\n```json\n[1, 2]\n```\n")


class CommandLineTests(FixtureCase):
    """The shipped entry point, exercised in-process so its branches are measured."""

    def test_measure_prints_the_canonical_measurement(self) -> None:
        status, out, err = run_main(
            [
                "measure",
                "--root",
                str(self.root),
                "--base",
                self.base,
                "--head",
                self.head,
            ]
        )
        self.assertEqual((0, ""), (status, err))
        self.assertEqual(
            rev.canonical_json(rev.measure(self.root, self.base, self.head)), out
        )

    def test_build_assembles_and_validates_a_record_from_decisions(self) -> None:
        record = valid_record(self.root, self.base, self.head)
        decisions = self.root.parent / "decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "judgments": record["judgments"],
                    "comment_decisions": record["comment_decisions"],
                }
            ),
            encoding="utf-8",
        )
        status, out, err = run_main(
            [
                "build",
                "--root",
                str(self.root),
                "--base",
                self.base,
                "--head",
                self.head,
                "--decisions",
                str(decisions),
            ]
        )
        self.assertEqual((0, ""), (status, err))
        self.assertEqual(record, json.loads(out))
        # No reader meets the record as one line: each changed file has its own.
        rows = json.loads(out)["measurement"]["changed_paths"]
        lines = [line.rstrip(",") for line in out.splitlines()]
        for row in rows:
            self.assertIn(rev.canonical_json(row).strip(), lines)

        edited = json.loads(out)
        edited["judgments"][0]["decision"] = "unknown"
        record_path = self.root.parent / "edited.json"
        record_path.write_text(json.dumps(edited), encoding="utf-8")
        status, out, err = run_main(
            ["validate", "--root", str(self.root), "--record", str(record_path)]
        )
        self.assertEqual((1, ""), (status, out))
        self.assertIn("unknown decision", err)

    def test_build_script_subprocess_populates_source_once_without_repo_pythonpath(
        self,
    ) -> None:
        repo_root = Path(rev.__file__).resolve().parents[1]
        script = Path(rev.__file__).resolve()
        real_git = shutil.which("git")
        self.assertIsNotNone(real_git)

        decisions = self.root.parent / "decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "judgments": [
                        {
                            "rule": rule,
                            "subject": "empty diff HEAD..HEAD",
                            "decision": "not-applicable",
                            "evidence": "the reviewed range changes no path at all",
                        }
                        for rule in rev.RULES
                    ],
                    "comment_decisions": [],
                }
            ),
            encoding="utf-8",
        )

        with tempfile.TemporaryDirectory() as directory:
            temp_root = Path(directory)
            git_bin = temp_root / "bin"
            git_bin.mkdir()
            calls = temp_root / "git-calls.txt"
            git_wrapper = git_bin / "git"
            git_wrapper.write_text(
                "#!/bin/sh\n"
                'if [ "$3" = "cat-file" ] && [ "$4" = "--batch" ]; then\n'
                '  printf "cat-file --batch\\n" >> "$GIT_CALLS"\n'
                "fi\n"
                'exec "$REAL_GIT" "$@"\n',
                encoding="utf-8",
            )
            git_wrapper.chmod(0o755)

            environment = os.environ.copy()
            pythonpath = [
                entry
                for entry in environment.get("PYTHONPATH", "").split(os.pathsep)
                if entry and Path(entry).resolve() != repo_root
            ]
            if pythonpath:
                environment["PYTHONPATH"] = os.pathsep.join(pythonpath)
            else:
                environment.pop("PYTHONPATH", None)
            self.assertNotIn(
                repo_root,
                {Path(entry).resolve() for entry in pythonpath},
            )
            environment["PATH"] = os.pathsep.join(
                [str(git_bin), environment.get("PATH", "")]
            )
            environment["GIT_CALLS"] = str(calls)
            environment["REAL_GIT"] = str(real_git)

            result = subprocess.run(
                [
                    sys.executable,
                    os.fspath(script),
                    "build",
                    "--root",
                    str(self.root),
                    "--base",
                    self.head,
                    "--head",
                    self.head,
                    "--decisions",
                    str(decisions),
                ],
                cwd=repo_root,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            source_population_reads = len(
                calls.read_text(encoding="utf-8").splitlines()
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stderr)
        self.assertEqual(1, source_population_reads)
        self.assertEqual(
            {"schema", "measurement", "judgments", "comment_decisions"},
            set(json.loads(result.stdout)),
        )

    def test_build_refuses_a_decisions_file_with_the_wrong_shape(self) -> None:
        decisions = self.root.parent / "bad-decisions.json"
        decisions.write_text(json.dumps({"judgments": []}), encoding="utf-8")
        status, out, err = run_main(
            [
                "build",
                "--root",
                str(self.root),
                "--base",
                self.base,
                "--head",
                self.head,
                "--decisions",
                str(decisions),
            ]
        )
        self.assertEqual((1, ""), (status, out))
        self.assertIn("review evidence blocked", err)
        self.assertIn("decisions fields differ", err)

    def test_validate_refuses_a_stale_record_with_the_named_reason(self) -> None:
        record = valid_record(self.root, self.base, self.head)
        record["measurement"]["changed_source"][0]["head"]["sha256"] = "0" * 64
        path = self.root.parent / "stale.json"
        path.write_text(json.dumps(record), encoding="utf-8")
        status, out, err = run_main(
            ["validate", "--root", str(self.root), "--record", str(path)]
        )
        self.assertEqual((1, ""), (status, out))
        self.assertIn("differs from the Git-backed", err)

    def test_a_legacy_report_keeps_its_original_comment_evidence(self) -> None:
        base_record = valid_record(self.root, self.base, self.head)
        legacy = rev.measure(
            self.root, self.base, self.head, schema=rev.LEGACY_MEASUREMENT_SCHEMA
        )
        record = {**base_record, "measurement": legacy}
        self.assertEqual(record, rev.validate_record(record, self.root))

    def test_validate_report_reads_the_section_and_exits_zero(self) -> None:
        record = valid_record(self.root, self.base, self.head)
        report = self.root.parent / "report.md"
        report.write_text(
            "## Diff review evidence\n\n```json\n"
            + rev.canonical_json(record).rstrip("\n")
            + "\n```\n",
            encoding="utf-8",
        )
        status, out, err = run_main(
            ["validate-report", "--root", str(self.root), "--report", str(report)]
        )
        self.assertEqual((0, ""), (status, err))
        self.assertEqual(rev.canonical_json(record), out)


class CrossStackSourceSuffixTests(unittest.TestCase):
    """OP-01: the cross-stack suffixes are measured, and `#` is a comment only where it is one."""

    def test_c_family_grammar_applies_to_swift_dart_and_kotlin(self) -> None:
        payload = b'// one\n/* block\n more */\nlet s = "/*"\nlet a = 1\n'
        for path in ("App.swift", "app.dart", "Main.kt"):
            with self.subTest(path=path):
                metrics = rev.source_metrics(payload, path)
                self.assertEqual("line-prefix-approximation", metrics["parser"])
                self.assertEqual(3, metrics["comment_lines"])
                self.assertEqual(2, metrics["code_lines"])

    def test_a_leading_hash_is_a_comment_in_zsh_and_elixir_only(self) -> None:
        payload = b'# note\necho "#x"\n'
        for path in ("scripts/run.zsh", "lib/app.ex"):
            with self.subTest(path=path):
                metrics = rev.source_metrics(payload, path)
                self.assertEqual("line-prefix-approximation", metrics["parser"])
                self.assertEqual(1, metrics["comment_lines"])
                self.assertEqual(1, metrics["code_lines"])

    def test_measure_reports_changed_swift_and_zsh_files(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cross-stack-suffix-") as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            _git(root, "init", "-q")
            (root / "seed.txt").write_text("seed\n", encoding="utf-8")
            base = _commit(root, "base")
            (root / "App.swift").write_text("// note\nlet a = 1\n", encoding="utf-8")
            (root / "run.zsh").write_text('# note\necho "#x"\n', encoding="utf-8")
            head = _commit(root, "head")
            measurement = rev.measure(root, base, head)
            sources = {
                str(row["path"]): row["metrics"]
                for row in measurement["changed_source"]
            }
            self.assertEqual({"App.swift", "run.zsh"}, set(sources))
            self.assertEqual(1, sources["App.swift"]["comment_lines"])
            self.assertEqual(1, sources["App.swift"]["code_lines"])
            self.assertEqual(1, sources["run.zsh"]["comment_lines"])
            self.assertEqual(1, sources["run.zsh"]["code_lines"])
            self.assertEqual("line-prefix-approximation", sources["run.zsh"]["parser"])


if __name__ == "__main__":
    unittest.main()
