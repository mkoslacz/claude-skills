from __future__ import annotations

import hashlib
import importlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from collections.abc import Callable, Mapping
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from references import finding_guard
from tests.gate_scope import E2E_LEVEL, WHOLE_TREE_SCOPE, gate_scope, test_level
from tests.test_version_consistency import (
    CHANGELOG_HEADING,
    CLAUDE_CURRENT_VERSION,
    read_version_sources,
    write_version_fixture,
)
from tools import gate_depth, lifecycle_gate_dispatch as dispatch


ROOT = Path(__file__).resolve().parents[1]
SOURCE_WITH_MARKER = """# Review

## Findings
| ID | Severity | Problem |
|---|---|---|
| OP-01 | medium | staged role |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/review.md#OP-01` | marker | `python3 -c \"open('MARKER', 'w').write('ran')\"` | absent |

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""

IMPLEMENTATION_REPORT = """# Implementation

**Goal doc:** `docs/impl-guides/guide-goal.md`
**First guide:** `docs/impl-guides/guide.md`
**Parent cycle:** `docs/impl-guides/cycle.md`
**Severity floor:** medium
**Start profile:** promoted

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | implemented | test |

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#IMPL-01`
- State: `implemented`
- Evidence: `test`
- Next: `/impl-verify docs/impl-guides/guide.md`
"""

# LCR-25: the three copies of the toolkit version, spelled independently of the
# dispatcher's own constants so a rename there reddens a test instead of moving it.
VERSION_FILES = ("version.txt", "CHANGELOG.md", "CLAUDE.md")
VERSION_LABELS = {
    "version.txt": "version.txt",
    "CHANGELOG.md": "CHANGELOG.md (newest entry)",
    "CLAUDE.md": "CLAUDE.md (Current state)",
}


# OP-01 (`…-1233-inline-repair-and-opus-high.md`): OP-01 is an inline repair's
# subject; OP-02's Read how holds no backticked command and a card plans OP-03.
INLINE_REF = "docs/audits/inline.md#OP-01"
INLINE_SOURCE = """# Inline repair source

## Findings
| ID | Severity | Problem |
|---|---|---|
| OP-01 | low | `VALUE_1` in `pkg/mod.py` is wrong |
| OP-02 | low | `VALUE_2` in `pkg/mod.py` is wrong |
| OP-03 | low | `VALUE_3` in `pkg/mod.py` is wrong |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/inline.md#OP-01` | `VALUE_1` | `python3 -c "from pkg import mod; print(mod.VALUE_1)"` | 1 |
| `docs/audits/inline.md#OP-02` | the second value | the operator reads it by eye | 2 |
| `docs/audits/inline.md#OP-03` | `VALUE_3` | `python3 -c "from pkg import mod; print(mod.VALUE_3)"` | 3 |

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02, OP-03`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""
INLINE_GUIDE = """# Guide

### IMPL-01: Third
**Source:** `docs/audits/inline.md#OP-03`

## Handoff
- Source: `docs/audits/inline.md`
- Scope: `docs/audits/inline.md#OP-03`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""
INLINE_TEST_MODULE = """import unittest

from pkg import mod


class ModTests(unittest.TestCase):
    def test_value_0(self) -> None:
        self.assertEqual(mod.VALUE_0, 0)
"""


def inline_module(changed: range = range(0)) -> str:
    """`pkg/mod.py`, with every `VALUE_n` in ``changed`` moved by 100."""
    return "".join(f"VALUE_{n} = {100 + n if n in changed else n}\n" for n in range(12))


def version_copy(name: str, version: str) -> str:
    """One copy's bytes at `version`, written by the version test's own fixture."""
    with tempfile.TemporaryDirectory() as directory:
        write_version_fixture(
            Path(directory),
            version_txt=version,
            changelog_version=version,
            claude_version=version,
        )
        return (Path(directory) / name).read_text(encoding="utf-8")


@test_level(E2E_LEVEL)
class CycleStateHookTests(unittest.TestCase):
    def setUp(self) -> None:
        # The hook derives its plan with the interpreter that runs this suite;
        # a host whose PATH python3 cannot import the toolkit is a hook refusal
        # measured separately, never a silently different measurement here.
        self.enterContext(patch.dict(os.environ, {"PLUMBRULE_PYTHON": sys.executable}))

    def repository(self) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.invalid")
        self.git(root, "config", "user.name", "Hook test")
        (root / "README.md").write_text("seed\n")
        self.git(root, "add", "README.md")
        self.git(root, "commit", "-q", "-m", "seed")
        self.git(root, "config", "core.hooksPath", str(ROOT / "hooks"))
        return root

    @staticmethod
    def git(root: Path, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(root), *args], text=True
        ).strip()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_refuses_cycle_state_commits_at_both_roots(self) -> None:
        for path in (
            "docs/cycle-state/failures.md",
            "docs/plumbrule/cycle-state/failures.md",
        ):
            with self.subTest(path=path):
                root = self.repository()
                before = self.git(root, "rev-parse", "HEAD")
                target = root / path
                target.parent.mkdir(parents=True)
                target.write_text("# Failure register\n")
                self.git(root, "add", "--", path)
                result = subprocess.run(
                    ["git", "-C", str(root), "commit", "-m", "unadmitted register"],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                self.assertIn(path, result.stderr)
                self.assertIn("lifecycle_gate_dispatch.py", result.stderr)
                self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
                self.assertEqual(
                    path, self.git(root, "diff", "--cached", "--name-only")
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_cycle_state_dispatch_includes_the_report_reader(self) -> None:
        for path in (
            "docs/cycle-state/failures.md",
            "docs/plumbrule/cycle-state/failures.md",
        ):
            with self.subTest(path=path):
                root = self.repository()
                target = root / path
                target.parent.mkdir(parents=True)
                target.write_text("# Failure register\n")
                self.git(root, "add", "--", path)
                plan = dispatch.derive_staged_gate_plan(root, [path])
                self.assertTrue(plan.executable, plan)
                self.assertIn(dispatch.GateId.REPORT_READER, plan.gates)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_keeps_an_ordinary_documentation_commit_available(self) -> None:
        root = self.repository()
        (root / "README.md").write_text("updated\n")
        self.git(root, "add", "README.md")
        result = subprocess.run(
            ["git", "-C", str(root), "commit", "-m", "ordinary docs"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("", self.git(root, "status", "--porcelain"))

    # --- OP-02 (round 29): source-only commits route through the dispatcher -------

    def scratch(self) -> Path:
        """A fresh directory beside no repository, for messages and foreign hooks."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return Path(directory.name)

    def stage_source(self, root: Path, name: str = "src/tool.py") -> str:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("print(1)\n", encoding="utf-8")
        self.git(root, "add", "--", name)
        return name

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_refuses_an_ordinary_source_commit_and_names_both_routes(
        self,
    ) -> None:
        root = self.repository()
        before = self.git(root, "rev-parse", "HEAD")
        path = self.stage_source(root)
        result = subprocess.run(
            ["git", "-C", str(root), "commit", "-m", "ordinary source"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        for fragment in (path, "--execute --then-commit", "--commit-index"):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, result.stderr)
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual(path, self.git(root, "diff", "--cached", "--name-only"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_refuses_a_program_kept_as_text(self) -> None:
        # Asystent's a714ccd shape without the README that happened to trip the
        # lifecycle glob: the program alone used to commit as role `unknown`.
        root = self.repository()
        before = self.git(root, "rev-parse", "HEAD")
        path = "docs/cycle-state/evidence/s/repro/read.py.txt"
        target = root / path
        target.parent.mkdir(parents=True)
        target.write_text("import json\nprint(json.dumps(1))\n", encoding="utf-8")
        self.git(root, "add", "--", path)
        result = subprocess.run(
            ["git", "-C", str(root), "commit", "-m", "a program kept as text"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            result.stderr.splitlines()[:2],
            [
                "pre-commit: staged source was not admitted by "
                "lifecycle_gate_dispatch.py:",
                f"  {path}",
            ],
        )
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual(path, self.git(root, "diff", "--cached", "--name-only"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_checked_route_commits_exactly_the_index_the_hook_refused(self) -> None:
        root = self.repository()
        before = self.git(root, "rev-parse", "HEAD")
        path = self.stage_source(root)
        message = self.scratch() / "message.txt"
        message.write_text("feat: through the checked route\n", encoding="utf-8")
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--root",
                str(root),
                "--commit-index",
                "--message-file",
                str(message),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        receipt = json.loads(result.stdout)
        head = self.git(root, "rev-parse", "HEAD")
        self.assertEqual(
            {"schema": "admitted-commit-v1", "head": head, "paths": [path]}, receipt
        )
        self.assertNotEqual(before, head)
        self.assertEqual("", self.git(root, "status", "--porcelain"))
        self.assertEqual(
            "feat: through the checked route",
            self.git(root, "log", "-1", "--format=%s"),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_checked_route_refuses_a_declaration_the_index_does_not_match(
        self,
    ) -> None:
        root = self.repository()
        before = self.git(root, "rev-parse", "HEAD")
        self.stage_source(root, "src/tool.py")
        self.stage_source(root, "src/other.py")
        scratch = self.scratch()
        message = scratch / "message.txt"
        message.write_text("feat: partial declaration\n", encoding="utf-8")
        with self.assertRaises(dispatch.DispatchRefused) as narrower:
            dispatch.admitted_commit(root, message, declared_paths=["src/tool.py"])
        self.assertIn("COMMIT_INDEX_MISMATCH", str(narrower.exception))
        with self.assertRaises(dispatch.DispatchRefused) as empty:
            dispatch.admitted_commit(root, message, declared_paths=[])
        self.assertIn("COMMIT_DECLARED_EMPTY", str(empty.exception))
        with self.assertRaises(dispatch.DispatchRefused) as unwritten:
            dispatch.admitted_commit(
                root,
                scratch / "absent.txt",
                declared_paths=["src/other.py", "src/tool.py"],
            )
        self.assertIn("COMMIT_MESSAGE_MISSING", str(unwritten.exception))
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual(
            dispatch.staged_index_paths(root), ["src/other.py", "src/tool.py"]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_hook_refuses_rather_than_admits_when_its_interpreter_cannot_plan(
        self,
    ) -> None:
        root = self.repository()
        before = self.git(root, "rev-parse", "HEAD")
        stub = self.scratch() / "python3"
        stub.write_text(
            "#!/bin/sh\necho 'ModuleNotFoundError: No module named markdown_it' >&2\n"
            "exit 3\n",
            encoding="utf-8",
        )
        stub.chmod(0o755)
        (root / "README.md").write_text("updated\n", encoding="utf-8")
        self.git(root, "add", "README.md")
        result = subprocess.run(
            ["git", "-C", str(root), "commit", "-m", "ordinary docs"],
            capture_output=True,
            text=True,
            env={**os.environ, "PLUMBRULE_PYTHON": str(stub)},
        )
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        for fragment in (str(stub), "No module named markdown_it", "PLUMBRULE_PYTHON"):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, result.stderr)
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual("README.md", self.git(root, "diff", "--cached", "--name-only"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_copied_hook_without_a_toolkit_beside_it_keeps_the_shape_guard_only(
        self,
    ) -> None:
        root = self.repository()
        scratch = self.scratch()
        hooks = scratch / "foreign-hooks"
        hooks.mkdir()
        hook = hooks / "pre-commit"
        hook.write_bytes((ROOT / "hooks" / "pre-commit").read_bytes())
        hook.chmod(0o755)
        self.git(root, "config", "core.hooksPath", str(hooks))
        home = scratch / "empty-home"
        home.mkdir()
        environment = {
            name: value
            for name, value in os.environ.items()
            if name != "PLUMBRULE_TOOLKIT"
        }
        environment["HOME"] = str(home)
        self.stage_source(root)
        ordinary = subprocess.run(
            ["git", "-C", str(root), "commit", "-m", "foreign source"],
            capture_output=True,
            text=True,
            env=environment,
        )
        self.assertEqual(0, ordinary.returncode, ordinary.stdout + ordinary.stderr)
        self.assertIn("no toolkit resolves beside this hook", ordinary.stderr)
        lifecycle = "docs/impl-guides/foreign-guide-20260101-0900.md"
        (root / lifecycle).parent.mkdir(parents=True)
        (root / lifecycle).write_text("# Guide\n", encoding="utf-8")
        self.git(root, "add", "--", lifecycle)
        refused = subprocess.run(
            ["git", "-C", str(root), "commit", "-m", "foreign lifecycle"],
            capture_output=True,
            text=True,
            env=environment,
        )
        self.assertEqual(1, refused.returncode)
        self.assertIn(lifecycle, refused.stderr)

    # --- LCR-25: the three version copies agree at commit time --------------------

    def versioned_repository(self, version: str = "1.0.0") -> Path:
        """A repository whose HEAD carries all three version copies at `version`."""
        root = self.repository()
        for name in VERSION_FILES:
            (root / name).write_text(version_copy(name, version), encoding="utf-8")
        self.git(root, "add", "--", *VERSION_FILES)
        self.git(
            root, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "versions"
        )
        return root

    def stage_version_copies(self, root: Path, **versions: str) -> None:
        """Write and stage each named copy (`version_txt`, `changelog`, `claude`)."""
        names = {
            "version_txt": "version.txt",
            "changelog": "CHANGELOG.md",
            "claude": "CLAUDE.md",
        }
        for key, version in versions.items():
            name = names[key]
            (root / name).write_text(version_copy(name, version), encoding="utf-8")
            self.git(root, "add", "--", name)

    def hook_commit(self, root: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), "commit", "-m", "version commit"],
            capture_output=True,
            text=True,
        )

    def checked_route(
        self, root: Path, *flags: str
    ) -> subprocess.CompletedProcess[str]:
        message = self.scratch() / "message.txt"
        message.write_text("chore: through the checked route\n", encoding="utf-8")
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--root",
                str(root),
                *(flags or ("--commit-index", "--message-file", str(message))),
            ],
            capture_output=True,
            text=True,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_refuses_a_staged_bump_whose_claude_copy_lags(self) -> None:
        root = self.versioned_repository("1.0.0")
        before = self.git(root, "rev-parse", "HEAD")
        self.stage_version_copies(root, version_txt="1.0.1", changelog="1.0.1")
        result = self.hook_commit(root)
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        for fragment in (
            "VERSION_COPIES_DISAGREE",
            "version.txt 1.0.1",
            "CHANGELOG.md (newest entry) 1.0.1",
            "CLAUDE.md (Current state) 1.0.0",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, result.stderr)
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual(
            "CHANGELOG.md\nversion.txt",
            self.git(root, "diff", "--cached", "--name-only"),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_refuses_each_version_copy_moved_alone(self) -> None:
        # Every one of the three paths must wake the check: a path missing from the
        # hook's own staged-path list would admit exactly the commit it exists for.
        keys = {
            "version.txt": "version_txt",
            "CHANGELOG.md": "changelog",
            "CLAUDE.md": "claude",
        }
        for name, key in keys.items():
            with self.subTest(moved=name):
                root = self.versioned_repository("1.0.0")
                before = self.git(root, "rev-parse", "HEAD")
                self.stage_version_copies(root, **{key: "2.0.0"})
                result = self.hook_commit(root)
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                for other, label in VERSION_LABELS.items():
                    expected = "2.0.0" if other == name else "1.0.0"
                    self.assertIn(f"{label} {expected}", result.stderr)
                self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_commits_agreeing_and_untouched_version_sets_as_before(
        self,
    ) -> None:
        root = self.versioned_repository("1.0.0")
        before = self.git(root, "rev-parse", "HEAD")
        # None of the three staged.
        (root / "README.md").write_text("updated\n", encoding="utf-8")
        self.git(root, "add", "README.md")
        untouched = self.hook_commit(root)
        self.assertEqual(0, untouched.returncode, untouched.stdout + untouched.stderr)
        # All three staged at one new version.
        self.stage_version_copies(
            root, version_txt="1.0.1", changelog="1.0.1", claude="1.0.1"
        )
        agreeing = self.hook_commit(root)
        self.assertEqual(0, agreeing.returncode, agreeing.stdout + agreeing.stderr)
        # The check compares versions, not bytes: prose below the newest entry moves
        # no version heading and is not refused.
        (root / "CHANGELOG.md").write_text(
            version_copy("CHANGELOG.md", "1.0.1")
            + "\n- prose below the newest entry\n",
            encoding="utf-8",
        )
        self.git(root, "add", "--", "CHANGELOG.md")
        prose = self.hook_commit(root)
        self.assertEqual(0, prose.returncode, prose.stdout + prose.stderr)
        self.assertNotEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual("", self.git(root, "status", "--porcelain"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_skips_a_repository_that_does_not_keep_the_three_copies(
        self,
    ) -> None:
        bare = self.repository()
        (bare / "CHANGELOG.md").write_text(
            "## [1.2.3] - 2026-01-01\n", encoding="utf-8"
        )
        self.git(bare, "add", "--", "CHANGELOG.md")
        lone = self.hook_commit(bare)
        self.assertEqual(0, lone.returncode, lone.stdout + lone.stderr)
        # HEAD holds two of the three readably: still not this repository's convention.
        partial = self.repository()
        (partial / "version.txt").write_text("1.0.0\n", encoding="utf-8")
        (partial / "CHANGELOG.md").write_text(
            version_copy("CHANGELOG.md", "1.0.0"), encoding="utf-8"
        )
        (partial / "CLAUDE.md").write_text("# no version line\n", encoding="utf-8")
        self.git(partial, "add", "--", *VERSION_FILES)
        self.git(
            partial, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "partial"
        )
        (partial / "version.txt").write_text("9.9.9\n", encoding="utf-8")
        self.git(partial, "add", "--", "version.txt")
        bump = self.hook_commit(partial)
        self.assertEqual(0, bump.returncode, bump.stdout + bump.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_refuses_a_copy_the_index_no_longer_reads(self) -> None:
        label = VERSION_LABELS["CLAUDE.md"]
        unreadable = f"{label} <absent or unreadable>"
        root = self.versioned_repository("1.0.0")
        # The trailing period is part of the line the version test reads.
        (root / "CLAUDE.md").write_text(
            version_copy("CLAUDE.md", "1.0.0").replace("`1.0.0`.", "`1.0.0`"),
            encoding="utf-8",
        )
        self.git(root, "add", "--", "CLAUDE.md")
        mangled = self.hook_commit(root)
        self.assertEqual(1, mangled.returncode, mangled.stdout + mangled.stderr)
        self.assertIn(unreadable, mangled.stderr)
        self.git(root, "reset", "-q", "--hard", "HEAD")
        self.git(root, "rm", "-q", "--", "CLAUDE.md")
        removed = self.hook_commit(root)
        self.assertEqual(1, removed.returncode, removed.stdout + removed.stderr)
        self.assertIn(unreadable, removed.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_real_hook_still_refuses_by_name_when_its_interpreter_cannot_import(
        self,
    ) -> None:
        root = self.versioned_repository("1.0.0")
        before = self.git(root, "rev-parse", "HEAD")
        stub = self.scratch() / "python3"
        stub.write_text(
            "#!/bin/sh\necho 'ModuleNotFoundError: No module named markdown_it' >&2\n"
            "exit 3\n",
            encoding="utf-8",
        )
        stub.chmod(0o755)
        self.stage_version_copies(
            root, version_txt="1.0.1", changelog="1.0.1", claude="1.0.1"
        )
        result = subprocess.run(
            ["git", "-C", str(root), "commit", "-m", "agreeing bump"],
            capture_output=True,
            text=True,
            env={**os.environ, "PLUMBRULE_PYTHON": str(stub)},
        )
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        for fragment in (str(stub), "No module named markdown_it", "PLUMBRULE_PYTHON"):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, result.stderr)
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_checked_route_refuses_disagreeing_copies_and_admits_agreeing_ones(
        self,
    ) -> None:
        root = self.versioned_repository("1.0.0")
        before = self.git(root, "rev-parse", "HEAD")
        self.stage_version_copies(root, version_txt="1.0.1", changelog="1.0.1")
        refused = self.checked_route(root)
        self.assertEqual(1, refused.returncode, refused.stdout + refused.stderr)
        self.assertEqual("", refused.stdout)
        self.assertEqual(
            "dispatcher refused: VERSION_COPIES_DISAGREE: version.txt 1.0.1, "
            "CHANGELOG.md (newest entry) 1.0.1, CLAUDE.md (Current state) 1.0.0",
            refused.stderr.strip(),
        )
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual(
            ["CHANGELOG.md", "version.txt"], dispatch.staged_index_paths(root)
        )
        self.stage_version_copies(root, claude="1.0.1")
        admitted = self.checked_route(root)
        self.assertEqual(0, admitted.returncode, admitted.stdout + admitted.stderr)
        head = self.git(root, "rev-parse", "HEAD")
        self.assertEqual(
            {
                "schema": "admitted-commit-v1",
                "head": head,
                "paths": ["CHANGELOG.md", "CLAUDE.md", "version.txt"],
            },
            json.loads(admitted.stdout),
        )
        self.assertNotEqual(before, head)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_version_check_takes_no_other_option_and_runs_nothing(self) -> None:
        root = self.versioned_repository("1.0.0")
        before = self.git(root, "rev-parse", "HEAD")
        self.stage_version_copies(root, version_txt="1.0.1")
        for extra in (("--commit-index",), ("--execute",), ("--path", "version.txt")):
            with self.subTest(extra=extra):
                combined = self.checked_route(root, "--check-version-copies", *extra)
                self.assertEqual(1, combined.returncode)
                self.assertIn(
                    "--check-version-copies takes no other option", combined.stderr
                )
        alone = self.checked_route(root, "--check-version-copies")
        self.assertEqual(1, alone.returncode)
        self.assertIn("VERSION_COPIES_DISAGREE", alone.stderr)
        self.stage_version_copies(root, changelog="1.0.1", claude="1.0.1")
        agreeing = self.checked_route(root, "--check-version-copies")
        self.assertEqual(0, agreeing.returncode, agreeing.stdout + agreeing.stderr)
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))

    # --- OP-01 (16.10.0 root 1): the inline form and its targeted gate -----------

    def inline_repository(self) -> Path:
        """A repository whose committed report names `pkg/mod.py`, plus its test."""
        root = self.repository()
        files = {
            "docs/audits/inline.md": INLINE_SOURCE,
            "docs/impl-guides/guide.md": INLINE_GUIDE,
            "pkg/__init__.py": "",
            "pkg/mod.py": inline_module(),
            "tests/__init__.py": "",
            "tests/test_mod.py": INLINE_TEST_MODULE,
        }
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text, encoding="utf-8")
        self.git(root, "add", "--", *files)
        self.git(root, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "inline")
        return root

    def gated_route(
        self, root: Path, *form: str, changed: range
    ) -> subprocess.CompletedProcess[str]:
        """Stage `pkg/mod.py` with ``changed`` moved, then run one gated form."""
        (root / "pkg" / "mod.py").write_text(inline_module(changed), encoding="utf-8")
        self.git(root, "add", "--", "pkg/mod.py")
        message = self.scratch() / "message.txt"
        message.write_text("fix: in place\n", encoding="utf-8")
        return self.checked_route(
            root, "--commit-index", *form, "--message-file", str(message)
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_inline_form_commits_an_in_bound_fix_with_exactly_one_trailer(
        self,
    ) -> None:
        root = self.inline_repository()
        before = self.git(root, "rev-parse", "HEAD")
        result = self.gated_route(
            root, "--inline-repair", INLINE_REF, changed=range(1, 2)
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        head = self.git(root, "rev-parse", "HEAD")
        self.assertNotEqual(before, head)
        self.assertEqual(
            {
                "schema": "admitted-commit-v1",
                "head": head,
                "paths": ["pkg/mod.py"],
                "inline_repair": INLINE_REF,
            },
            json.loads(result.stdout),
        )
        self.assertEqual(
            INLINE_REF,
            self.git(
                root, "log", "-1", "--format=%(trailers:key=Inline-repair,valueonly)"
            ),
        )
        self.assertEqual(
            "pkg/mod.py", self.git(root, "show", "--name-only", "--format=", "HEAD")
        )
        # The selected module ran, and left no shard or bytecode in the tree.
        self.assertIn(
            "targeted gate: modules tests.test_mod; readers none",
            result.stderr.splitlines(),
        )
        self.assertEqual("", self.git(root, "status", "--porcelain"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_inline_form_refuses_with_head_and_index_unchanged(self) -> None:
        cases = {
            "the staged set exceeds the bound": (
                INLINE_REF,
                range(1, 9),
                "INLINE_REPAIR_OUT_OF_BOUND: it changes pkg/mod.py by more than 3 "
                "added or removed lines",
            ),
            "the ref is not open": (
                "docs/audits/inline.md#OP-09",
                range(1, 2),
                "INLINE_REPAIR_NOT_OPEN: docs/audits/inline.md#OP-09 is not an open "
                "finding no active card plans",
            ),
            "an active card plans it": (
                "docs/audits/inline.md#OP-03",
                range(3, 4),
                "INLINE_REPAIR_NOT_OPEN: docs/audits/inline.md#OP-03 is not an open "
                "finding no active card plans",
            ),
            "its Read how holds no command": (
                "docs/audits/inline.md#OP-02",
                range(2, 3),
                "INLINE_REPAIR_NO_COMMAND: docs/audits/inline.md#OP-02 has no "
                "`## Expected effects` row whose Read how holds a backticked command",
            ),
            "a selected module fails": (
                INLINE_REF,
                range(1),
                "TARGETED_GATE_FAILED: exit 1; nothing was committed",
            ),
        }
        for name, (ref, changed, refusal) in cases.items():
            with self.subTest(case=name):
                root = self.inline_repository()
                before = self.git(root, "rev-parse", "HEAD")
                result = self.gated_route(root, "--inline-repair", ref, changed=changed)
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                self.assertEqual(
                    f"dispatcher refused: {refusal}", result.stderr.splitlines()[-1]
                )
                self.assertEqual("", result.stdout)
                self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
                self.assertEqual(
                    "pkg/mod.py", self.git(root, "diff", "--cached", "--name-only")
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_targeted_commit_beside_heavy_holder_but_not_full_fallback(self) -> None:
        root = self.inline_repository()
        lock = dispatch.host_gate_lock
        with (
            patch.dict(
                os.environ,
                {
                    lock.LOCK_ENVIRONMENT: str(self.scratch() / "lock"),
                    lock.WAIT_ENVIRONMENT: "0",
                },
            ),
            lock.hold("another full gate"),
            patch.dict(os.environ, {lock.HOLDER_ENVIRONMENT: "foreign"}),
        ):
            result = self.gated_route(root, "--targeted-gate", changed=range(1, 9))
            self.assertEqual(0, result.returncode, result.stderr)
            plan = SimpleNamespace(evidence=(SimpleNamespace(path="install.sh"),))
            with (
                patch.object(dispatch, "_reader_gates", return_value=()),
                redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(lock.BUSY_EXIT, dispatch.targeted_gate(root, plan))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_targeted_gate_form_gates_without_a_bound_or_a_trailer(self) -> None:
        root = self.inline_repository()
        before = self.git(root, "rev-parse", "HEAD")
        failing = self.gated_route(root, "--targeted-gate", changed=range(9))
        self.assertEqual(1, failing.returncode, failing.stdout + failing.stderr)
        self.assertEqual(
            "dispatcher refused: TARGETED_GATE_FAILED: exit 1; nothing was committed",
            failing.stderr.splitlines()[-1],
        )
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual(
            "pkg/mod.py", self.git(root, "diff", "--cached", "--name-only")
        )
        passing = self.gated_route(root, "--targeted-gate", changed=range(1, 9))
        self.assertEqual(0, passing.returncode, passing.stdout + passing.stderr)
        head = self.git(root, "rev-parse", "HEAD")
        self.assertEqual(
            {"schema": "admitted-commit-v1", "head": head, "paths": ["pkg/mod.py"]},
            json.loads(passing.stdout),
        )
        self.assertEqual(
            "",
            self.git(
                root, "log", "-1", "--format=%(trailers:key=Inline-repair,valueonly)"
            ),
        )

    # --- the declared command is the targeted gate ---------------------------

    def declare(self, root: Path, argv: list[str], **fields: object) -> None:
        """Commit a declaration of ``argv`` as ``root``'s gate."""
        path = root / dispatch.round_evidence.INTEGRATION_GATE
        path.parent.mkdir(exist_ok=True)
        path.write_text(
            json.dumps(
                {
                    "schema": dispatch.round_evidence.INTEGRATION_GATE_SCHEMA,
                    "argv": argv,
                    "reason": "the target's own gate",
                    **fields,
                }
            ),
            encoding="utf-8",
        )
        self.git(root, "add", "--", str(path.relative_to(root)))
        self.git(
            root, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "declare"
        )

    def declaring_repository(self, **fields: object) -> Path:
        """The inline repository with a plain script declared: it reads `VALUE_2`."""
        root = self.inline_repository()
        check = "from pkg import mod\nassert mod.VALUE_2 == 2\n"
        if "limit_seconds" in fields:
            check = "import time\ntime.sleep(30)\n"
        (root / "check.py").write_text(check, encoding="utf-8")
        self.git(root, "add", "--", "check.py")
        self.declare(root, [sys.executable, "check.py"], **fields)
        return root

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_gate_that_admits_a_small_fix_is_the_declared_one(self) -> None:
        # `VALUE_0` reddens the unittest module and not the declared script;
        # `VALUE_2` the other way round.
        green, red = range(1), range(2, 3)
        opt_in = {dispatch.PROJECT_GATE_ENVIRONMENT: "1"}
        forms = (("--inline-repair", INLINE_REF), ("--targeted-gate",))
        cases = (
            ("flag", {}, green, ("--allow-project-gate",), {}, True),
            ("other flag", {}, green, ("--allow-package-scripts",), {}, True),
            ("environment", {}, green, (), opt_in, True),
            ("not opted in", {}, green, (), {}, False),
            ("red gate", {}, red, (), opt_in, False),
            ("past its limit", {"limit_seconds": 1}, green, (), opt_in, False),
        )
        for form in forms:
            for name, fields, changed, flags, environment, admitted in cases:
                with (
                    self.subTest(form=form[0], case=name),
                    patch.dict(os.environ, environment),
                ):
                    if not environment:
                        os.environ.pop(dispatch.PROJECT_GATE_ENVIRONMENT, None)
                        os.environ.pop(dispatch.PACKAGE_SCRIPTS_ENVIRONMENT, None)
                    root = self.declaring_repository(**fields)
                    before = self.git(root, "rev-parse", "HEAD")
                    result = self.gated_route(root, *form, *flags, changed=changed)
                    self.assertEqual(
                        0 if admitted else 1, result.returncode, result.stderr
                    )
                    self.assertEqual(
                        "1" if admitted else "0",
                        self.git(root, "rev-list", "--count", f"{before}..HEAD"),
                    )
                    self.assertEqual(
                        "" if admitted else "pkg/mod.py",
                        self.git(root, "diff", "--cached", "--name-only"),
                    )
                    # No ignore rule, and the gate left no bytecode behind.
                    if admitted:
                        self.assertEqual("", self.git(root, "status", "--porcelain"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_declared_gate_keeps_the_inline_bound(self) -> None:
        root = self.declaring_repository()
        before = self.git(root, "rev-parse", "HEAD")
        result = self.gated_route(
            root,
            "--inline-repair",
            INLINE_REF,
            "--allow-project-gate",
            changed=range(1, 9),
        )
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn("INLINE_REPAIR_OUT_OF_BOUND", result.stderr)
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_declaration_that_is_only_staged_runs_no_plain_script(self) -> None:
        root = self.repository()
        (root / "scripts").mkdir()
        (root / "scripts" / "app.py").write_text("X = 1\n", encoding="utf-8")
        (root / "scripts" / "test_app.py").write_text(
            "import app\nassert app.X == 2\n", encoding="utf-8"
        )
        self.git(root, "add", "--", "scripts")
        self.git(root, "-c", "core.hooksPath=/dev/null", "commit", "-qm", "scripts")
        before = self.git(root, "rev-parse", "HEAD")
        (root / "scripts" / "app.py").write_text("X = 2\n", encoding="utf-8")
        (root / ".plumbrule").mkdir(exist_ok=True)
        (root / dispatch.round_evidence.INTEGRATION_GATE).write_text(
            json.dumps(
                {
                    "schema": dispatch.round_evidence.INTEGRATION_GATE_SCHEMA,
                    "argv": [sys.executable, "scripts/test_app.py"],
                    "reason": "staged with the change it would admit",
                }
            ),
            encoding="utf-8",
        )
        self.git(root, "add", "--", "scripts", ".plumbrule")
        message = self.scratch() / "message.txt"
        message.write_text("fix: in place\n", encoding="utf-8")
        result = self.checked_route(
            root,
            "--commit-index",
            "--targeted-gate",
            "--allow-project-gate",
            "--message-file",
            str(message),
        )
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertIn(dispatch.round_evidence.INTEGRATION_GATE, result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_declared_command_runs_once_and_only_over_code(self) -> None:
        root = self.declaring_repository()
        launched: list[list[str]] = []

        def record(argv: list[str], **_options: object) -> SimpleNamespace:
            launched.append(list(argv))
            return SimpleNamespace(returncode=0)

        for staged, expected in (
            (("pkg/mod.py", "tests/test_mod.py"), [[sys.executable, "check.py"]]),
            (("README.md",), []),
        ):
            with self.subTest(staged=staged):
                launched.clear()
                for name in staged:
                    with (root / name).open("a", encoding="utf-8") as stream:
                        stream.write("\n")
                self.git(root, "add", "--", *staged)
                plan = dispatch.derive_staged_gate_plan(root)
                with (
                    patch.dict(os.environ, {dispatch.PROJECT_GATE_ENVIRONMENT: "1"}),
                    patch.object(dispatch, "_held_run", record),
                    patch.object(dispatch, "_reader_gates", lambda _plan: ()),
                    redirect_stderr(io.StringIO()),
                ):
                    status = dispatch.targeted_gate(root, plan)
                self.assertEqual((0, expected), (status, launched))
                self.git(root, "reset", "-q", "--hard")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_gated_form_is_refused_outside_commit_index(self) -> None:
        root = self.inline_repository()
        for form in (("--inline-repair", INLINE_REF), ("--targeted-gate",)):
            with self.subTest(form=form):
                result = self.checked_route(root, *form)
                self.assertEqual(1, result.returncode)
                self.assertEqual(
                    "dispatcher refused: --inline-repair and --targeted-gate are "
                    "forms of --commit-index",
                    result.stderr.strip(),
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke(
        self,
    ) -> None:
        """Check 2: each commit's touched paths as literals select its later failure.

        `tests.test_integrator_brief_rows` imports no tool itself: it is reached
        only through `tests.test_workflow_codex`, so a direct-only walk misses it.
        """
        cases = {
            "006ecb19": (
                ("tests/test_launch_outcome_routes.py", "tools/wave_driver.py"),
                "tests.test_lightweight_contract",
            ),
            "60cc4913": (
                (
                    "tests/test_delivery_flow_e2e.py",
                    "tests/test_launch_preconditions.py",
                ),
                "tests.test_lightweight_contract",
            ),
            "da5c1cc7": (
                ("tests/test_workflow_codex.py", "tools/workflow_codex.py"),
                "tests.test_integrator_brief_rows",
            ),
        }
        for commit, (paths, reader) in cases.items():
            with self.subTest(commit=commit):
                self.assertIn(reader, gate_depth.test_reach(ROOT, paths)["default"])
        # The prose sweep follows a path under `tests/`, and nothing follows prose.
        self.assertEqual(
            ["tests.test_lightweight_contract"],
            gate_depth.test_reach(ROOT, ("tests/fixtures/data.json",))["default"],
        )
        self.assertEqual([], gate_depth.test_reach(ROOT, ("README.md",))["default"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_targeted_selection_follows_a_staged_module_through_two_test_modules(
        self,
    ) -> None:
        reader = "tests.test_integrator_brief_rows"
        staged = ("tools/workflow_codex.py",)
        self.assertIn(reader, gate_depth.test_reach(ROOT, staged)["default"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_guard_selects_the_suite_that_loads_it_by_path(self) -> None:
        """`tests.test_finding_guard` loads the guard through `tests.support`'s file loader."""
        self.assertIn(
            "tests.test_finding_guard",
            gate_depth.test_reach(ROOT, ("references/finding_guard.py",))["default"],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_hyphenated_reference_selects_its_loaders_and_their_importers(
        self,
    ) -> None:
        selected = gate_depth.test_reach(
            ROOT, ("references/review-cycle-phase-contract.py",)
        )["default"]
        loader = "tests.test_review_cycle_phase_contract"
        self.assertIn(loader, selected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_inline_form_refuses_a_staged_module_no_test_reaches(self) -> None:
        root = self.inline_repository()
        self.git(root, "rm", "-q", "tests/test_mod.py")
        self.git(root, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "drop")
        before = self.git(root, "rev-parse", "HEAD")
        result = self.gated_route(
            root, "--inline-repair", INLINE_REF, changed=range(1, 2)
        )
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            "dispatcher refused: TARGETED_GATE_SELECTS_NOTHING: pkg/mod.py reaches "
            "no test module; commit .plumbrule/integration-gate.json, or take the "
            "full route",
            result.stderr.splitlines()[-1],
        )
        self.assertEqual("", result.stdout)
        self.assertEqual(before, self.git(root, "rev-parse", "HEAD"))
        self.assertEqual(
            "pkg/mod.py", self.git(root, "diff", "--cached", "--name-only")
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_targeted_gate_runs_the_readers_its_staged_roles_select(self) -> None:
        readers = tuple(
            gate
            for gate, command in dispatch.GATE_COMMANDS.items()
            if any(
                name == dispatch.GATE_SCOPE_ENVIRONMENT for name, _value in command.env
            )
        )
        self.assertTrue(readers, "the dispatcher table declares no reader")
        for path, role, expected in (
            ("README.md", dispatch.StagedRole.DOCUMENTATION, readers),
            ("pkg/mod.py", dispatch.StagedRole.EXECUTABLE, ()),
        ):
            with self.subTest(path=path):
                plan = SimpleNamespace(
                    evidence=(SimpleNamespace(path=path, role=role),)
                )
                self.assertEqual(expected, dispatch._reader_gates(plan))


@test_level(E2E_LEVEL)
class VersionCopyReaderTests(unittest.TestCase):
    """LCR-25: the dispatcher's copy of the version reader is bound to the test's own."""

    def repository(self, **versions: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        git = CycleStateHookTests.git
        git(root, "init", "-q")
        git(root, "config", "user.email", "test@example.invalid")
        git(root, "config", "user.name", "Version test")
        write_version_fixture(root, **versions)
        git(root, "add", "--", *VERSION_FILES)
        git(root, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "seed")
        return root

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_dispatcher_reads_the_copies_the_way_the_version_test_does(
        self,
    ) -> None:
        self.assertEqual(
            (CHANGELOG_HEADING.pattern, CHANGELOG_HEADING.flags),
            (dispatch.CHANGELOG_HEADING.pattern, dispatch.CHANGELOG_HEADING.flags),
        )
        self.assertEqual(
            (CLAUDE_CURRENT_VERSION.pattern, CLAUDE_CURRENT_VERSION.flags),
            (
                dispatch.CLAUDE_CURRENT_VERSION.pattern,
                dispatch.CLAUDE_CURRENT_VERSION.flags,
            ),
        )
        self.assertEqual(
            tuple(VERSION_LABELS.items()),
            tuple((path, label) for label, path, _ in dispatch.VERSION_COPIES),
        )
        for versions in (
            {
                "version_txt": "1.2.3",
                "changelog_version": "1.2.3",
                "claude_version": "1.2.3",
            },
            {
                "version_txt": "1.2.3",
                "changelog_version": "9.9.9",
                "claude_version": "1.2.3",
            },
        ):
            with self.subTest(versions=versions):
                root = self.repository(**versions)
                self.assertEqual(
                    read_version_sources(root), dispatch._version_copies(root, "HEAD")
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wedged_git_refuses_rather_than_admits(self) -> None:
        root = self.repository(
            version_txt="1.0.0", changelog_version="1.0.0", claude_version="1.0.0"
        )
        with (
            patch.object(dispatch._GUARD_MODULE, "_git", return_value="git timed out"),
            self.assertRaises(dispatch.DispatchRefused) as refused,
        ):
            dispatch.refuse_disagreeing_version_copies(root, ["version.txt"])
        self.assertEqual("git timed out", str(refused.exception))


@test_level(E2E_LEVEL)
class StagedByteBindingTests(unittest.TestCase):
    """OP-02 (round 29): a stage mutation after a passing plan cannot become a commit."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_blob_changed_after_the_plan_refuses_before_any_commit(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        git = CycleStateHookTests.git
        git(root, "init", "-q")
        git(root, "config", "user.email", "test@example.invalid")
        git(root, "config", "user.name", "Binding test")
        (root / "README.md").write_text("seed\n", encoding="utf-8")
        git(root, "add", "README.md")
        git(root, "commit", "-q", "-m", "seed")
        base = git(root, "rev-parse", "HEAD")
        path = "docs/audits/review.md"
        (root / path).parent.mkdir(parents=True)
        (root / path).write_text(SOURCE_WITH_MARKER, encoding="utf-8")
        git(root, "add", "--", path)
        plan = dispatch.derive_staged_gate_plan(root, [path])
        self.assertTrue(plan.executable, plan)
        # The gate passed on these bytes; the subject then moves under it.
        (root / path).write_text(SOURCE_WITH_MARKER + "\nlate edit\n", encoding="utf-8")
        git(root, "add", "--", path)
        message = root / "message.txt"
        message.write_text("docs: stale subject\n", encoding="utf-8")
        capture = root.parent / f"{root.name}-capture.json"
        with self.assertRaises(dispatch.DispatchRefused) as refused:
            dispatch._commit_gated_plan(root, plan, [path], message, base, capture)
        self.assertIn("commit subject changed", str(refused.exception))
        self.assertEqual(base, git(root, "rev-parse", "HEAD"))
        self.assertFalse(capture.exists())


@test_level(E2E_LEVEL)
class LifecycleGateDispatchTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def staged_source(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        directory = tempfile.TemporaryDirectory()
        root = Path(directory.name)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "Test")
        path = root / "docs/audits/review.md"
        path.parent.mkdir(parents=True)
        path.write_text(SOURCE_WITH_MARKER, encoding="utf-8")
        self.git(root, "add", "--", "docs/audits/review.md")
        return directory, root

    def staged_lifecycle_package(
        self, *, omit_start_profile: bool = False
    ) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        """One staged source → guide → report package for both V3 arms."""

        directory = tempfile.TemporaryDirectory()
        root = Path(directory.name)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "Test")
        documents = {
            "docs/audits/review.md": """# Review

## Findings
| ID | Severity | Problem |
|---|---|---|
| OP-01 | medium | staged package |

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
""",
            "docs/impl-guides/guide.md": """# Guide

### IMPL-01: Staged package
**Source:** `docs/audits/review.md#OP-01`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
""",
            "docs/impl-guides/guide-impl-report-20990101-0000.md": """# Implementation

**Goal doc:** `docs/impl-guides/guide-goal.md`
**First guide:** `docs/impl-guides/guide.md`
**Parent cycle:** `docs/impl-guides/cycle.md`
**Severity floor:** medium
{start_profile}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | implemented | test |

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#IMPL-01`
- State: `implemented`
- Evidence: `test`
- Next: `/impl-verify docs/impl-guides/guide.md`
""".format(start_profile="" if omit_start_profile else "**Start profile:** promoted"),
        }
        for relative, content in documents.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        self.git(root, "add", ".")
        return (
            directory,
            root,
            root / "docs/impl-guides/guide-impl-report-20990101-0000.md",
        )

    def role_fixture_binding(
        self, root: Path, seed_raw: bytes, route: dispatch.StagedGateRoute
    ) -> dispatch.RoleD2FixtureBinding:
        manifest = json.loads(seed_raw)
        return dispatch.role_d2_fixture_binding(
            root=root,
            route=route.value,
            head=self.git(root, "rev-parse", "HEAD").stdout.strip(),
            head_tree=self.git(root, "rev-parse", "HEAD^{tree}").stdout.strip(),
            index_tree=self.git(root, "write-tree").stdout.strip(),
            seed_sha256=hashlib.sha256(seed_raw).hexdigest(),
            seed_entries=manifest["entries"],
        )

    def role_fixture_stderr(self) -> bytes:
        return (
            f"{dispatch.ROLE_D2_FIXTURE_FAILURES[0]}\r\n"
            f"{dispatch.ROLE_D2_FIXTURE_FAILURES[1]} "
            f"({dispatch.ROLE_D2_FIXTURE_TEST})\r\n"
            f"{dispatch.ROLE_D2_FIXTURE_FAILURES[2]}\r\n"
            f"{dispatch.ROLE_D2_FIXTURE_REPORT}: "
            f"missing {dispatch.ROLE_D2_FIXTURE_MISSING_LABEL}\r\n"
            f"FAILED (failures={len(dispatch.ROLE_D2_FIXTURE_FAILURES)})\r\n"
        ).encode()

    def role_fixture_stdout(self, binding: dispatch.RoleD2FixtureBinding) -> bytes:
        gates = tuple(dispatch.GateId(gate_id) for gate_id in binding.gate_ids)
        transcript = dispatch.ExecutedGateTranscript(
            gates,
            binding.argv_sha256,
            len(gates),
            tuple(0 for _ in gates[:-1]) + (1,),
        )
        return (
            b'{"dispatcher":"role-fixture"}\r\n'
            + dispatch._executed_gate_observer_line(transcript).encode("utf-8")
            + b"\r\n"
        )

    def test_every_gate_id_has_one_frozen_code_owned_argv_tuple(self) -> None:
        self.assertEqual(set(dispatch.GATE_COMMANDS), set(finding_guard.GateId))
        expected = {
            dispatch.GateId.LOSSLESS: (
                sys.executable,
                str(ROOT / "references" / "finding_guard.py"),
                "check",
                "--root",
                "<target-root>",
                "--base",
                "HEAD",
            ),
            dispatch.GateId.FINDING_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_finding_guard",
                "tests.test_finding_guard_2",
            ),
            dispatch.GateId.FALSIFIABILITY_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_falsifiable_card_contract",
            ),
            dispatch.GateId.GOAL_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_goal_loop_contract",
            ),
            dispatch.GateId.LIGHTWEIGHT_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_lightweight_contract",
            ),
            dispatch.GateId.REPORT_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_report_content_contract",
                "tests.test_report_content_contract_2",
                "tests.test_report_content_contract_3",
            ),
            dispatch.GateId.REVIEW_CYCLE_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_review_cycle_change_brief_contract",
            ),
            dispatch.GateId.RUNTIME_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_runtime_execution_contract",
                "tests.test_gate_reader_scope_contract",
            ),
            dispatch.GateId.PYTHON_INTEGRATION: (
                sys.executable,
                str(ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--internal-python-integration",
                "--root",
                "<target-root>",
            ),
            dispatch.GateId.SHELL_INTEGRATION: (
                sys.executable,
                str(ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--internal-shell-integration",
                "--root",
                "<target-root>",
            ),
            dispatch.GateId.NODE_INTEGRATION: (
                sys.executable,
                str(ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--internal-node-integration",
                "--root",
                "<target-root>",
            ),
        }
        self.assertEqual(
            {gate: command.argv for gate, command in dispatch.GATE_COMMANDS.items()},
            expected,
        )

    def test_python_block_starts_with_published_runner_and_all_five_floors(
        self,
    ) -> None:
        self.assertEqual(
            dispatch._PYTHON_BLOCK[0].argv,
            (sys.executable, str(ROOT / "tools" / "concurrent_test_run.py")),
        )
        floors = {
            argument.split("=", 1)[1]
            for command in dispatch._PYTHON_BLOCK
            for argument in command.argv
            if argument.startswith("--include=")
        }
        self.assertEqual(
            floors,
            {
                "references/finding_guard.py",
                "tools/*",
                "references/scratch_workspace.py",
                "references/review-cycle-phase-contract.py",
                "references/learning_report_guard.py",
            },
        )
        for gate in (
            dispatch.GateId.FINDING_READER,
            dispatch.GateId.FALSIFIABILITY_READER,
            dispatch.GateId.GOAL_READER,
            dispatch.GateId.LIGHTWEIGHT_READER,
            dispatch.GateId.REPORT_READER,
            dispatch.GateId.REVIEW_CYCLE_READER,
            dispatch.GateId.RUNTIME_READER,
        ):
            with self.subTest(reader=gate.value):
                # The branch's typed owner expresses what `str(ROOT)` asserted
                # before: `_run_gates` resolves "toolkit" to ROOT itself.
                self.assertEqual(dispatch.GATE_COMMANDS[gate].cwd, "toolkit")
        lossless = dispatch.GATE_COMMANDS[dispatch.GateId.LOSSLESS]
        self.assertEqual(lossless.cwd, "toolkit")
        # Launched from the toolkit, but it must still measure the target.
        self.assertIn("<target-root>", lossless.argv)
        for gate, command in dispatch.GATE_COMMANDS.items():
            with self.subTest(gate=gate.value):
                self.assertIsInstance(command.argv, tuple)
                self.assertTrue(command.argv)
                self.assertNotIn("sh", command.argv[:1])
                with self.assertRaises(FrozenInstanceError):
                    command.argv = ("changed",)  # type: ignore[misc]
        with self.assertRaises(TypeError):
            dispatch.GATE_COMMANDS[finding_guard.GateId.LOSSLESS] = (  # type: ignore[index]
                "changed"
            )

    def test_every_markdown_reader_carries_the_frozen_selector_and_no_one_else_does(
        self,
    ) -> None:
        # OP-01 (`…-1405-…`) put the selector on the reader that was split first.
        # OP-01 (`…-0800-gate-readers-run-whole.md`) puts it on all seven: the
        # selector is a question a gate asks, and a module that declares nothing
        # answers "both gates" and runs whole exactly as before, so carrying it is
        # inert until that module splits. The selector is code-owned and lives in
        # the same frozen table as argv.
        #
        # The reader set is DERIVED from the gate IDs' own `markdown-` prefix, not
        # listed: an eighth reader added without the selector reddens this rather
        # than being silently exempt.
        readers = {
            gate
            for gate in dispatch.GATE_COMMANDS
            if gate.value.startswith("markdown-")
        }
        self.assertEqual(len(readers), 7)
        self.assertEqual(
            {
                gate.value: command.env
                for gate, command in dispatch.GATE_COMMANDS.items()
                if command.env
            },
            {
                gate.value: (("LIFECYCLE_GATE_SCOPE", "staged-artifact"),)
                for gate in readers
            },
        )
        # The whole-tree block carries no selector, so it keeps running every
        # module whole and no check leaves the tree.
        self.assertEqual({command.env for command in dispatch._PYTHON_BLOCK}, {()})
        for gate in sorted(readers, key=lambda item: item.value):
            with self.subTest(reader=gate.value):
                bound = dispatch.commands_for_gate_ids((gate,))
                self.assertEqual(bound[0].env, dispatch.GATE_COMMANDS[gate].env)

    def test_the_overlay_reaches_only_the_command_that_declares_it(self) -> None:
        calls: list[dict[str, object]] = []

        def runner(_argv: tuple[str, ...], **kwargs: object) -> object:
            calls.append(kwargs)
            return SimpleNamespace(returncode=0)

        plan = finding_guard.StagedGatePlan(
            "exact",
            (dispatch.GateId.LOSSLESS, dispatch.GateId.REPORT_READER),
            (),
        )
        dispatch.dispatch_plan(Path.cwd(), plan, runner)
        self.assertEqual(len(calls), 2)
        self.assertNotIn("env", calls[0])
        environment = calls[1]["env"]
        assert isinstance(environment, dict)
        self.assertEqual(
            environment[dispatch.GATE_SCOPE_ENVIRONMENT], "staged-artifact"
        )
        self.assertEqual(environment.get("PATH"), os.environ.get("PATH"))

    def test_the_selector_vocabulary_matches_the_reader_that_reads_it(self) -> None:
        # The literals are deliberately not shared by import — a toolkit-owned
        # executable must never import a `tests` package — so their agreement is
        # asserted instead. Drift is loud rather than silent either way: an unknown
        # selector makes `load_tests` refuse by name.
        #
        # OP-01 (`…-0800-gate-readers-run-whole.md`): there are now three places the
        # vocabulary can be spelled — this dispatcher's literals, the shared
        # `tests/gate_scope.py` every reader consumes, and the reference reader that
        # still carries its own inline copy. Two reconciliations across three copies
        # is the drift this asserts away, so all three are compared HERE and nowhere
        # else; a fourth copy is not the answer to a third.
        from tests import gate_scope as shared
        from tests import test_report_content_contract as reader

        self.assertEqual(dispatch.GATE_SCOPE_ENVIRONMENT, shared.GATE_SCOPE_ENVIRONMENT)
        self.assertEqual(dispatch.GATE_SCOPE_ENVIRONMENT, reader.GATE_SCOPE_ENVIRONMENT)
        self.assertEqual(dispatch.STAGED_ARTIFACT_SCOPE, shared.STAGED_ARTIFACT_SCOPE)
        self.assertEqual(dispatch.STAGED_ARTIFACT_SCOPE, reader.STAGED_ARTIFACT_SCOPE)
        self.assertIn(dispatch.STAGED_ARTIFACT_SCOPE, shared.GATE_SCOPES)
        self.assertIn(dispatch.STAGED_ARTIFACT_SCOPE, reader.GATE_SCOPES)
        # The whole declared-class vocabulary, not only the one name the dispatcher
        # happens to write today: a class renamed in one copy and not the other is
        # what silently narrows a sweep onto nothing.
        for name in (
            "STAGED_ARTIFACT_SCOPE",
            "WHOLE_TREE_SCOPE",
            "CORPUS_SWEEP_SCOPE",
            "GATE_SCOPES",
            "GATE_SELECTORS",
            "SCOPE_GATES",
            "GATE_SCOPE_ATTRIBUTE",
            "GATE_SCOPE_ENVIRONMENT",
            "STAGED_SUBJECT_ENVIRONMENT",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    getattr(shared, name),
                    getattr(reader, name),
                    f"{name} has drifted between tests/gate_scope.py and the "
                    "reference reader it was copied from",
                )
        # OP-01 (`…-0559-…`): the staged-subject selector is reconciled here too,
        # rather than in a second copy of the vocabulary. Both readers must actually
        # parse what this dispatcher writes, so the round trip is asserted and not
        # only the name.
        self.assertEqual(
            dispatch.STAGED_SUBJECT_ENVIRONMENT, shared.STAGED_SUBJECT_ENVIRONMENT
        )
        self.assertEqual(
            dispatch.STAGED_SUBJECT_ENVIRONMENT, reader.STAGED_SUBJECT_ENVIRONMENT
        )
        subject = dispatch._staged_subject_json(("docs/impl-guides/a.md",))
        with patch.dict(os.environ, {dispatch.STAGED_SUBJECT_ENVIRONMENT: subject}):
            self.assertEqual(
                shared.staged_subject_paths(), frozenset({"docs/impl-guides/a.md"})
            )
            self.assertEqual(
                reader.staged_subject_paths(), frozenset({"docs/impl-guides/a.md"})
            )
        # The copy is reconciled on what it REFUSES, not only on what it names: a
        # shared parser that quietly stopped refusing one shape would keep every
        # constant equal and still narrow six gates onto a subject nobody
        # validated. Same input, same refusal, same message.
        for raw in ('"a.md"', "[]", "[", '["/etc/passwd"]', '["../outside.md"]'):
            with (
                self.subTest(raw=raw),
                patch.dict(os.environ, {dispatch.STAGED_SUBJECT_ENVIRONMENT: raw}),
            ):
                with self.assertRaises(RuntimeError) as by_shared:
                    shared.staged_subject_paths()
                with self.assertRaises(RuntimeError) as by_reader:
                    reader.staged_subject_paths()
                self.assertEqual(
                    str(by_shared.exception), str(by_reader.exception), raw
                )

    def test_the_staged_subject_binding_names_no_gate_by_identity(self) -> None:
        # The other half of the same claim, and the one a live-table assertion
        # cannot make: there is no gate name in the binding site to delete. Read
        # by AST rather than by substring, so a comment mentioning a gate — this
        # function's docstring does — is not mistaken for a branch on one.
        # `GateId` itself is still referenced as a TYPE (`type(gate) is not
        # GateId`), which is the closed-identity check and not a named exception,
        # so only member access is refused.
        import ast

        source = Path(dispatch.__file__ or "").read_text(encoding="utf-8")
        function = next(
            node
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.FunctionDef)
            and node.name == "commands_for_gate_ids"
        )
        named = sorted(
            {
                node.attr
                for node in ast.walk(function)
                if isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id == "GateId"
            }
        )
        self.assertEqual(named, [])

    def test_the_staged_subject_reaches_every_command_declaring_the_selector(
        self,
    ) -> None:
        # OP-01 (`…-0800-…`): the binding used to name `REPORT_READER`, so a reader
        # split later would have silently kept sweeping the whole corpus on the
        # staged path until somebody edited that line. It is derived now — a command
        # that asks which declared class the gate wants receives the subject its
        # sweeps can narrow to — and this asserts the derivation over the LIVE table
        # rather than over a list of gates repeated here.
        declaring = tuple(
            gate
            for gate, command in dispatch.GATE_COMMANDS.items()
            if any(name == dispatch.GATE_SCOPE_ENVIRONMENT for name, _ in command.env)
        )
        self.assertEqual(len(declaring), 7)
        bound = dispatch.commands_for_gate_ids(
            tuple(dispatch.GATE_COMMANDS),
            Path.cwd(),
            ("docs/impl-guides/b.md", "docs/impl-guides/a.md"),
        )
        received = {
            gate
            for gate, command in zip(dispatch.GATE_COMMANDS, bound, strict=True)
            if any(
                name == dispatch.STAGED_SUBJECT_ENVIRONMENT for name, _ in command.env
            )
        }
        self.assertEqual(received, set(declaring))
        for gate, command in zip(dispatch.GATE_COMMANDS, bound, strict=True):
            environment = dict(command.env)
            if gate in declaring:
                self.assertEqual(
                    environment[dispatch.ARTIFACT_TARGET_ROOT_ENVIRONMENT],
                    str(Path.cwd().resolve()),
                )
            else:
                self.assertNotIn(dispatch.ARTIFACT_TARGET_ROOT_ENVIRONMENT, environment)

    def test_the_staged_subject_reaches_a_reader_end_to_end(self) -> None:
        calls: list[dict[str, object]] = []

        def runner(_argv: tuple[str, ...], **kwargs: object) -> object:
            calls.append(kwargs)
            return SimpleNamespace(returncode=0)

        plan = finding_guard.StagedGatePlan(
            "exact",
            (dispatch.GateId.LOSSLESS, dispatch.GateId.REPORT_READER),
            (
                self.evidence(
                    "docs/impl-guides/b.md", finding_guard.StagedRole.IMPLEMENTATION
                ),
                self.evidence(
                    "docs/impl-guides/a.md", finding_guard.StagedRole.IMPLEMENTATION
                ),
            ),
        )
        dispatch.dispatch_plan(Path.cwd(), plan, runner)
        # The lossless guard declares no selector, so it receives no subject.
        self.assertNotIn("env", calls[0])
        environment = calls[1]["env"]
        assert isinstance(environment, dict)
        # Sorted and deduplicated, so the same staged set always writes the same
        # value; two staged reports bind both.
        self.assertEqual(
            environment[dispatch.STAGED_SUBJECT_ENVIRONMENT],
            '["docs/impl-guides/a.md","docs/impl-guides/b.md"]',
        )
        self.assertEqual(
            environment[dispatch.GATE_SCOPE_ENVIRONMENT], "staged-artifact"
        )
        self.assertEqual(
            environment[dispatch.ARTIFACT_TARGET_ROOT_ENVIRONMENT],
            str(Path.cwd().resolve()),
        )

    def test_an_unsafe_staged_subject_ends_the_dispatch_rather_than_being_dropped(
        self,
    ) -> None:
        for unsafe in ("/etc/passwd", "../outside.md", "docs\\a.md", " a.md", ""):
            with (
                self.subTest(path=unsafe),
                self.assertRaisesRegex(dispatch.DispatchRefused, "not safe to bind"),
            ):
                dispatch.commands_for_gate_ids(
                    (dispatch.GateId.REPORT_READER,), None, (unsafe,)
                )

    def test_the_staged_subject_binding_leaves_the_executed_transcript_unchanged(
        self,
    ) -> None:
        # `_argv_sha256` digests `argv` only, so binding a subject through `env`
        # cannot move the executed-gate transcript. Asserted rather than assumed.
        plain = dispatch.commands_for_gate_ids((dispatch.GateId.REPORT_READER,))
        bound = dispatch.commands_for_gate_ids(
            (dispatch.GateId.REPORT_READER,), None, ("docs/impl-guides/a.md",)
        )
        self.assertEqual(plain[0].argv, bound[0].argv)
        self.assertEqual(
            dispatch._argv_sha256(plain[0]), dispatch._argv_sha256(bound[0])
        )
        self.assertEqual(plain[0].env, bound[0].env[:1])
        self.assertEqual(len(bound[0].env), 2)

    def evidence(self, path: str, role: finding_guard.StagedRole):
        return finding_guard.StagedPathEvidence(path, "A", role, "shape", "reason")

    def executable_plan(self, *evidence: object) -> finding_guard.StagedGatePlan:
        return finding_guard.StagedGatePlan(
            "exact",
            (dispatch.GateId.LOSSLESS,),
            tuple(evidence),  # type: ignore[arg-type]
            (),
        )

    def test_a_mixed_role_staged_set_is_refused_before_any_subprocess(self) -> None:
        # IV-21: `16aa807` carries a `docs/audits/` source report beside a
        # `docs/impl-guides/` implementation report of a different lineage, against
        # CLAUDE.md's own "staging no unrelated work". The convention had no reader.
        calls: list[object] = []

        def runner(*args: object, **kwargs: object) -> object:
            calls.append((args, kwargs))
            return SimpleNamespace(returncode=0)

        plan = self.executable_plan(
            self.evidence(
                "docs/audits/operator-findings-20260903-1444.md",
                finding_guard.StagedRole.SOURCE,
            ),
            self.evidence(
                "docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md",
                finding_guard.StagedRole.IMPLEMENTATION,
            ),
        )
        with self.assertRaises(dispatch.DispatchRefused) as refusal:
            dispatch.dispatch_plan(Path.cwd(), plan, runner)
        message = str(refusal.exception)
        self.assertEqual(calls, [], "a mixed-role set spawns nothing")
        for named in (
            "docs/audits/operator-findings-20260903-1444.md -> source",
            "docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md "
            "-> implementation",
        ):
            self.assertIn(named, message)

    def test_a_same_role_or_single_path_staged_set_is_still_admitted(self) -> None:
        # The refusal is on role mixing, not on cardinality: two reports of one role
        # are one round's work, and a non-lifecycle neighbour is not a second role.
        def runner(*_args: object, **_kwargs: object) -> object:
            return SimpleNamespace(returncode=0)

        same_role = self.executable_plan(
            self.evidence("docs/audits/a.md", finding_guard.StagedRole.SOURCE),
            self.evidence("docs/audits/b.md", finding_guard.StagedRole.SOURCE),
        )
        alone = self.executable_plan(
            self.evidence("docs/audits/a.md", finding_guard.StagedRole.SOURCE)
        )
        beside_documentation = self.executable_plan(
            self.evidence("docs/audits/a.md", finding_guard.StagedRole.SOURCE),
            self.evidence("README.md", finding_guard.StagedRole.DOCUMENTATION),
            self.evidence("tools/x.py", finding_guard.StagedRole.EXECUTABLE),
            self.evidence("docs/other.md", finding_guard.StagedRole.UNKNOWN),
        )
        for plan in (same_role, alone, beside_documentation):
            self.assertEqual(dispatch.mixed_lifecycle_roles(plan), ())
            self.assertEqual(len(dispatch.dispatch_plan(Path.cwd(), plan, runner)), 1)

    def test_a_real_mixed_role_index_is_refused_by_the_cli(self) -> None:
        directory, root, _ = self.staged_lifecycle_package()
        with directory:
            stderr = io.StringIO()
            with (
                patch.object(
                    sys, "argv", ["dispatch", "--root", str(root), "--execute"]
                ),
                redirect_stdout(io.StringIO()),
                redirect_stderr(stderr),
            ):
                self.assertEqual(dispatch.main(), 1)
            message = stderr.getvalue()
            self.assertIn("staged set mixes lifecycle roles", message)
            self.assertIn("docs/audits/review.md -> source", message)
            self.assertIn("docs/impl-guides/guide.md -> guide-goal-plan", message)

    def lightweight_ceiling_reading(
        self, stem: str
    ) -> tuple[finding_guard.StagedGatePlan, subprocess.CompletedProcess[str]]:
        """The real lightweight reader's ceiling sweep over a staged implementation report.

        The sweep lists `ROOT`'s own tracked paths, so a foreign target's staged name never
        reaches it. A throwaway `GIT_INDEX_FILE` stages the name in the toolkit's index
        without touching the real one, and the argv gains `-k` so only the ceiling reading
        runs: the dispatcher's fixed argv, environment overlay and return code are the
        subject, not the other 76 tests of the module.
        """

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        target = Path(directory.name)
        for args in (
            ("init", "-q"),
            ("config", "user.email", "test@example.com"),
            ("config", "user.name", "Test"),
        ):
            self.git(target, *args)
        relative = f"docs/impl-guides/{stem}-impl-report-20261013-1200.md"
        (target / relative).parent.mkdir(parents=True)
        (target / relative).write_text(IMPLEMENTATION_REPORT, encoding="utf-8")
        self.git(target, "add", "--", relative)
        plan = dispatch.derive_staged_gate_plan(target)
        self.assertEqual(
            [item.role for item in plan.evidence],
            [finding_guard.StagedRole.IMPLEMENTATION],
        )
        self.assertIn(dispatch.GateId.LIGHTWEIGHT_READER, plan.gates)
        only_lightweight = finding_guard.StagedGatePlan(
            plan.disposition, (dispatch.GateId.LIGHTWEIGHT_READER,), plan.evidence
        )
        index = Path(directory.name) / "toolkit-index"
        blob = self.git(ROOT, "rev-parse", "HEAD:README.md").stdout.strip()
        env = {**os.environ, "GIT_INDEX_FILE": str(index)}
        for args in (
            ["git", "-C", str(ROOT), "read-tree", "HEAD"],
            [
                "git",
                "-C",
                str(ROOT),
                "update-index",
                "--add",
                "--cacheinfo",
                f"100644,{blob},{relative}",
            ],
        ):
            subprocess.run(args, check=True, capture_output=True, env=env)

        def ceiling_only(argv: tuple[str, ...], **kwargs: object) -> object:
            return subprocess.run(
                (
                    *argv,
                    "-k",
                    "test_no_tracked_path_component_exceeds_the_write_path_ceiling",
                ),
                capture_output=True,
                text=True,
                **kwargs,  # type: ignore[arg-type]
            )

        with patch.dict(os.environ, {"GIT_INDEX_FILE": str(index)}):
            (result,) = dispatch.dispatch_plan(ROOT, only_lightweight, ceiling_only)
        return plan, result  # type: ignore[return-value]

    def test_a_staged_implementation_report_over_the_write_ceiling_is_refused(
        self,
    ) -> None:
        """IV-01: the lifecycle role runs the reader that sweeps its own path.

        Before the fix a 234-byte implementation-report basename planned no lightweight
        reader at all, so the commit gate passed a name the write path cannot create. The
        within-ceiling control keeps the refusal from being a reader that fails everything.
        """

        over_plan, over = self.lightweight_ceiling_reading("x" * 205)
        self.assertEqual(len(Path(over_plan.evidence[0].path).name.encode()), 234)
        self.assertNotEqual(over.returncode, 0, over.stderr)
        self.assertIn("is 234 bytes, over the 229-byte ceiling", over.stderr)

        _within_plan, within = self.lightweight_ceiling_reading("x")
        self.assertEqual(within.returncode, 0, within.stderr)
        self.assertIn("Ran 1 test", within.stderr)
        self.assertNotIn("skipped", within.stderr)

    def test_unknown_duplicate_and_refused_plans_start_no_subprocess(self) -> None:
        with self.assertRaisesRegex(dispatch.DispatchRefused, "closed GateId"):
            dispatch.commands_for_gate_ids(("lossless",))  # type: ignore[arg-type]
        with self.assertRaisesRegex(dispatch.DispatchRefused, "closed GateId"):
            dispatch.commands_for_gate_ids(("read-how-command",))  # type: ignore[arg-type]
        with self.assertRaisesRegex(dispatch.DispatchRefused, "duplicate gate ID"):
            dispatch.commands_for_gate_ids(
                (dispatch.GateId.LOSSLESS, dispatch.GateId.LOSSLESS)
            )

        calls: list[object] = []

        def runner(*args: object, **kwargs: object) -> object:
            calls.append((args, kwargs))
            return SimpleNamespace(returncode=0)

        plan = finding_guard.StagedGatePlan(
            "refused", (), (), ("foreign path ../outside",)
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "foreign path"):
            dispatch.dispatch_plan(Path.cwd(), plan, runner)
        self.assertEqual(calls, [])

    def test_dispatch_uses_shell_false_and_preserves_the_fixed_argv(self) -> None:
        calls: list[tuple[tuple[str, ...], dict[str, object]]] = []

        def runner(argv: tuple[str, ...], **kwargs: object) -> object:
            calls.append((argv, kwargs))
            return SimpleNamespace(returncode=0)

        plan = finding_guard.StagedGatePlan(
            "exact",
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.REPORT_READER,
            ),
            (),
        )
        dispatch.dispatch_plan(Path.cwd(), plan, runner)

        self.assertEqual(
            [argv for argv, _ in calls],
            [
                command.argv
                for command in dispatch.commands_for_gate_ids(plan.gates, Path.cwd())
            ],
        )
        self.assertTrue(all(kwargs["shell"] is False for _, kwargs in calls))
        self.assertTrue(all(kwargs["check"] is False for _, kwargs in calls))

    def test_foreign_target_keeps_executable_and_cwd_ownership_separate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            commands = dispatch.commands_for_gate_ids(
                (
                    dispatch.GateId.LOSSLESS,
                    dispatch.GateId.REPORT_READER,
                    dispatch.GateId.PYTHON_INTEGRATION,
                ),
                target,
            )

        self.assertEqual(
            [command.executable_root for command in commands],
            [str(ROOT), str(ROOT), str(ROOT)],
        )
        self.assertEqual(
            [command.cwd for command in commands],
            ["toolkit", "toolkit", "target"],
        )
        self.assertEqual(commands[0].argv[1], str(ROOT / "references/finding_guard.py"))
        self.assertEqual(
            commands[2].argv[1], str(ROOT / "tools/lifecycle_gate_dispatch.py")
        )
        self.assertNotIn("tools/lifecycle_gate_dispatch.py", commands[0].argv[1])
        self.assertNotIn("references/finding_guard.py", commands[2].argv[1])

    def test_dispatch_refuses_a_command_owned_by_the_target_tree(self) -> None:
        plan = finding_guard.StagedGatePlan("exact", (dispatch.GateId.LOSSLESS,), ())
        command = dispatch.GateCommand(
            dispatch.GATE_COMMANDS[dispatch.GateId.LOSSLESS].argv,
            "target",
            executable_root="/foreign/lookalike",
        )
        with (
            patch.object(dispatch, "commands_for_gate_ids", return_value=(command,)),
            self.assertRaisesRegex(dispatch.DispatchRefused, "installed toolkit"),
        ):
            dispatch.dispatch_plan(Path("/foreign"), plan)

    def test_real_foreign_lossless_gate_reads_target_through_installed_guard(
        self,
    ) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        target = Path(directory.name)
        self.git(target, "init", "-q")
        self.git(target, "config", "user.email", "test@example.com")
        self.git(target, "config", "user.name", "Test")
        self.git(target, "commit", "--allow-empty", "-qm", "base")
        report = target / "docs/audits/review.md"
        report.parent.mkdir(parents=True)
        report.write_text(SOURCE_WITH_MARKER, encoding="utf-8")
        self.git(target, "add", "--", "docs/audits/review.md")
        plan = finding_guard.StagedGatePlan("exact", (dispatch.GateId.LOSSLESS,), ())

        results = dispatch.dispatch_plan(target, plan)

        self.assertEqual(tuple(result.returncode for result in results), (0,))
        self.assertFalse((target / "MARKER").exists())

    def test_marker_writing_read_how_is_inert_and_cannot_change_argv(self) -> None:
        directory, root = self.staged_source()
        self.addCleanup(directory.cleanup)
        calls: list[tuple[str, ...]] = []

        def runner(argv: tuple[str, ...], **_kwargs: object) -> object:
            calls.append(argv)
            return SimpleNamespace(returncode=0)

        plan, _results = dispatch.dispatch_staged(root, runner=runner)

        self.assertEqual(plan.evidence[0].role, finding_guard.StagedRole.SOURCE)
        self.assertEqual(
            calls,
            [
                command.argv
                for command in dispatch.commands_for_gate_ids(plan.gates, root)
            ],
        )
        flattened = " ".join(part for argv in calls for part in argv)
        self.assertNotIn("MARKER", flattened)
        self.assertNotIn("open(", flattened)
        self.assertFalse((root / "MARKER").exists())

    def test_actual_retained_publication_dispatches_readers_and_mixed_code_integrates(
        self,
    ) -> None:
        from tools import round_close

        self.assertEqual(
            round_close.RETAINED_BYTE_LIMIT, finding_guard._RETAINED_EVIDENCE_BYTES
        )
        with (
            tempfile.TemporaryDirectory() as target_directory,
            tempfile.TemporaryDirectory() as record_directory,
        ):
            root, records = Path(target_directory), Path(record_directory)
            self.git(root, "init", "-q")
            (records / "capture.json").write_text('{"observed_head":"abc"}\n')
            (records / "gate.txt").write_text("PASS; this text is never executed\n")
            (records / "reading.md").write_text("# Reading\n")
            retained = round_close.retain(
                root=root, delivery_round=1, records=records, files=()
            )
            self.assertEqual(len(retained["copied"]), 3)
            (root / "docs/cycle-state/stages.md").write_text("# Stage register\n")
            self.git(root, "add", "--", "docs")
            calls: list[tuple[str, ...]] = []

            def runner(argv: tuple[str, ...], **_kwargs: object) -> object:
                calls.append(argv)
                return SimpleNamespace(returncode=0)

            plan, results = dispatch.dispatch_staged(root, runner=runner)
            self.assertEqual(plan.gates, finding_guard._MARKDOWN_FULL)
            self.assertEqual(len(results), len(finding_guard._MARKDOWN_FULL))
            self.assertTrue(any("check" in argv for argv in calls))
            self.assertFalse(
                any(
                    "--internal-" in argument or "concurrent_test_run" in argument
                    for argv in calls
                    for argument in argv
                )
            )
            calls.clear()
            (root / "package.json").write_text('{"scripts":{"test":"exit 1"}}\n')
            self.git(root, "add", "--", "package.json")
            mixed, _ = dispatch.dispatch_staged(root, runner=runner)
            # Not this toolkit's checkout: its readers stay beside the integration.
            self.assertEqual(
                mixed.gates,
                finding_guard._MARKDOWN_FULL + finding_guard._EXECUTABLE_FULL[1:],
            )
            self.assertTrue(
                any("--internal-python-integration" in argv for argv in calls)
            )

    def test_gate_plan_cli_is_evidence_only(self) -> None:
        directory, root = self.staged_source()
        self.addCleanup(directory.cleanup)

        result = subprocess.run(
            [
                sys.executable,
                str(
                    Path(__file__).resolve().parents[1] / "references/finding_guard.py"
                ),
                "gate-plan",
                "--root",
                str(root),
                "--path",
                "docs/audits/review.md",
            ],
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        evidence = json.loads(result.stdout)
        self.assertEqual(evidence["disposition"], "exact")
        self.assertNotIn("route", evidence)
        self.assertIn("lossless", evidence["gates"])
        self.assertNotIn("argv", evidence)
        self.assertFalse((root / "MARKER").exists())

    def test_dispatch_stops_after_the_first_red_fixed_command(self) -> None:
        calls: list[tuple[str, ...]] = []

        def runner(argv: tuple[str, ...], **_kwargs: object) -> object:
            calls.append(argv)
            return SimpleNamespace(returncode=7 if len(calls) == 1 else 0)

        plan = finding_guard.StagedGatePlan(
            "exact",
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.REPORT_READER,
            ),
            (),
        )
        results = dispatch.dispatch_plan(Path.cwd(), plan, runner)

        self.assertEqual([result.returncode for result in results], [7])
        self.assertEqual(len(calls), 1)

    def test_empty_and_unmapped_gate_sets_refuse_before_dispatch(self) -> None:
        with self.assertRaisesRegex(dispatch.DispatchRefused, "missing gate IDs"):
            dispatch.commands_for_gate_ids(())
        with (
            patch.object(dispatch, "GATE_COMMANDS", {}),
            self.assertRaisesRegex(dispatch.DispatchRefused, "unmapped gate ID"),
        ):
            dispatch.commands_for_gate_ids((dispatch.GateId.LOSSLESS,))

    def test_internal_python_returns_last_status_or_refuses_empty_block(self) -> None:
        # The toolkit block is this checkout's own suite, so name the checkout
        # rather than trusting the directory the suite happens to run from.
        with patch.object(
            dispatch,
            "_run_fixed",
            return_value=(SimpleNamespace(returncode=7),),
        ) as run:
            self.assertEqual(dispatch._internal_python(dispatch.ROOT), 7)
        self.assertIs(run.call_args.args[0], dispatch._PYTHON_BLOCK)
        with patch.object(dispatch, "_run_fixed", return_value=()):
            self.assertEqual(dispatch._internal_python(dispatch.ROOT), 1)

    def test_internal_python_never_runs_the_toolkit_block_for_another_root(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            self.git(root, "init", "-q")
            (root / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
            self.git(root, "add", "--", "app.py")
            stderr = io.StringIO()
            with (
                patch.object(
                    dispatch,
                    "_run_fixed",
                    side_effect=AssertionError("the toolkit block started"),
                ) as run,
                redirect_stderr(stderr),
            ):
                self.assertEqual(dispatch._internal_python(root), 2)
        run.assert_not_called()
        self.assertEqual(
            stderr.getvalue(),
            f"python integration not gated: {root} commits no "
            ".plumbrule/integration-gate.json at HEAD for app.py; the toolkit suite "
            "never gates another repository, and bytes gated elsewhere commit "
            "through --commit-index\n",
        )

    def test_execute_flushes_its_plan_before_the_first_gate(self) -> None:
        """A cancelled `--execute` keeps its plan record (Asystent kept 118 B)."""

        directory, root = self.staged_source()
        self.addCleanup(directory.cleanup)
        # Outside the repository: an untracked record there would refuse the plan.
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        record = Path(scratch.name) / "plan.jsonl"
        started = Path(scratch.name) / "gate-started"
        # The first gate announces itself and then hangs, exactly the state a
        # cancelled run was killed in. Stdout is a file, so block-buffered.
        program = (
            "import pathlib, sys, time\n"
            f"sys.path.insert(0, {str(ROOT)!r})\n"
            "from tools import lifecycle_gate_dispatch as dispatch\n"
            "def hang(root, plan, runner=None, capture_output=False):\n"
            f"    pathlib.Path({str(started)!r}).touch()\n"
            "    time.sleep(120)\n"
            "dispatch.dispatch_plan = hang\n"
            "raise SystemExit(dispatch.main())\n"
        )
        with record.open("wb") as stdout:
            child = subprocess.Popen(
                [sys.executable, "-c", program, "--root", str(root), "--execute"],
                stdout=stdout,
                stderr=subprocess.DEVNULL,
            )
            try:
                deadline = time.monotonic() + 60
                while not started.exists() and time.monotonic() < deadline:
                    if child.poll() is not None:
                        break
                    time.sleep(0.05)
                self.assertTrue(started.exists(), "the first gate never started")
            finally:
                child.terminate()
                child.wait(timeout=30)
        self.assertEqual(child.returncode, -15)
        lines = record.read_bytes().decode("utf-8").splitlines()
        self.assertEqual(len(lines), 1, lines)
        self.assertEqual(
            json.loads(lines[0])["paths"][0]["path"], "docs/audits/review.md"
        )

    def test_tracked_shell_paths_are_nul_safe_and_report_git_failure(self) -> None:
        success = SimpleNamespace(
            returncode=0,
            stdout=b"bin/one.sh\0space dir/two.sh\0",
            stderr=b"",
        )
        failure = SimpleNamespace(returncode=9, stdout=b"", stderr=b"bad git\xff")
        with patch.object(dispatch.subprocess, "run", return_value=success) as run:
            paths, error = dispatch._tracked_shell_paths(Path.cwd())
        self.assertEqual(paths, ("bin/one.sh", "space dir/two.sh"))
        self.assertIsNone(error)
        self.assertIs(run.call_args.kwargs["shell"], False)
        with patch.object(dispatch.subprocess, "run", return_value=failure):
            paths, error = dispatch._tracked_shell_paths(Path.cwd())
        self.assertEqual(paths, ())
        self.assertEqual(error, "bad git�")

    def test_internal_shell_refuses_listing_error_skips_empty_and_uses_fixed_argv(
        self,
    ) -> None:
        stderr = io.StringIO()
        with (
            patch.object(dispatch, "_tracked_shell_paths", return_value=((), "bad")),
            redirect_stderr(stderr),
        ):
            self.assertEqual(dispatch._internal_shell(Path.cwd()), 1)
        self.assertIn("shell integration refused: bad", stderr.getvalue())

        with patch.object(dispatch, "_tracked_shell_paths", return_value=((), None)):
            self.assertEqual(dispatch._internal_shell(Path.cwd()), 0)

        result = SimpleNamespace(returncode=3)
        with (
            patch.object(
                dispatch,
                "_tracked_shell_paths",
                return_value=(("one.sh", "space dir/two.sh"), None),
            ),
            patch.object(dispatch.subprocess, "run", return_value=result) as run,
        ):
            self.assertEqual(dispatch._internal_shell(Path.cwd()), 3)
        self.assertEqual(
            run.call_args.args[0],
            ("shellcheck", "--severity=error", "--", "one.sh", "space dir/two.sh"),
        )
        self.assertIs(run.call_args.kwargs["shell"], False)

    def test_npm_audit_uses_two_fixed_shell_false_commands(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            results = [SimpleNamespace(returncode=6), SimpleNamespace(returncode=4)]
            with patch.object(dispatch.subprocess, "run", side_effect=results) as run:
                self.assertEqual(dispatch._npm_audit(root), 4)
        self.assertEqual(run.call_args_list[0].args[0], ("npm", "audit", "--json"))
        self.assertEqual(
            run.call_args_list[1].args[0][0:2], ("node", "quality/check-npm-audit.js")
        )
        self.assertTrue(
            all(call.kwargs["shell"] is False for call in run.call_args_list)
        )

    def test_node_project_resolver_distinguishes_absence_from_malformed_json(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertIsNone(dispatch._node_project_root(root))

            (root / "package.json").write_text("{not json\n", encoding="utf-8")

            self.assertEqual(dispatch._node_project_root(root), root)

    def test_internal_node_skips_a_missing_subject_by_name_before_commands(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stdout = io.StringIO()
            with (
                patch.object(
                    dispatch,
                    "_run_fixed",
                    side_effect=AssertionError("a Node command started"),
                ),
                patch.object(
                    dispatch,
                    "_npm_audit",
                    side_effect=AssertionError("the Node audit started"),
                ),
                redirect_stdout(stdout),
            ):
                self.assertEqual(dispatch._internal_node(root), 0)

        self.assertEqual(
            stdout.getvalue(),
            "node integration skipped: target root has no package.json\n",
        )

    def test_internal_node_treats_malformed_manifest_as_a_gate_failure(self) -> None:
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(os.environ, {dispatch.PROJECT_GATE_ENVIRONMENT: "1"}),
        ):
            root = Path(directory)
            (root / "package.json").write_text("{not json\n", encoding="utf-8")
            self.assertEqual(dispatch._node_project_root(root), root)
            with patch.object(
                dispatch,
                "_run_fixed",
                return_value=(SimpleNamespace(returncode=2),),
            ) as run:
                self.assertEqual(dispatch._internal_node(root), 2)

        self.assertEqual(run.call_args.args[0][0].argv, ("npm", "ci"))

    def test_internal_node_propagates_each_boundary_and_final_status(self) -> None:
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(os.environ, {dispatch.PROJECT_GATE_ENVIRONMENT: "1"}),
        ):
            root = Path(directory)
            (root / "package.json").write_text("{}\n", encoding="utf-8")
            with patch.object(dispatch, "_run_fixed", return_value=()):
                self.assertEqual(dispatch._internal_node(root), 1)
            with patch.object(
                dispatch, "_run_fixed", return_value=(SimpleNamespace(returncode=2),)
            ):
                self.assertEqual(dispatch._internal_node(root), 2)
            with (
                patch.object(
                    dispatch,
                    "_run_fixed",
                    return_value=(SimpleNamespace(returncode=0),),
                ),
                patch.object(dispatch, "_npm_audit", return_value=5),
            ):
                self.assertEqual(dispatch._internal_node(root), 5)
            with (
                patch.object(
                    dispatch,
                    "_run_fixed",
                    side_effect=[
                        (SimpleNamespace(returncode=0),),
                        (SimpleNamespace(returncode=8),),
                    ],
                ) as run,
                patch.object(dispatch, "_npm_audit", return_value=0),
            ):
                self.assertEqual(dispatch._internal_node(root), 8)
        self.assertEqual(
            tuple(command.argv for command in run.call_args_list[1].args[0]),
            tuple(
                ("npm", "run", script)
                for script in ("test", "test:coverage", "format:check", "lint")
            ),
        )

    def test_plan_json_preserves_evidence_without_argv(self) -> None:
        plan = finding_guard.StagedGatePlan(
            "exact",
            (dispatch.GateId.LOSSLESS,),
            (
                finding_guard.StagedPathEvidence(
                    "docs/audits/review.md",
                    "added",
                    finding_guard.StagedRole.SOURCE,
                    "findings+handoff",
                    "recognized source",
                ),
            ),
        )
        payload = json.loads(dispatch._plan_json(plan))
        self.assertEqual(payload["gates"], ["lossless"])
        # No route key: the plan has one mechanism, so there is nothing to echo.
        self.assertNotIn("route", payload)
        self.assertEqual(payload["paths"][0]["role"], "source")
        self.assertNotIn("argv", payload)
        with self.assertRaisesRegex(
            dispatch.DispatchRefused,
            "capture path and resolved commit must be recorded together",
        ):
            dispatch._plan_json(plan, capture_path=Path("capture.json"))

    def test_main_routes_internal_modes_and_refuses_invalid_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            missing = root / "missing"
            stderr = io.StringIO()
            with (
                patch.object(sys, "argv", ["dispatch", "--root", str(missing)]),
                redirect_stderr(stderr),
            ):
                self.assertEqual(dispatch.main(), 1)
            self.assertIn("is not a directory", stderr.getvalue())

            modes = (
                ("--internal-python-integration", "_internal_python"),
                ("--internal-shell-integration", "_internal_shell"),
                ("--internal-node-integration", "_internal_node"),
            )
            for flag, target in modes:
                with self.subTest(flag=flag):
                    with (
                        patch.object(
                            sys, "argv", ["dispatch", "--root", str(root), flag]
                        ),
                        patch.object(dispatch, target, return_value=6) as routed,
                    ):
                        self.assertEqual(dispatch.main(), 6)
                    routed.assert_called_once_with(root.resolve())

    def test_main_prints_plan_and_executes_only_executable_plan(self) -> None:
        executable = finding_guard.StagedGatePlan(
            "exact", (finding_guard.GateId.LOSSLESS,), ()
        )
        refused = finding_guard.StagedGatePlan("refused", (), (), ("dirty",))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stdout = io.StringIO()
            with (
                patch.object(sys, "argv", ["dispatch", "--root", str(root)]),
                patch.object(
                    dispatch, "derive_staged_gate_plan", return_value=executable
                ),
                patch.object(dispatch, "dispatch_plan") as run,
                redirect_stdout(stdout),
            ):
                self.assertEqual(dispatch.main(), 0)
            run.assert_not_called()
            self.assertEqual(json.loads(stdout.getvalue())["disposition"], "exact")

            with (
                patch.object(sys, "argv", ["dispatch", "--root", str(root)]),
                patch.object(dispatch, "derive_staged_gate_plan", return_value=refused),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(dispatch.main(), 1)

            with (
                patch.object(
                    sys,
                    "argv",
                    ["dispatch", "--root", str(root), "--execute"],
                ),
                patch.object(
                    dispatch, "derive_staged_gate_plan", return_value=executable
                ),
                patch.object(
                    dispatch,
                    "dispatch_plan",
                    return_value=(SimpleNamespace(returncode=9),),
                ) as run,
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(dispatch.main(), 9)
            run.assert_called_once_with(root.resolve(), executable)

            stderr = io.StringIO()
            with (
                patch.object(
                    sys,
                    "argv",
                    ["dispatch", "--root", str(root), "--execute"],
                ),
                patch.object(
                    dispatch, "derive_staged_gate_plan", return_value=executable
                ),
                patch.object(
                    dispatch,
                    "dispatch_plan",
                    side_effect=dispatch.DispatchRefused("closed"),
                ),
                redirect_stdout(io.StringIO()),
                redirect_stderr(stderr),
            ):
                self.assertEqual(dispatch.main(), 1)
            self.assertIn("dispatcher refused: closed", stderr.getvalue())

    def test_observer_records_only_executed_fixed_commands_and_binds_each_argv(
        self,
    ) -> None:
        plan = finding_guard.StagedGatePlan(
            "exact",
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.REPORT_READER,
                dispatch.GateId.RUNTIME_READER,
            ),
            (),
        )
        results = (SimpleNamespace(returncode=0), SimpleNamespace(returncode=7))
        transcript = dispatch.executed_gate_transcript(plan, results)
        self.assertEqual(transcript.gate_ids, plan.gates[:2])
        self.assertEqual(
            transcript.argv_sha256,
            tuple(
                dispatch._argv_sha256(dispatch.GATE_COMMANDS[gate])
                for gate in plan.gates[:2]
            ),
        )
        self.assertEqual(transcript.launched, 2)
        self.assertEqual(transcript.exit_codes, (0, 7))
        self.assertEqual(transcript.launched, len(transcript.gate_ids))
        self.assertEqual(len(transcript.argv_sha256), len(transcript.gate_ids))

        line = dispatch._executed_gate_observer_line(transcript)
        self.assertEqual(dispatch.parse_executed_gate_observer_line(line), transcript)
        payload = json.loads(line.removeprefix(dispatch.OPTIMIZATION_OBSERVER_PREFIX))
        assert isinstance(payload["argv_sha256"], list)
        payload["argv_sha256"][1] = "0" * 64
        altered = dispatch.OPTIMIZATION_OBSERVER_PREFIX + json.dumps(
            payload, separators=(",", ":"), sort_keys=True
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "argv hashes"):
            dispatch.parse_executed_gate_observer_line(altered)

        payload = json.loads(line.removeprefix(dispatch.OPTIMIZATION_OBSERVER_PREFIX))
        payload["launched"] = 1
        altered = dispatch.OPTIMIZATION_OBSERVER_PREFIX + json.dumps(
            payload, separators=(",", ":"), sort_keys=True
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "launch or exit"):
            dispatch.parse_executed_gate_observer_line(altered)

        no_lossless = finding_guard.StagedGatePlan(
            "exact", (dispatch.GateId.REPORT_READER,), ()
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "mandatory lossless"):
            dispatch.executed_gate_transcript(
                no_lossless, (SimpleNamespace(returncode=0),)
            )

    def test_observer_stdout_splitter_removes_only_one_exact_crlf_record(self) -> None:
        transcript = dispatch.ExecutedGateTranscript(
            (dispatch.GateId.LOSSLESS,),
            (dispatch._argv_sha256(dispatch.GATE_COMMANDS[dispatch.GateId.LOSSLESS]),),
            1,
            (0,),
        )
        line = dispatch._executed_gate_observer_line(transcript)
        ordinary = "plan-json\r\nordinary optimization-observer-v3 {}\r\n"
        normalized, observed = dispatch.split_executed_gate_observer_output(
            ordinary + line + "\r\n"
        )
        self.assertEqual(normalized, ordinary)
        self.assertEqual(observed, transcript)

        for malformed in (
            dispatch.OPTIMIZATION_OBSERVER_PREFIX + "{}",
            line.replace('"launched":1', '"launched":0'),
            line + "\n" + line,
            ordinary,
        ):
            with (
                self.subTest(malformed=malformed),
                self.assertRaisesRegex(dispatch.DispatchRefused, "observer"),
            ):
                dispatch.split_executed_gate_observer_output(malformed + "\n")

    def test_execute_observer_is_unavailable_for_plan_only_or_internal_modes(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            for argv in (
                ["dispatch", "--root", directory, "--observer-json"],
                [
                    "dispatch",
                    "--root",
                    directory,
                    "--execute",
                    "--observer-json",
                    "--internal-python-integration",
                ],
            ):
                stderr = io.StringIO()
                with (
                    self.subTest(argv=argv),
                    patch.object(sys, "argv", argv),
                    redirect_stderr(stderr),
                ):
                    self.assertEqual(dispatch.main(), 1)
                self.assertIn("requires ordinary --execute dispatch", stderr.getvalue())

    def test_execute_observer_is_emitted_after_the_dispatch_results(self) -> None:
        executable = finding_guard.StagedGatePlan(
            "exact", (dispatch.GateId.LOSSLESS,), ()
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stdout = io.StringIO()
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "dispatch",
                        "--root",
                        str(root),
                        "--execute",
                        "--observer-json",
                    ],
                ),
                patch.object(
                    dispatch, "derive_staged_gate_plan", return_value=executable
                ),
                patch.object(
                    dispatch,
                    "dispatch_plan",
                    return_value=(SimpleNamespace(returncode=0),),
                ) as run,
                redirect_stdout(stdout),
            ):
                self.assertEqual(dispatch.main(), 0)
            run.assert_called_once_with(root.resolve(), executable)
        normalized_output, transcript = dispatch.split_executed_gate_observer_output(
            stdout.getvalue()
        )
        plan_output = normalized_output.splitlines()[0]
        self.assertEqual(json.loads(plan_output)["disposition"], "exact")
        self.assertEqual(transcript.gate_ids, (dispatch.GateId.LOSSLESS,))
        self.assertEqual(transcript.launched, 1)


@test_level(E2E_LEVEL)
class CompactGreenGateOutputTests(unittest.TestCase):
    GATES = (dispatch.GateId.LOSSLESS, dispatch.GateId.REPORT_READER)

    def invoke(
        self,
        root: Path,
        specs: tuple[tuple[bytes, bytes, int], ...],
        *,
        then_commit: bool = False,
        timeout_at: int | None = None,
    ) -> tuple[int, bytes, bytes]:
        commands = {}
        for index, (stdout, stderr, status) in enumerate(specs):
            script = root / f"gate-{index}.py"
            script.write_text(
                "import sys\n"
                f"sys.stdout.buffer.write({stdout!r})\n"
                f"sys.stderr.buffer.write({stderr!r})\n"
                f"sys.exit({status})\n",
                encoding="utf-8",
            )
            commands[self.GATES[index]] = dispatch.GateCommand(
                (sys.executable, str(script)), "target", str(root)
            )
        plan = finding_guard.StagedGatePlan("exact", self.GATES[: len(specs)], ())
        argv = ["dispatch", "--root", str(root), "--execute"]
        if then_commit:
            argv.extend(
                (
                    "--then-commit",
                    "--path",
                    "docs/audits/report.md",
                    "--message-file",
                    str(root / "message.txt"),
                    "--capture-base",
                    "a" * 40,
                    "--capture-output",
                    str(root / "capture.json"),
                )
            )
        stdout_bytes, stderr_bytes = io.BytesIO(), io.BytesIO()
        stdout = io.TextIOWrapper(stdout_bytes, encoding="utf-8", write_through=True)
        stderr = io.TextIOWrapper(stderr_bytes, encoding="utf-8", write_through=True)

        def spawn(command, **options):
            options.pop("grace", None)
            if (
                timeout_at is not None
                and Path(command[1]).name == f"gate-{timeout_at}.py"
            ):
                options["stdout"].write(b"timeout stdout\n")
                options["stderr"].write(b"timeout stderr\n")
                raise subprocess.TimeoutExpired(command, 5)
            return subprocess.run(command, check=False, **options).returncode

        def commit(*_args, **_kwargs):
            print("commit summary")
            print('{"capture":"ok"}')
            print("a" * 40)
            return 0

        with (
            patch.object(sys, "argv", argv),
            patch.object(dispatch, "derive_staged_gate_plan", return_value=plan),
            patch.object(dispatch, "GATE_COMMANDS", commands),
            patch.object(dispatch.host_gate_lock, "spawn", side_effect=spawn),
            patch.object(dispatch, "_commit_gated_plan", side_effect=commit),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            status = dispatch.main()
        stdout.flush()
        stderr.flush()
        return status, stdout_bytes.getvalue(), stderr_bytes.getvalue()

    def test_green_gates_are_compact_and_the_committed_head_stays_last(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            status, stdout, stderr = self.invoke(
                root,
                (
                    (b"o" * 20000 + b"\nRan 3 tests in 0.1s\n", b"e" * 20000, 0),
                    (b"o" * 20000, b"e" * 20000 + b"\nRan 4 tests in 0.2s\n", 0),
                ),
                then_commit=True,
            )

        lines = stdout.decode("utf-8").splitlines()
        self.assertEqual(0, status)
        self.assertEqual(b"", stderr)
        self.assertLessEqual(len(stdout) + len(stderr), 4096)
        self.assertEqual("exact", json.loads(lines[0])["disposition"])
        self.assertEqual(
            [
                f"{self.GATES[0].value}: Ran 3 tests in 0.1s",
                f"{self.GATES[1].value}: Ran 4 tests in 0.2s",
            ],
            lines[1:3],
        )
        self.assertEqual(["commit summary", '{"capture":"ok"}'], lines[3:5])
        self.assertEqual("a" * 40, lines[-1])

    def test_a_red_gate_replays_its_full_output_before_the_commit_refusal(self) -> None:
        failure_stdout = (
            b"o" * 20000
            + b"\nFAIL: test_broken (tests.test_x.ProbeTests.test_broken)\n"
        )
        failure_stderr = b"e" * 20000 + b"\n"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            status, stdout, stderr = self.invoke(
                root,
                (
                    (b"\nRan 3 tests in 0.1s\n", b"", 0),
                    (failure_stdout, failure_stderr, 1),
                ),
                then_commit=True,
            )

        plan, rest = stdout.split(b"\n", 1)
        self.assertEqual(1, status)
        self.assertEqual("exact", json.loads(plan)["disposition"])
        self.assertEqual(
            f"{self.GATES[0].value}: Ran 3 tests in 0.1s\n".encode() + failure_stdout,
            rest,
        )
        self.assertEqual(
            failure_stderr
            + b"dispatcher refused: commit requires a complete successful gate plan\n",
            stderr,
        )

        from tools import report_preflight

        failures = report_preflight._staged_gate_refusals(
            1, (stdout + stderr).decode("utf-8")
        )
        self.assertTrue(any("test_broken" in failure for failure in failures))

    def test_a_timed_out_gate_replays_its_captured_output_before_its_refusal(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            status, stdout, stderr = self.invoke(
                root,
                (
                    (b"\nRan 3 tests in 0.1s\n", b"", 0),
                    (b"", b"", 0),
                ),
                timeout_at=1,
            )

        plan, rest = stdout.split(b"\n", 1)
        self.assertEqual(1, status)
        self.assertEqual("exact", json.loads(plan)["disposition"])
        self.assertEqual(b"timeout stdout\n", rest)
        self.assertTrue(stderr.startswith(b"timeout stderr\n"))
        self.assertIn(b"dispatcher refused: a planned gate did not finish", stderr)

    def test_an_injected_runner_keeps_its_original_call_shape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            command = dispatch.GateCommand(("gate",), "target")
            calls = []

            def runner(argv, **options):
                calls.append((argv, options))
                return SimpleNamespace(returncode=0)

            result = dispatch._run_fixed((command,), root, runner, capture_output=True)

        self.assertEqual((0,), tuple(item.returncode for item in result))
        self.assertEqual(
            [
                (
                    ("gate",),
                    {"cwd": root.resolve(), "shell": False, "check": False},
                )
            ],
            calls,
        )

    def test_a_batched_reader_child_uses_its_status_file_and_is_captured_once(
        self,
    ) -> None:
        commands = tuple(
            dispatch.GateCommand(
                (sys.executable, "-m", "unittest", f"tests.test_reader_{index}"),
                "toolkit",
                env=(
                    (
                        dispatch.GATE_SCOPE_ENVIRONMENT,
                        dispatch.STAGED_ARTIFACT_SCOPE,
                    ),
                ),
            )
            for index in range(2)
        )
        plan = finding_guard.StagedGatePlan("exact", self.GATES, ())
        self.assertEqual(
            dispatch._reader_batch_key(commands[0]),
            dispatch._reader_batch_key(commands[1]),
        )
        self.assertIsNotNone(dispatch._reader_batch_key(commands[0]))
        stdout = b"Ran 3 tests in 0.1s\nRan 4 tests in 0.2s\n"
        stderr = b"reader detail\n"

        def spawn(argv, **options):
            status_file = Path(argv[argv.index("--internal-reader-batch") + 1])
            status_file.write_text("[0, 1]", encoding="utf-8")
            options["stdout"].write(stdout)
            options["stderr"].write(stderr)
            return 1

        with (
            patch.object(
                dispatch,
                "GATE_COMMANDS",
                dict(zip(self.GATES, commands, strict=True)),
            ),
            patch.object(dispatch.host_gate_lock, "spawn", side_effect=spawn) as run,
        ):
            results = dispatch.dispatch_plan(ROOT, plan, capture_output=True)

        self.assertEqual([0, 1], [result.returncode for result in results])
        self.assertEqual(stdout.splitlines()[0], results[0].stdout)
        self.assertEqual(stdout, results[1].stdout)
        self.assertEqual(stderr, results[1].stderr)
        run.assert_called_once()


@test_level(E2E_LEVEL)
class GateCommitTests(unittest.TestCase):
    git = LifecycleGateDispatchTests.git

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "repo"
        self.root.mkdir()
        self.git(self.root, "init", "-q")
        self.git(self.root, "config", "user.email", "test@example.invalid")
        self.git(self.root, "config", "user.name", "Test")
        self.git(self.root, "commit", "--allow-empty", "-qm", "base")
        self.base = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        self.path = "docs/audits/review.md"
        artifact = self.root / self.path
        artifact.parent.mkdir(parents=True)
        artifact.write_text(SOURCE_WITH_MARKER)
        self.git(self.root, "add", "--", self.path)
        self.message = Path(directory.name) / "message.md"
        self.message.write_text(
            "fix: gated artifact\n\nLiteral $(touch MARKER) and `text`.\n"
        )
        self.capture_output = Path(directory.name) / "capture.json"

    def invoke(self, *flags: str, gate=None) -> tuple[int, str, str]:
        def success(root, plan):
            return tuple(SimpleNamespace(returncode=0) for _ in plan.gates)

        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", ["dispatch", "--root", str(self.root), *flags]),
            patch.object(dispatch, "dispatch_plan", side_effect=gate or success),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            status = dispatch.main()
        return status, stdout.getvalue(), stderr.getvalue()

    def commit_flags(self) -> tuple[str, ...]:
        return (
            "--path",
            self.path,
            "--execute",
            "--then-commit",
            "--message-file",
            str(self.message),
            "--capture-base",
            self.base,
            "--capture-output",
            str(self.capture_output),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_successful_dispatch_commits_exactly_its_artifact_and_prints_sha(
        self,
    ) -> None:
        before_commands = dict(dispatch.GATE_COMMANDS)
        hardened = dispatch._GUARD_MODULE._git
        resolver = dispatch.round_evidence.resolve_produced_commit
        with (
            patch.object(dispatch._GUARD_MODULE, "_git", wraps=hardened) as calls,
            patch.object(
                dispatch.round_evidence,
                "resolve_produced_commit",
                wraps=resolver,
            ) as resolve,
        ):
            status, output, error = self.invoke(*self.commit_flags(), "--observer-json")
        self.assertEqual(status, 0, error)
        head = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        self.assertNotEqual(head, self.base)
        self.assertEqual(output.splitlines()[-1], head)
        self.assertEqual(
            self.git(
                self.root, "diff-tree", "--no-commit-id", "--name-only", "-r", head
            ).stdout.splitlines(),
            [self.path],
        )
        payload = json.loads(output.splitlines()[0])
        blob = self.git(self.root, "rev-parse", f"{head}:{self.path}").stdout.strip()
        self.assertEqual(payload["paths"][0]["blob"], blob)
        capture = json.loads(self.capture_output.read_text())
        self.assertEqual(capture["observed_head"], head)
        self.assertEqual(capture["expected_base"], self.base)
        self.assertEqual(
            capture["owner"],
            f"orchestrator:integration-{capture['observed_head'][:12]}",
        )
        self.assertEqual(
            capture["produced_entries"],
            {self.path: f"100644 blob {blob}"},
        )
        self.assertEqual(resolve.call_count, 1)
        self.assertEqual(resolve.call_args.args[0], self.root.resolve())
        self.assertEqual(resolve.call_args.args[2], head)
        plan_records = [
            json.loads(line) for line in output.splitlines() if line.startswith("{")
        ]
        self.assertEqual(
            plan_records[-1]["capture_path"], str(self.capture_output.resolve())
        )
        self.assertEqual(plan_records[-1]["resolved_commit"], head)
        # The message file, then the one receipt trailer the commit appends.
        self.assertEqual(
            self.git(self.root, "log", "-1", "--format=%B")
            .stdout.rpartition("\n\nGate-Receipt: ")[0]
            .strip(),
            self.message.read_text().strip(),
        )
        self.assertFalse((self.root / "MARKER").exists())
        commit_calls = [
            call.args for call in calls.call_args_list if call.args[1] == "commit"
        ]
        self.assertEqual(
            [call[:5] for call in commit_calls],
            [
                (
                    self.root.resolve(),
                    "commit",
                    "-F",
                    str(self.message.resolve()),
                    "--trailer",
                )
            ],
        )
        self.assertTrue(commit_calls[0][5].startswith("Gate-Receipt: {"))
        _, transcript = dispatch.split_executed_gate_observer_output(output)
        self.assertEqual(
            transcript.gate_ids,
            tuple(dispatch.GateId(value) for value in payload["gates"]),
        )
        self.assertEqual(transcript.launched, len(payload["gates"]))
        self.assertEqual(dict(dispatch.GATE_COMMANDS), before_commands)
        self.assertNotIn("--then-commit", str(transcript))
        self.assertTrue(
            all(
                "--then-commit" not in command.argv and "commit" not in command.argv
                for command in dispatch.GATE_COMMANDS.values()
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_then_commit_carries_a_staged_gate_receipt_and_commit_index_does_not(
        self,
    ) -> None:
        def receipt_of(commit: str) -> str:
            return self.git(
                self.root,
                "show",
                "-s",
                "--format=%(trailers:key=Gate-Receipt,valueonly)",
                commit,
            ).stdout.strip()

        # A receipt vouches only for the readers the gate ran: the fixture's gate owner
        # commits, before the run, that `source` documents are unread by its whole-tree gate.
        declaration = dispatch.round_evidence.FULL_GATE_BOUNDARY
        (self.root / declaration).parent.mkdir()
        (self.root / declaration).write_text(
            json.dumps(
                {
                    "schema": "plumbrule-full-gate-boundary-v2",
                    "receipt_roles": ["source"],
                    "reason": "the fixture gate reads no lifecycle document",
                }
            )
        )
        self.git(self.root, "add", "--", declaration)
        self.git(self.root, "commit", "-qm", "declare", "--", declaration)
        self.base = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        status, output, error = self.invoke(*self.commit_flags())
        self.assertEqual(status, 0, error)
        gated = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        blob = self.git(self.root, "rev-parse", f"{gated}:{self.path}").stdout.strip()
        receipt = json.loads(receipt_of(gated))
        self.assertEqual(
            receipt,
            {
                "schema": "staged-gate-receipt-v1",
                "gates": json.loads(output.splitlines()[0])["gates"],
                "roles": {self.path: "source"},
                "digest": dispatch.round_evidence.staged_gate_receipt_digest(
                    receipt["gates"], [(self.path, "A", blob, "source")]
                ),
            },
        )
        # The writer and the reader agree: this commit alone keeps the run reusable.
        reuse = dispatch.round_evidence.full_gate_reuse(self.root, self.base)
        self.assertEqual(
            (
                reuse["reusable"],
                reuse["changed_receipted"],
                reuse["changed_gate_inputs"],
            ),
            (True, [self.path], []),
        )

        other = "docs/audits/other.md"
        (self.root / other).write_text(SOURCE_WITH_MARKER)
        self.git(self.root, "add", "--", other)
        unchecked = dispatch.admitted_commit(
            self.root, self.message, declared_paths=[other]
        )
        self.assertEqual("", receipt_of(unchecked))
        reuse = dispatch.round_evidence.full_gate_reuse(self.root, self.base)
        self.assertEqual(
            (
                reuse["reusable"],
                reuse["changed_receipted"],
                reuse["changed_gate_inputs"],
            ),
            (False, [self.path], [other]),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_rename_requested_subject_reaches_git_commit(self) -> None:
        old_path = self.path
        new_path = "docs/renamed-review.txt"
        self.git(self.root, "commit", "-qm", "seed artifact")
        self.base = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        self.git(self.root, "mv", "--", old_path, new_path)
        flags = (
            "--path",
            new_path,
            "--execute",
            "--then-commit",
            "--message-file",
            str(self.message),
            "--capture-base",
            self.base,
            "--capture-output",
            str(self.capture_output),
        )

        status, output, error = self.invoke(*flags)

        self.assertEqual(status, 0, error)
        head = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        self.assertEqual(output.splitlines()[-1], head)
        change = (
            self.git(
                self.root,
                "diff-tree",
                "--no-commit-id",
                "--name-status",
                "-M",
                "-r",
                head,
            )
            .stdout.strip()
            .split("\t")
        )
        self.assertTrue(change[0].startswith("R"), change)
        self.assertEqual(change[1:], [old_path, new_path])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_commit_path_consults_staged_subject_guard_before_commit(self) -> None:
        with patch.object(
            dispatch,
            "staged_paths_match_dispatch",
            side_effect=dispatch.DispatchRefused("synthetic surplus path"),
        ) as guard:
            status, _, error = self.invoke(*self.commit_flags())
        self.assertEqual(status, 1)
        self.assertIn("synthetic surplus path", error)
        guard.assert_called_once_with(self.root.resolve(), (self.path,))
        self.assertEqual(
            self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_capture_owner_flag_reaches_the_committed_capture(self) -> None:
        """`OP-02`: the owner `round_close.py report` forwards must actually land.

        Round 16 shipped the forwarding half alone, so the flag was never
        registered here and every report capture was still taken under the wave's
        own integration owner — the collision `F-72` names.
        """
        status, _, error = self.invoke(
            *self.commit_flags(), "--capture-owner", "orchestrator:report"
        )
        self.assertEqual(status, 0, error)
        head = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        capture = json.loads(self.capture_output.read_text())
        self.assertEqual(capture["owner"], "orchestrator:report")
        self.assertEqual(capture["observed_head"], head)
        self.assertEqual(capture["expected_base"], self.base)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_dispatch_without_the_flag_still_captures_the_integration_owner(
        self,
    ) -> None:
        """The default capture owner includes its committed integration head."""
        status, _, error = self.invoke(*self.commit_flags())
        self.assertEqual(status, 0, error)
        capture = json.loads(self.capture_output.read_text())
        self.assertEqual(
            capture["owner"],
            f"orchestrator:integration-{capture['observed_head'][:12]}",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_foreign_path_staged_after_the_gate_refuses_the_commit(self) -> None:
        def stage_foreign(root, plan):
            (root / "foreign.py").write_text("foreign")
            self.git(root, "add", "--", "foreign.py")
            return tuple(SimpleNamespace(returncode=0) for _ in plan.gates)

        status, _, error = self.invoke(*self.commit_flags(), gate=stage_foreign)
        self.assertEqual(status, 1)
        self.assertIn(
            "foreign staged work is outside the requested plan: foreign.py", error
        )
        self.assertEqual(
            self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_restaging_the_gated_path_with_different_bytes_refuses_on_blob(
        self,
    ) -> None:
        original = self.git(self.root, "rev-parse", f":{self.path}").stdout.strip()

        def restage(root, plan):
            (root / self.path).write_text(
                SOURCE_WITH_MARKER + "\nChanged after gate.\n"
            )
            self.git(root, "add", "--", self.path)
            return tuple(SimpleNamespace(returncode=0) for _ in plan.gates)

        status, _, error = self.invoke(*self.commit_flags(), gate=restage)
        self.assertEqual(status, 1)
        self.assertIn("path/blob", error)
        self.assertIn(self.path, error)
        self.assertIn(original, error)
        self.assertIn(
            self.git(self.root, "rev-parse", f":{self.path}").stdout.strip(), error
        )
        self.assertEqual(
            self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_then_commit_without_path_or_message_refuses_before_derivation(
        self,
    ) -> None:
        for flags in (
            (
                "--execute",
                "--then-commit",
                "--message-file",
                str(self.message),
                "--capture-base",
                self.base,
                "--capture-output",
                str(self.capture_output),
            ),
            (
                "--execute",
                "--then-commit",
                "--path",
                self.path,
                "--capture-base",
                self.base,
                "--capture-output",
                str(self.capture_output),
            ),
            (*self.commit_flags(), "--internal-python-integration"),
        ):
            with (
                self.subTest(flags=flags),
                patch.object(dispatch, "derive_staged_gate_plan") as derive,
            ):
                status, _, error = self.invoke(*flags)
                self.assertEqual(status, 1)
                self.assertIn("requires --path and --message-file", error)
                derive.assert_not_called()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_then_commit_help_names_exactly_the_flags_its_refusal_requires(
        self,
    ) -> None:
        # 2026-11-27: `--help` named none of the four, so a command built from it
        # (`--path P --execute --then-commit --message-file M`) was refused.
        flags = self.commit_flags()
        refused = set()
        for flag in ("--path", "--message-file", "--capture-base", "--capture-output"):
            at = flags.index(flag)
            with patch.object(dispatch, "derive_staged_gate_plan") as derive:
                status, _, _ = self.invoke(*flags[:at], *flags[at + 2 :])
            if status == 1 and not derive.called:
                refused.add(flag)
        shown = io.StringIO()
        with (
            patch.object(sys, "argv", ["dispatch", "--help"]),
            patch.dict(os.environ, {"NO_COLOR": "1", "COLUMNS": "200"}),
            redirect_stdout(shown),
            self.assertRaises(SystemExit),
        ):
            dispatch.main()
        options = shown.getvalue().partition("\noptions:\n")[2]
        entry = next(
            item
            for item in re.split(r"\n(?=  -)", options)
            if item.startswith("  --then-commit ")
        )
        named = set(re.findall(r"--[a-z-]+", entry)) - {"--then-commit", "--execute"}
        self.assertEqual(
            (refused, named),
            ({"--path", "--message-file", "--capture-base", "--capture-output"},) * 2,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_then_commit_without_capture_flags_refuses_before_derivation(
        self,
    ) -> None:
        common = (
            "--path",
            self.path,
            "--execute",
            "--then-commit",
            "--message-file",
            str(self.message),
        )
        for flags in (
            (*common, "--capture-output", str(self.capture_output)),
            (*common, "--capture-base", self.base),
        ):
            with (
                self.subTest(flags=flags),
                patch.object(dispatch, "derive_staged_gate_plan") as derive,
            ):
                status, _, error = self.invoke(*flags)
                self.assertEqual(status, 1)
                self.assertIn(
                    "--then-commit requires --path and --message-file in ordinary dispatch",
                    error,
                )
                self.assertIn("--capture-base", error)
                self.assertIn("--capture-output", error)
                derive.assert_not_called()
                self.assertEqual(
                    self.git(self.root, "rev-parse", "HEAD").stdout.strip(),
                    self.base,
                )
                self.assertFalse(self.capture_output.exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_invalid_capture_base_refuses_before_any_gate(self) -> None:
        example = "0123456789abcdef0123456789abcdef01234567"
        calls = []

        def count_gate_calls(root, plan):
            calls.append(plan)
            return tuple(SimpleNamespace(returncode=0) for _ in plan.gates)

        for capture_base in ("HEAD", "abc123", "A" * 40):
            with self.subTest(capture_base=capture_base):
                flags = list(self.commit_flags())
                flags[flags.index("--capture-base") + 1] = capture_base
                calls.clear()

                status, _, error = self.invoke(*flags, gate=count_gate_calls)

                self.assertEqual(status, 1)
                self.assertIn("--capture-base", error)
                self.assertEqual(calls, [])
                self.assertIn(example, error)
                self.assertEqual(
                    self.git(self.root, "rev-parse", "HEAD").stdout.strip(),
                    self.base,
                )
                self.assertFalse(self.capture_output.exists())

    def test_capture_base_backstop_still_refuses_non_sha(self) -> None:
        plan = finding_guard.StagedGatePlan("exact", (), ())
        with self.assertRaisesRegex(
            dispatch.DispatchRefused, "--capture-base must be a full lowercase SHA"
        ):
            dispatch._commit_gated_plan(
                self.root,
                plan,
                [self.path],
                self.message,
                "abc123",
                self.capture_output,
            )

    def test_capture_base_head_refuses_in_subprocess_before_commit(self) -> None:
        completed = subprocess.run(
            [
                sys.executable,
                str(Path(dispatch.__file__).resolve()),
                "--root",
                str(self.root),
                "--path",
                self.path,
                "--execute",
                "--then-commit",
                "--message-file",
                str(self.message),
                "--capture-base",
                "HEAD",
                "--capture-output",
                str(self.capture_output),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 1, completed.stderr)
        self.assertIn("--capture-base", completed.stderr)
        self.assertIn("0123456789abcdef0123456789abcdef01234567", completed.stderr)
        self.assertEqual(
            self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
        )
        self.assertEqual(
            self.git(self.root, "diff", "--cached", "--name-only").stdout.splitlines(),
            [self.path],
        )
        self.assertFalse(self.capture_output.exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_existing_capture_output_refuses_before_the_commit(self) -> None:
        self.capture_output.write_text('{"stale": true}')
        status, _, error = self.invoke(*self.commit_flags())
        self.assertEqual(status, 1)
        self.assertIn(f"CAPTURE_OUTPUT_EXISTS: {self.capture_output}", error)
        self.assertNotIn("capture failed after commit", error)
        self.assertEqual(
            self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
        )
        self.assertEqual(self.capture_output.read_text(), '{"stale": true}')

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_missing_capture_output_parent_refuses_before_the_commit(self) -> None:
        self.capture_output = (
            self.capture_output.parent / "missing-dir" / "capture.json"
        )
        status, _, error = self.invoke(*self.commit_flags())
        self.assertEqual(status, 1)
        self.assertIn(f"CAPTURE_OUTPUT_PARENT_MISSING: {self.capture_output}", error)
        self.assertNotIn("capture failed after commit", error)
        self.assertEqual(
            self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
        )
        self.assertFalse(self.capture_output.exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_without_execute_the_commit_flags_never_commit(self) -> None:
        status, _, error = self.invoke(
            "--path",
            self.path,
            "--then-commit",
            "--message-file",
            str(self.message),
            "--capture-base",
            self.base,
            "--capture-output",
            str(self.capture_output),
        )
        self.assertEqual(status, 0, error)
        self.assertEqual(
            self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_red_empty_and_incomplete_gate_results_never_commit(self) -> None:
        for results, expected in (
            ((), 1),
            ((SimpleNamespace(returncode=0),), 1),
            ((SimpleNamespace(returncode=7),), 7),
            # A cancelled gate: SIGTERM surfaces as a negative return code.
            ((SimpleNamespace(returncode=-15),), -15),
        ):
            with (
                self.subTest(expected=expected),
                patch.object(dispatch, "_commit_gated_plan") as commit,
            ):
                status, _, error = self.invoke(
                    *self.commit_flags(),
                    gate=lambda root, plan, returned=results: returned,
                )
                self.assertEqual(status, expected)
                self.assertIn("complete successful gate plan", error)
                commit.assert_not_called()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_cancelled_timed_out_or_failed_gate_never_commits(self) -> None:
        """`--then-commit` after a gate that did not pass leaves HEAD and index alone."""

        def signalled(root, plan):
            # Every planned gate ran, and the last one was killed by SIGTERM.
            return tuple(
                SimpleNamespace(returncode=-15 if index == len(plan.gates) - 1 else 0)
                for index in range(len(plan.gates))
            )

        def timed_out(root, plan):
            raise subprocess.TimeoutExpired(("gate",), 5)

        def unlaunchable(root, plan):
            raise FileNotFoundError(2, "No such file or directory", "gate")

        for gate, expected, line in (
            (
                signalled,
                -15,
                "dispatcher refused: commit requires a complete successful gate plan",
            ),
            (
                timed_out,
                1,
                "dispatcher refused: a planned gate did not finish: "
                "Command '('gate',)' timed out after 5 seconds",
            ),
            (
                unlaunchable,
                1,
                "dispatcher refused: a planned gate could not run: "
                "[Errno 2] No such file or directory: 'gate'",
            ),
        ):
            with (
                self.subTest(gate=gate.__name__),
                patch.object(dispatch, "_commit_gated_plan") as commit,
            ):
                status, _, error = self.invoke(*self.commit_flags(), gate=gate)
                self.assertEqual(status, expected)
                self.assertEqual(error, line + "\n")
                commit.assert_not_called()
                self.assertEqual(
                    self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
                )
                self.assertEqual(
                    self.git(
                        self.root, "diff", "--cached", "--name-only"
                    ).stdout.splitlines(),
                    [self.path],
                )
                self.assertFalse(self.capture_output.exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_commit_failure_and_hardened_runner_refusal_are_returned(self) -> None:
        hardened = dispatch._GUARD_MODULE._git
        for refusal, expected, message in (
            (
                subprocess.CompletedProcess([], 9, "", "commit lock refusal"),
                9,
                "commit lock refusal",
            ),
            ("git commit timed out (60s)", 1, "git commit timed out"),
        ):

            def fail_commit(root, *args, refusal=refusal, **kwargs):
                return (
                    refusal if args[0] == "commit" else hardened(root, *args, **kwargs)
                )

            with (
                self.subTest(expected=expected),
                patch.object(dispatch._GUARD_MODULE, "_git", side_effect=fail_commit),
            ):
                status, _, error = self.invoke(*self.commit_flags())
                self.assertEqual(status, expected)
                self.assertIn(message, error)
            self.assertEqual(
                self.git(self.root, "rev-parse", "HEAD").stdout.strip(), self.base
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_capture_head_mismatch_keeps_the_commit_and_names_both_facts(
        self,
    ) -> None:
        with patch.object(
            dispatch.round_evidence,
            "capture",
            return_value={"observed_head": self.base, "produced_entries": {}},
        ):
            status, _, error = self.invoke(*self.commit_flags())
        head = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        self.assertEqual(status, 1)
        self.assertNotEqual(head, self.base)
        self.assertIn(f"commit succeeded: {head}", error)
        self.assertIn("observed_head mismatch", error)
        self.assertFalse(self.capture_output.exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_capture_refusal_keeps_the_commit_and_names_both_facts(self) -> None:
        with patch.object(
            dispatch.round_evidence,
            "capture",
            side_effect=dispatch.round_evidence.RoundEvidenceError(
                "fixture capture refusal"
            ),
        ):
            status, _, error = self.invoke(*self.commit_flags())
        head = self.git(self.root, "rev-parse", "HEAD").stdout.strip()
        self.assertEqual(status, 1)
        self.assertNotEqual(head, self.base)
        self.assertIn(f"commit succeeded: {head}", error)
        self.assertIn("capture failed after commit", error)
        self.assertIn("fixture capture refusal", error)
        self.assertFalse(self.capture_output.exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_deleted_artifact_has_empty_blob_before_and_after_commit(self) -> None:
        self.git(self.root, "commit", "-qm", "artifact")
        (self.root / self.path).unlink()
        self.git(self.root, "add", "--", self.path)
        status, output, error = self.invoke(*self.commit_flags())
        self.assertEqual(status, 0, error)
        self.assertEqual(json.loads(output.splitlines()[0])["paths"][0]["blob"], "")
        self.assertEqual(
            self.git(
                self.root, "diff-tree", "--no-commit-id", "--name-status", "-r", "HEAD"
            ).stdout.strip(),
            f"D\t{self.path}",
        )


@test_level(E2E_LEVEL)
class StagedPathsMatchDispatchTests(unittest.TestCase):
    """OP-02 (`F-94`): the index must not carry more than the dispatcher admitted."""

    git = LifecycleGateDispatchTests.git

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "repo"
        self.root.mkdir()
        self.git(self.root, "init", "-q")
        self.git(self.root, "config", "user.email", "test@example.invalid")
        self.git(self.root, "config", "user.name", "Test")
        self.git(self.root, "commit", "--allow-empty", "-qm", "base")

    def stage(self, path: str, text: str = "content") -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        self.git(self.root, "add", "--", path)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_set_equal_to_the_admitted_subject_passes(self) -> None:
        self.stage("docs/audits/review.md")
        matched = dispatch.staged_paths_match_dispatch(
            self.root, ("docs/audits/review.md",)
        )
        self.assertEqual(matched, frozenset({"docs/audits/review.md"}))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_staged_path_admitted_in_the_same_invocation_is_not_surplus(
        self,
    ) -> None:
        self.stage("docs/audits/review.md")
        self.stage("docs/impl-guides/guide.md")
        matched = dispatch.staged_paths_match_dispatch(
            self.root, ("docs/audits/review.md", "docs/impl-guides/guide.md")
        )
        self.assertEqual(
            matched,
            frozenset({"docs/audits/review.md", "docs/impl-guides/guide.md"}),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_surplus_staged_path_is_refused_by_name_not_by_count(self) -> None:
        self.stage("docs/audits/review.md")
        self.stage("docs/impl-guides/stale-guide.md")
        with self.assertRaises(dispatch.DispatchRefused) as caught:
            dispatch.staged_paths_match_dispatch(self.root, ("docs/audits/review.md",))
        message = str(caught.exception)
        self.assertIn("docs/impl-guides/stale-guide.md", message)
        self.assertNotIn("docs/audits/review.md", message)
        self.assertNotIn("1 path", message)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_empty_index_is_not_a_surplus(self) -> None:
        matched = dispatch.staged_paths_match_dispatch(
            self.root, ("docs/audits/review.md",)
        )
        self.assertEqual(matched, frozenset())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rounds_own_artifacts_staged_by_exact_path_pass_unchanged(
        self,
    ) -> None:
        # Integration: a realistic multi-artifact round — a source report beside
        # its implementation guide, the shape a round actually stages together —
        # passes exactly as staged, with nothing narrowed or widened.
        self.stage("docs/audits/review.md", SOURCE_WITH_MARKER)
        self.stage(
            "docs/impl-guides/review-impl-guide.md",
            "# Implementation guide\n\nCites `docs/audits/review.md#OP-01`.\n",
        )
        admitted = (
            "docs/audits/review.md",
            "docs/impl-guides/review-impl-guide.md",
        )
        matched = dispatch.staged_paths_match_dispatch(self.root, admitted)
        self.assertEqual(matched, frozenset(admitted))


@test_level(E2E_LEVEL)
class RetiredRouteFlagTests(unittest.TestCase):
    """OP-02: the arm selector is gone, and asking for one is not aliased to it."""

    def test_the_retired_route_flag_is_rejected_by_name_not_aliased(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(
                        Path(__file__).resolve().parents[1]
                        / "tools/lifecycle_gate_dispatch.py"
                    ),
                    "--root",
                    directory,
                    "--route",
                    "candidate-role-aware-v3",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 2)
        # The rejection names the flag *and* the value the caller asked for, so
        # a caller written against the two-arm world reads why it stopped rather
        # than silently receiving the surviving behaviour under the old name.
        self.assertIn("unrecognized arguments", result.stderr)
        self.assertIn("--route", result.stderr)
        self.assertIn("candidate-role-aware-v3", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_no_staged_gate_route_selector_survives_in_the_dispatcher(self) -> None:
        self.assertFalse(hasattr(dispatch, "StagedGateRoute"))
        self.assertFalse(hasattr(finding_guard, "StagedGateRoute"))
        source = (
            Path(__file__).resolve().parents[1] / "tools/lifecycle_gate_dispatch.py"
        ).read_text(encoding="utf-8")
        for retired in ("full-staged-v2", "candidate-role-aware-v3"):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, source)


# Tracked skills and references that still reach a toolkit executable through the
# target checkout. Entries are exact `(path, module)` pairs, so a *new*
# target-relative recipe in the same file still reddens: this pins the residue of
# OP-13 rather than exempting a file.
#
# IV-37 (`…-1818-…-2044.md`): the ten rows were frozen without being disclosed, so a
# reader could not tell which were deliberate and which were open work, nor when to
# look again. Each row now carries its own class and revisit condition, and
# `test_every_frozen_residue_row_is_named_and_still_live` re-reads every one of them
# against its carrier — so a row whose recipe is fixed, moved, or deleted fails by
# name instead of sitting here forever.
#
# IMPL-61 repair (`…-1818-…-2044.md` DoD 4): three of those rows were labelled as work
# awaiting a `<resolved-toolkit>/` prefix, and prefixing them would be *wrong* — two name
# this repository's own whole-tree command in a sentence that contrasts it with the
# target's, and one is an allowlist glob that must match the literal invocation. They are
# now a separate class whose claim is checked: `MUST_NOT_RESOLVE_EVIDENCE` cites the exact
# carrier bytes that make the recipe self-scoped, and the class fails by name if that text
# is edited away. `ILLUSTRATIVE_CELL` is gone: a `Read how` cell is re-run by a third party
# against a target, so an unresolved one teaches the very defect OP-13 is about.
#
# IMPL-26 (`…-1818-…-0527.md#IV-03`): the six rows this repair left as `OPEN_WORK` named no
# owner and no revisit condition a reader could act on beyond "some future card" — the
# residue table was the only thing keeping the gap visible, and `IV-03` named that
# unclosable. None of the six carriers is inside any card's declared file set this round
# either, and this card's own scope is this file alone, so the repair the finding's first
# option asks for (a card owning the carriers) cannot land here. This is the finding's
# second option instead: the decision that they stay unresolved is now recorded, not
# implied. `DEFERRED_BY_DECISION` replaces `OPEN_WORK` on all six rows — `OPEN_WORK` itself
# is kept defined (unused) because the guide's own reading imports it by name and a deleted
# name would fail that reading instead of measuring it.
OPEN_WORK = (
    "open work no card of `merged-review-v5-impl-guide-20260901-1818.md` claims; "
    "revisit when a card prefixes the recipe with `<resolved-toolkit>/` — the sweep "
    "no longer reports the row and it is deleted here"
)
MUST_NOT_RESOLVE = (
    "not a foreign-target recipe: the carrier scopes this command to this repository "
    "itself, so a `<resolved-toolkit>/` prefix would be wrong; revisit when the cited "
    "evidence below leaves the carrier, which makes the row open work"
)
DEFERRED_BY_DECISION = (
    "IMPL-26 decision, not open work: no card in any committed guide declares this "
    "carrier in its file set, and IMPL-26's own scope is `tests/test_lifecycle_gate_dispatch.py` "
    "alone, so this row stays a target-relative recipe on purpose; revisit when a future "
    "card's declared file set includes this carrier for any reason and prefixes the recipe "
    "as part of that card's own change"
)
# Round 29 (`docs/audits/operator-findings-20260910-0900-flow-enforcement.md`):
# `progress-status/SKILL.md` and `references/review-areas.md` entered a card's declared
# file set (IMPL-2 and IMPL-4), which is exactly `DEFERRED_BY_DECISION`'s revisit
# condition, so both recipes now carry the `<resolved-toolkit>/` prefix and their rows
# are deleted here: the sweep no longer reports them, and a row kept for a resolved
# recipe fails `test_every_frozen_residue_row_is_named_and_still_live` by name.
UNRESOLVED_TOOLKIT_RECIPE_RESIDUE: dict[tuple[str, str], str] = {
    ("ingest-learnings/SKILL.md", "references/finding_guard.py"): DEFERRED_BY_DECISION,
    (
        "ingest-learnings/SKILL.md",
        "references/learning_report_guard.py",
    ): DEFERRED_BY_DECISION,
    ("operator-brief/SKILL.md", "references/finding_guard.py"): DEFERRED_BY_DECISION,
    ("references/baseline-allowlist.md", "tools/probe_runner.py"): MUST_NOT_RESOLVE,
    (
        "references/review-lifecycle.md",
        "tools/skill_payload_budget.py",
    ): DEFERRED_BY_DECISION,
    (
        "references/worker-execution-protocol.md",
        "tools/concurrent_test_run.py",
    ): MUST_NOT_RESOLVE,
    ("start-impl/SKILL.md", "tools/concurrent_test_run.py"): MUST_NOT_RESOLVE,
}
# The exact carrier bytes that make each `MUST_NOT_RESOLVE` row self-scoped. Cited rather
# than asserted, so the class is falsifiable: edit the scoping text away and the row fails
# by name instead of sitting here as an unchecked label.
MUST_NOT_RESOLVE_EVIDENCE: dict[tuple[str, str], str] = {
    ("references/baseline-allowlist.md", "tools/probe_runner.py"): (
        "`python3 tools/probe_runner.py*` — mutates tracked files by design"
    ),
    ("references/worker-execution-protocol.md", "tools/concurrent_test_run.py"): (
        "the recall admission in `references/gate-depth.md` has been run\n"
        "against this toolkit"
    ),
    ("start-impl/SKILL.md", "tools/concurrent_test_run.py"): (
        "`python3 tools/concurrent_test_run.py --depth full`; in a target "
        "repository it is that"
    ),
}
UNRESOLVED_TOOLKIT_RECIPES: frozenset[tuple[str, str]] = frozenset(
    UNRESOLVED_TOOLKIT_RECIPE_RESIDUE
)

# A recipe is resolved when the executable is reached through a placeholder that
# stands for the installed toolkit rather than through the target checkout.
RESOLVED_PREFIXES = ("<resolved-toolkit>/", "<skill-dir>/", "<skills-root>/")

# `python3 .../<dir>/<module>.py` -- the shape that launches an interpreter --
# plus the bare backticked mention the three protected-actor recipes used instead
# of a full command line.
_RECIPE_RE = re.compile(
    r"(?:(?P<py>python3\s+)|`)(?P<prefix>[^\s`]*?)"
    r"(?P<module>(?:tools|references)/[a-z_]+\.py)"
)
# A bare backticked path is a recipe only when the sentence it sits in tells the
# reader to run it. Without this the sweep also reports the many descriptive
# mentions ("`finding_guard.py` derives its graph"), which name no target at all.
_EXECUTION_VERB_RE = re.compile(
    r"\b(run|runs|invoke|invokes|execute|executes|use|uses)\b", re.IGNORECASE
)
# IV-37 (`…-1818-…-2044.md`): the window was the preceding *line*, and a soft wrap
# is one line to CommonMark and two to a line-local reader. `outcome-review/SKILL.md`
# carries "invoke the preflight of\n`…/tools/protected_runtime_record.py`", so the
# whole recipe was invisible to the sweep and only the hand-written three-carrier
# literal caught its mutation — the literal list the derived sweep replaced. The
# window is now the preceding sentence, and it stops at the boundary rather than
# reading back into an unrelated one.
_SENTENCE_BOUNDARY_RE = re.compile(r"(?:[.!?](?=[\s)])|\n[ \t]*\n)")


def preceding_sentence(text: str, start: int) -> str:
    """`text` from the last sentence boundary before `start`, up to `start`."""

    window = text[:start]
    boundary = 0
    for match in _SENTENCE_BOUNDARY_RE.finditer(window):
        boundary = match.end()
    return window[boundary:]


def _git_paths(*patterns: str) -> tuple[str, ...]:
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--", *patterns],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split("\0")
    return tuple(path for path in listed if path)


def toolkit_executables() -> frozenset[str]:
    """Every tracked toolkit-internal Python entry point, derived from Git."""

    return frozenset(_git_paths("tools/*.py", "references/*.py"))


def tracked_recipe_carriers() -> tuple[str, ...]:
    """Tracked skills and references -- never README.md or AGENTS.md.

    Those two carry the toolkit's own self-targeted gate block, which runs
    against *this* repository and is correct exactly as written.
    """

    return _git_paths("*/SKILL.md", "references/*.md")


def unresolved_recipes(text: str, executables: frozenset[str]) -> tuple[str, ...]:
    """Toolkit executables this text reaches through the target checkout."""

    found: list[str] = []
    for match in _RECIPE_RE.finditer(text):
        module = match.group("module")
        if module not in executables:
            continue
        prefix = match.group("prefix")
        if prefix.startswith(RESOLVED_PREFIXES) or prefix.endswith("/"):
            continue
        if not match.group("py") and not _EXECUTION_VERB_RE.search(
            preceding_sentence(text, match.start())
        ):
            continue
        found.append(module)
    return tuple(dict.fromkeys(found))


@test_level(E2E_LEVEL)
class InstalledToolkitRecipeSweepTests(unittest.TestCase):
    """OP-13's recipe half, measured over the tracked corpus, not a literal list."""

    def setUp(self) -> None:
        self.executables = toolkit_executables()
        self.carriers = tracked_recipe_carriers()

    def test_the_sweep_is_not_vacuous(self) -> None:
        # A sweep that reads nothing passes for the wrong reason, and a relative
        # toolkit root would make every recipe look resolved. Both are asserted
        # before any verdict below is trusted.
        self.assertTrue(ROOT.is_absolute())
        self.assertGreater(len(self.carriers), 20)
        self.assertIn("impl-verify/SKILL.md", self.carriers)
        self.assertIn("tools/protected_runtime_record.py", self.executables)
        # The toolkit's own self-targeted gate block lives in these two and runs
        # against *this* repository; it is correct exactly as written.
        self.assertNotIn("README.md", self.carriers)
        self.assertNotIn("AGENTS.md", self.carriers)

    def test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit(
        self,
    ) -> None:
        residue: set[tuple[str, str]] = set()
        for carrier in self.carriers:
            text = (ROOT / carrier).read_text(encoding="utf-8")
            for module in unresolved_recipes(text, self.executables):
                residue.add((carrier, module))

        self.assertEqual(
            residue,
            set(UNRESOLVED_TOOLKIT_RECIPES),
            "a tracked skill or reference reaches a toolkit executable through "
            "the target checkout; prefix it with <resolved-toolkit>/",
        )

    def test_the_three_protected_actor_recipes_are_resolved(self) -> None:
        for carrier in (
            "impl-verify/SKILL.md",
            "outcome-review/SKILL.md",
            "redo-code-review/SKILL.md",
        ):
            with self.subTest(carrier=carrier):
                text = (ROOT / carrier).read_text(encoding="utf-8")
                self.assertIn(
                    "<resolved-toolkit>/tools/protected_runtime_record.py", text
                )
                self.assertNotIn(
                    "tools/protected_runtime_record.py",
                    unresolved_recipes(text, self.executables),
                )

    def test_the_sweep_reddens_on_an_inserted_target_relative_recipe(self) -> None:
        # Measured, not predicted: the same line is fed to the sweep twice and
        # only the unprefixed form is reported.
        planted = "Use `python3 tools/protected_runtime_record.py` before launch.\n"
        resolved = planted.replace("tools/", "<resolved-toolkit>/tools/")

        self.assertEqual(
            unresolved_recipes(planted, self.executables),
            ("tools/protected_runtime_record.py",),
        )
        self.assertEqual(unresolved_recipes(resolved, self.executables), ())

    def test_a_bare_backticked_run_instruction_reddens_too(self) -> None:
        # The form the three protected-actor recipes actually used: no `python3`
        # prefix, just a backticked path the sentence tells the reader to run.
        self.assertEqual(
            unresolved_recipes(
                "Use the code-owned `tools/protected_runtime_record.py` preflight",
                self.executables,
            ),
            ("tools/protected_runtime_record.py",),
        )

    def test_a_descriptive_mention_is_not_a_recipe(self) -> None:
        self.assertEqual(
            unresolved_recipes(
                "`references/finding_guard.py` derives the graph in memory.",
                self.executables,
            ),
            (),
        )

    def test_an_untracked_lookalike_module_is_not_swept(self) -> None:
        self.assertEqual(
            unresolved_recipes(
                "run python3 tools/not_a_tracked_module.py", self.executables
            ),
            (),
        )

    def test_a_soft_wrapped_recipe_is_found_and_carries_its_line(self) -> None:
        # IV-37's own carrier, mutated the way the card names it: strip the
        # placeholder from `outcome-review/SKILL.md`'s soft-wrapped preflight recipe
        # and the sweep must see it. Measured against the line-local reader this
        # replaces, the same text returned nothing at all.
        carrier = "outcome-review/SKILL.md"
        text = (ROOT / carrier).read_text(encoding="utf-8")
        resolved = "`<resolved-toolkit>/tools/protected_runtime_record.py` before"
        mutated = text.replace(resolved, "`tools/protected_runtime_record.py` before")
        self.assertNotEqual(mutated, text, "the mutation payload did not apply")

        self.assertIn(
            "tools/protected_runtime_record.py",
            unresolved_recipes(mutated, self.executables),
        )
        self.assertNotIn(
            "tools/protected_runtime_record.py",
            unresolved_recipes(text, self.executables),
        )
        index = mutated.index("`tools/protected_runtime_record.py`")
        self.assertEqual(mutated.count("\n", 0, index) + 1, 108)

    def test_a_verb_in_an_unrelated_preceding_sentence_is_not_read(self) -> None:
        # The widening's own false-positive edge: the window stops at the sentence
        # boundary, so a verb belonging to the sentence before does not manufacture a
        # recipe out of a descriptive mention.
        self.assertEqual(
            unresolved_recipes(
                "Run the published gate block first. The graph "
                "`references/finding_guard.py` derives is held in memory.",
                self.executables,
            ),
            (),
        )
        # A verb and its module on the same line are still found, so this is a
        # widening rather than a replacement.
        self.assertEqual(
            unresolved_recipes(
                "Run `references/finding_guard.py` first.", self.executables
            ),
            ("references/finding_guard.py",),
        )

    def test_every_frozen_residue_row_is_named_and_still_live(self) -> None:
        # Every row is disclosed with a class and a revisit condition, and each is
        # re-read against its own carrier — a row whose recipe is fixed, moved or
        # deleted fails here by name instead of sitting in the constant forever.
        for (carrier, module), revisit in sorted(
            UNRESOLVED_TOOLKIT_RECIPE_RESIDUE.items()
        ):
            with self.subTest(carrier=carrier, module=module):
                self.assertIn(carrier, self.carriers)
                self.assertIn(module, self.executables)
                self.assertIn(
                    revisit, (MUST_NOT_RESOLVE, OPEN_WORK, DEFERRED_BY_DECISION)
                )
                text = (ROOT / carrier).read_text(encoding="utf-8")
                self.assertIn(
                    module,
                    unresolved_recipes(text, self.executables),
                    f"{carrier} no longer reaches {module} target-relative — "
                    f"revisit condition met: {revisit}",
                )

    def test_every_must_not_resolve_row_cites_its_scoping_evidence(self) -> None:
        # `MUST_NOT_RESOLVE` claims the carrier scopes the command to this repository,
        # which is what makes a `<resolved-toolkit>/` prefix wrong rather than missing.
        # The claim is checked against the carrier's own bytes, so editing that scoping
        # text away fails here by name instead of leaving an unchecked label behind.
        claimed = {
            row
            for row, revisit in UNRESOLVED_TOOLKIT_RECIPE_RESIDUE.items()
            if revisit == MUST_NOT_RESOLVE
        }
        self.assertEqual(claimed, set(MUST_NOT_RESOLVE_EVIDENCE))
        for (carrier, module), evidence in sorted(MUST_NOT_RESOLVE_EVIDENCE.items()):
            with self.subTest(carrier=carrier, module=module):
                text = (ROOT / carrier).read_text(encoding="utf-8")
                self.assertIn(
                    evidence,
                    text,
                    f"{carrier} no longer scopes {module} to this repository — the "
                    f"row is open work, not a must-not-resolve exemption",
                )

    def test_impl_26_recorded_a_decision_instead_of_leaving_open_work(self) -> None:
        # IV-03 (`merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md`):
        # the six rows this named as still-unresolved and unowned carried `OPEN_WORK`,
        # which reads as an unclaimed backlog item rather than a decision anyone made.
        # IMPL-26 records the decision structurally: no residue row uses `OPEN_WORK` any
        # more, and exactly the six named carriers hold `DEFERRED_BY_DECISION` instead.
        # Round 29's IMPL-2 and IMPL-4 own two of those carriers and prefixed their
        # recipes, so four remain: the revisit condition was met, not waived.
        still_open_work = {
            row
            for row, revisit in UNRESOLVED_TOOLKIT_RECIPE_RESIDUE.items()
            if revisit == OPEN_WORK
        }
        self.assertEqual(still_open_work, set())

        deferred = {
            row
            for row, revisit in UNRESOLVED_TOOLKIT_RECIPE_RESIDUE.items()
            if revisit == DEFERRED_BY_DECISION
        }
        self.assertEqual(
            deferred,
            {
                ("ingest-learnings/SKILL.md", "references/finding_guard.py"),
                (
                    "ingest-learnings/SKILL.md",
                    "references/learning_report_guard.py",
                ),
                ("operator-brief/SKILL.md", "references/finding_guard.py"),
                (
                    "references/review-lifecycle.md",
                    "tools/skill_payload_budget.py",
                ),
            },
        )
        # `OPEN_WORK` stays defined and importable: the guide's own IV-03/IMPL-26 reading
        # imports it by name, and a deleted name would fail that reading instead of
        # measuring it (`from ... import ... OPEN_WORK`).
        self.assertIsInstance(OPEN_WORK, str)


# IMPL-8 (`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`):
# closing the class, not just the six measured readers. Six sibling cards each declared
# one previously-unscoped module by hand; nothing before this made an eighth reader added
# later, without the mechanism, visible on the very next run.
#
# `tests/test_gate_reader_scope_contract.py`'s `gate_reader_modules()` is the worked
# precedent this derivation copies — reading each `markdown-*` gate's module straight off
# `GATE_COMMANDS`, so an eighth entry changes the subject with no edit here. Round 14's
# `OP-03` put that module into `GATE_COMMANDS`, so this derivation now returns it and
# `_reader_scope_defects` imports it like any other reader; the note that once excluded
# it named an operator-reserved red module that no longer exists.
#
# The source `Read how`'s own reading is a proxy: it counts `def test_` lines in a module
# whose source lacks the substring `gate_scope`. A module could carry that substring in a
# comment and still run every test whole, or carry `load_tests` and still leave every test
# undeclared. `_reader_scope_defects` asserts the REAL property instead, by IMPORTING each
# derived module — the actual reader `tools/lifecycle_gate_dispatch.py` launches — and
# exercising its own `load_tests` under the staged-artifact selector, exactly as the
# dispatcher does. A parse can be wrong about what a module executes; running it cannot.
def _markdown_reader_modules(
    commands: Mapping[object, object] | None = None,
) -> dict[str, str]:
    """Map each `markdown-*` gate's reader module path(s) to that gate's ID value.

    Derived from the dispatcher's own `GATE_COMMANDS` — no module name is written down
    anywhere in this function, only the `markdown-` naming convention every reader gate
    already carries, and the `unittest` marker `argv` already carries to introduce its
    module-name arguments. `unittest` accepts more than one dotted module name in one
    invocation (IMPL-5, round-12 package: a reader split into sibling shards so no one
    module bounds the whole-tree wall clock), so every name after that marker is a
    reader path for this gate, not only the last one.
    """

    table = dispatch.GATE_COMMANDS if commands is None else commands
    modules: dict[str, str] = {}
    for gate, command in table.items():
        value = str(getattr(gate, "value", gate))
        if not value.startswith("markdown-"):
            continue
        argv = command.argv
        if "unittest" not in argv:
            continue
        for dotted in argv[argv.index("unittest") + 1 :]:
            modules[str(dotted).replace(".", "/") + ".py"] = value
    return modules


def _reader_scope_defects(dotted_module: str) -> list[str]:
    """The real per-module property: an honoured selector and a complete census.

    Reports every way `dotted_module` falls short, never just the first, so one
    offending module cannot hide a second: no `load_tests` at all; a census with an
    undeclared test (which runs in both gates, exactly as if nothing here existed);
    or a staged-artifact selection that does not match what the module's own tests
    declare, which is what an honoured-in-name-only selector looks like.
    """

    from tests import gate_scope as shared

    try:
        module = importlib.import_module(dotted_module)
    except ImportError as error:
        return [
            f"{dotted_module}: cannot import it to check the real property ({error})"
        ]

    load_tests = getattr(module, "load_tests", None)
    if load_tests is None:
        return [f"{dotted_module}: declares no load_tests; runs whole in both gates"]

    cases = shared.module_test_cases(dotted_module)
    if not cases:
        return [f"{dotted_module}: carries no test cases for the census to cover"]

    defects: list[str] = []
    undeclared = sorted(
        case.id() for case in cases if not shared.declared_gate_scopes(case)
    )
    if undeclared:
        defects.append(
            f"{dotted_module}: {len(undeclared)} undeclared test(s) run in both "
            f"gates, e.g. {undeclared[0]}"
        )

    expected = {
        case.id()
        for case in cases
        if shared.STAGED_ARTIFACT_SCOPE in shared.gate_scopes_running(case)
    }
    loader = unittest.TestLoader()
    standard = loader.loadTestsFromModule(module)
    with patch.dict(
        os.environ, {shared.GATE_SCOPE_ENVIRONMENT: shared.STAGED_ARTIFACT_SCOPE}
    ):
        selected = {
            case.id()
            for case in shared.flatten_suite(load_tests(loader, standard, None))
        }
    if selected != expected:
        defects.append(
            f"{dotted_module}: the staged-artifact selection does not match its own "
            "declared classes; load_tests is not honouring the selector"
        )
    return defects


def _unscoped_markdown_readers(
    commands: Mapping[object, object] | None = None,
) -> dict[str, list[str]]:
    """Every derived reader module that fails the real per-module property.

    `{}` is the closed class: no `markdown-*` gate in `commands` runs whole. A
    non-empty result names every offending module, never only the first one found.
    """

    offenders: dict[str, list[str]] = {}
    for path in _markdown_reader_modules(commands):
        dotted = path.removesuffix(".py").replace("/", ".")
        defects = _reader_scope_defects(dotted)
        if defects:
            offenders[path] = defects
    return offenders


@test_level(E2E_LEVEL)
class MarkdownReaderClassClosureTests(unittest.TestCase):
    """IMPL-8: the class closes across every `markdown-*` reader, derived not listed.

    Wave 2 declared classes in the six previously-unscoped readers, one module per
    agent. This is the seventh piece: a check that reads `GATE_COMMANDS` itself, so a
    future eighth `markdown-*` reader shipped WITHOUT the mechanism is caught the first
    run after it exists, rather than sitting unscoped and unnoticed the way six of the
    seven did before this round.
    """

    def test_the_reader_set_has_one_entry_per_gate_and_grows_to_eight(self) -> None:
        # IMPL-5 (round-12 package) split two readers into sibling shards and round
        # 14's `OP-03` added `tests/test_gate_reader_scope_contract.py` beside the
        # runtime reader, so the module-path count (11, with v73's third report-reader
        # shard) and the distinct-gate count (7) diverge on purpose; "grows to eight" is
        # about gates, which naming another module under an existing gate never changes.
        modules = _markdown_reader_modules()
        self.assertEqual(len(set(modules.values())), 7)
        self.assertEqual(len(modules), 11)
        for module in modules:
            self.assertTrue((ROOT / module).is_file(), module)

        extra_gate = type("Gate", (), {"value": "markdown-extra-reader"})()
        extra_command = type(
            "Command",
            (),
            {"argv": ("python3", "-m", "unittest", "tests.test_extra_reader")},
        )()
        substitute: dict[object, object] = dict(dispatch.GATE_COMMANDS)
        substitute[extra_gate] = extra_command
        grown = _markdown_reader_modules(substitute)
        self.assertEqual(len(set(grown.values())), 8)
        self.assertEqual(len(grown), 12)
        self.assertIn("tests/test_extra_reader.py", grown)

    def test_the_derivation_names_no_reader_module_by_string_literal(self) -> None:
        # The other half of "derived, not listed": AST rather than a live-table
        # assertion, because a live table already agreeing with itself proves
        # nothing about whether a name is hard-coded inside the derivation.
        import ast

        source = Path(__file__).read_text(encoding="utf-8")
        function = next(
            node
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.FunctionDef)
            and node.name == "_markdown_reader_modules"
        )
        literals = {
            node.value
            for node in ast.walk(function)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
        }
        for path, gate_value in _markdown_reader_modules().items():
            self.assertNotIn(path, literals)
            self.assertNotIn(path.removesuffix(".py").replace("/", "."), literals)
            self.assertNotIn(gate_value, literals)

    def test_every_real_reader_passes_the_derived_property(self) -> None:
        # Over the live tree after waves 1 and 2: this is the class-closure claim
        # itself, and the value this test asserts is exactly the source `Read how`'s
        # post-condition — zero unscoped readers, derived independently of it.
        offenders = _unscoped_markdown_readers()
        self.assertEqual(offenders, {}, offenders)

    def test_the_seventh_reader_is_an_unmodified_negative_control(self) -> None:
        # `tests/test_report_content_contract.py` carries the reference
        # implementation inline (`tests/gate_scope.py`'s own docstring says so).
        # IMPL-5 (round-12 package) split it into two shards for wall-clock reasons —
        # this asserts the FIRST shard still carries a live gate_scope/load_tests
        # census unmodified by that split, not that the module's bytes never moved.
        modules = _markdown_reader_modules()
        report_reader = next(
            path for path, gate in modules.items() if gate == "markdown-report-reader"
        )
        self.assertEqual(report_reader, "tests/test_report_content_contract.py")
        self.assertEqual(
            _reader_scope_defects(report_reader.removesuffix(".py").replace("/", ".")),
            [],
        )

    def test_a_fabricated_eighth_gate_with_no_mechanism_reddens_the_check(
        self,
    ) -> None:
        # `tests/gate_scope.py` carries no `unittest.TestCase` and no `load_tests`; it
        # stands in for a module shipped with no mechanism at all, exactly the shape a
        # careless eighth reader would take.
        extra_gate = type("Gate", (), {"value": "markdown-extra-reader"})()
        extra_command = type(
            "Command", (), {"argv": ("python3", "-m", "unittest", "tests.gate_scope")}
        )()
        substitute: dict[object, object] = dict(dispatch.GATE_COMMANDS)
        substitute[extra_gate] = extra_command
        offenders = _unscoped_markdown_readers(substitute)
        self.assertIn("tests/gate_scope.py", offenders)
        self.assertIn("no load_tests", offenders["tests/gate_scope.py"][0])

    def test_removing_the_mechanism_from_a_real_reader_reddens_the_check_by_name(
        self,
    ) -> None:
        # The mutation lands on the imported module OBJECT, never on a file on disk:
        # this check's whole point is that it runs the real reader rather than
        # parsing it, so the falsifying mutation is removing what it actually runs.
        # Reverted in the same test, so the module is unaffected once this returns.
        module = importlib.import_module("tests.test_finding_guard")
        original_load_tests = module.load_tests
        try:
            del module.load_tests
            offenders = _unscoped_markdown_readers()
        finally:
            module.load_tests = original_load_tests
        self.assertIn("tests/test_finding_guard.py", offenders)
        self.assertIn(
            "declares no load_tests", offenders["tests/test_finding_guard.py"][0]
        )
        # Restored: the same check is green again on the unmutated module.
        self.assertIs(module.load_tests, original_load_tests)
        self.assertEqual(_unscoped_markdown_readers(), {})

    def test_the_dispatcher_half_closes_over_the_same_derived_set(self) -> None:
        # "Close the class" has a dispatcher half too: every derived reader gate
        # carries the selector, and every one that does receives the staged subject
        # when one is bound. Asserted here over `_markdown_reader_modules()` itself,
        # so this and the module-property check above share one derivation rather
        # than two independently-hand-counted sevens.
        modules = _markdown_reader_modules()
        declaring = {
            gate.value
            for gate, command in dispatch.GATE_COMMANDS.items()
            if any(name == dispatch.GATE_SCOPE_ENVIRONMENT for name, _ in command.env)
        }
        self.assertEqual(set(modules.values()), declaring)

        bound = dispatch.commands_for_gate_ids(
            tuple(dispatch.GATE_COMMANDS), None, ("docs/impl-guides/a.md",)
        )
        receiving = {
            gate.value
            for gate, command in zip(dispatch.GATE_COMMANDS, bound, strict=True)
            if any(
                name == dispatch.STAGED_SUBJECT_ENVIRONMENT for name, _ in command.env
            )
        }
        self.assertEqual(receiving, declaring)


@test_level(E2E_LEVEL)
class TargetedGateModuleSelectionTests(unittest.TestCase):
    """v148 CR-01, operator decision D11-B: which test modules the targeted gate runs.

    Every test module once a staged path is not a `.py` file or is a package
    `__init__.py`, because a test reads, runs or fingerprints such a file by
    path and no import names it; otherwise the staged Python paths' import
    reach. Each commit in `MISSED` took the P1 route; the import reach left out
    the test the release gate then failed.
    """

    MISSED = {
        "16.12.37 (ea012a1e)": (
            (
                "references/runtime-execution.md",
                "start-impl/SKILL.md",
                "tests/test_round_close.py",
                "tests/test_runtime_execution_contract.py",
                "tests/test_wave_driver.py",
                "tools/outcome_measurement_recovery.py",
                "tools/round_close.py",
            ),
            "tests.test_full_measurements_contract",
        ),
        "16.12.43 (9280ecea)": (
            (
                "tests/__init__.py",
                "tests/test_claude_models.py",
                "tests/test_guardian_register.py",
                "tests/test_launch_preconditions.py",
                "tests/test_protected_workspace.py",
                "tests/test_runtime_execution_contract.py",
                "tests/test_suite_entrypoint_contract.py",
                "tests/test_terminal_bootstrap_sandbox.py",
                "tests/test_terminal_owner.py",
                "tools/claude_models.py",
            ),
            "tests.test_install_contract",
        ),
        "16.12.49 (a475c736)": (
            (
                "impl-verify/SKILL.md",
                "pragmatic-review/SKILL.md",
                "tests/test_falsifiable_card_contract.py",
            ),
            "tests.test_artifact_roots",
        ),
    }

    def run_modules(self, root: Path, staged: tuple[str, ...]) -> list[str]:
        """The `--module` values the targeted gate hands the runner, with nothing run."""

        launched: list[list[str]] = []

        def runner(argv: list[str], **_options: object) -> SimpleNamespace:
            launched.append(list(argv))
            return SimpleNamespace(returncode=0)

        plan = SimpleNamespace(evidence=tuple(SimpleNamespace(path=p) for p in staged))
        with (
            patch.object(dispatch.host_gate_lock, "call", lambda _what, run: run()),
            patch.object(dispatch, "_to_stderr", runner),
            patch.object(dispatch, "_reader_gates", lambda _plan: ()),
            redirect_stderr(io.StringIO()),
        ):
            status = dispatch.targeted_gate(root, plan)
        self.assertEqual((0, 1), (status, len(launched)), launched)
        argv = launched[0]
        return [
            value
            for flag, value in zip(argv, argv[1:], strict=False)
            if flag == "--module"
        ]

    @staticmethod
    def planted_root(directory: str) -> Path:
        """A target whose two test modules split by import: one reaches `tools.widget`."""

        root = Path(directory)
        for relative, text in (
            ("tests/__init__.py", ""),
            ("tests/test_alpha.py", "import unittest\n"),
            ("tests/test_widget.py", "import tools.widget\n"),
            ("tools/__init__.py", ""),
            ("tools/widget.py", "VALUE = 1\n"),
        ):
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / relative).write_text(text, encoding="utf-8")
        return root

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_measured_miss_runs_the_test_its_release_gate_failed(self) -> None:
        modules = sorted(f"tests.{path.stem}" for path in ROOT.glob("tests/test_*.py"))
        for release, (staged, failed) in self.MISSED.items():
            with self.subTest(release=release):
                # The negative control: the import reach still leaves it out ...
                self.assertNotIn(failed, gate_depth.test_reach(ROOT, staged)["default"])
                # ... and the targeted gate runs it anyway, with every other module.
                ran = self.run_modules(ROOT, staged)
                self.assertIn(failed, ran)
                self.assertEqual(modules, ran)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_python_only_staged_set_keeps_the_import_reach(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.planted_root(directory)
            self.assertEqual(
                ["tests.test_widget"], self.run_modules(root, ("tools/widget.py",))
            )
        # On this tree too: a staged tool runs its importers, never every module.
        staged = ("tools/claude_models.py",)
        modules = sorted(f"tests.{path.stem}" for path in ROOT.glob("tests/test_*.py"))
        reach = gate_depth.test_reach(ROOT, staged)["default"]
        ran = self.run_modules(ROOT, staged)
        self.assertEqual(reach, ran)
        self.assertTrue(ran)
        self.assertLess(len(ran), len(modules))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_package_init_runs_every_module(self) -> None:
        every = ["tests.test_alpha", "tests.test_widget"]
        with tempfile.TemporaryDirectory() as directory:
            root = self.planted_root(directory)
            for init in ("tests/__init__.py", "tools/__init__.py"):
                with self.subTest(init=init):
                    staged = ("tools/widget.py", init)
                    # The negative control: the import reach leaves `test_alpha` out.
                    self.assertNotIn(
                        "tests.test_alpha",
                        gate_depth.test_reach(root, staged)["default"],
                    )
                    self.assertEqual(every, self.run_modules(root, staged))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_docs_path_alone_does_not_widen_the_selection(self) -> None:
        # D11-B as v148 priced it (+19.0 s): `docs/` keeps its readers' sweeps.
        self.assertEqual(
            (False, False, True, True),
            (
                dispatch.runs_every_test_module(("docs/audits/notes.md",)),
                dispatch.runs_every_test_module(
                    ("docs/audits/notes.md", "tools/widget.py")
                ),
                dispatch.runs_every_test_module(("docs/audits/notes.md", "notes.md")),
                dispatch.runs_every_test_module(("docs/__init__.py",)),
            ),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_reader_planted_after_this_reading_runs_without_any_declaration(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            (root / "tests" / "__init__.py").write_text("", encoding="utf-8")
            (root / "tests" / "test_alpha.py").write_text(
                "import unittest\n", encoding="utf-8"
            )
            # It imports nothing it reads: the file reaches it by path alone.
            (root / "tests" / "test_future_reader.py").write_text(
                "from pathlib import Path\n"
                "TEXT = (Path(__file__).resolve().parents[1] / 'notes.md').read_text()\n",
                encoding="utf-8",
            )
            self.assertEqual(
                [],
                gate_depth.test_reach(root, ("notes.md",))["default"],
            )
            self.assertEqual(
                ["tests.test_alpha", "tests.test_future_reader"],
                self.run_modules(root, ("notes.md",)),
            )

    def test_consumer_core_plan_narrows_consumer_lifecycle_gates_only(self) -> None:
        from dataclasses import dataclass

        @dataclass(frozen=True)
        class _FakePlan:
            executable: bool
            gates: tuple[dispatch.GateId, ...]

        full = _FakePlan(
            True,
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.FINDING_READER,
                dispatch.GateId.REPORT_READER,
                dispatch.GateId.RUNTIME_READER,
            ),
        )
        with tempfile.TemporaryDirectory() as directory:
            consumer_root = Path(directory)
            narrowed = dispatch.consumer_core_plan(full, consumer_root)
            self.assertEqual(narrowed.gates, (dispatch.GateId.LOSSLESS,))
            mixed = _FakePlan(
                True,
                (
                    dispatch.GateId.LOSSLESS,
                    dispatch.GateId.REPORT_READER,
                    dispatch.GateId.PYTHON_INTEGRATION,
                ),
            )
            self.assertEqual(
                dispatch.consumer_core_plan(mixed, consumer_root).gates,
                (dispatch.GateId.LOSSLESS, dispatch.GateId.PYTHON_INTEGRATION),
            )
        # Toolkit self-development keeps all reader gates unchanged.
        self.assertEqual(
            dispatch.consumer_core_plan(full, dispatch.ROOT).gates, full.gates
        )


@test_level(E2E_LEVEL)
class ConsumerTargetedGateTests(unittest.TestCase):
    """The targeted gate over a consumer that keeps its tests outside `tests/`."""

    PASSING = (
        "import unittest, widget\n"
        "class T(unittest.TestCase):\n"
        "    def test_v(self): self.assertEqual(widget.val(), 1)\n"
    )

    @staticmethod
    def write(root: Path, files: dict[str, str]) -> None:
        for relative, text in files.items():
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / relative).write_text(text, encoding="utf-8")

    @staticmethod
    def plan(*staged: str) -> SimpleNamespace:
        return SimpleNamespace(evidence=tuple(SimpleNamespace(path=p) for p in staged))

    @staticmethod
    def module_argv(name: str) -> list[str]:
        """The direct run of one test file: its own module, imported by name."""

        return [sys.executable, "-P", "-m", "unittest", name]

    def gate(self, root: Path, *staged: str, inline: bool = False) -> tuple[int, str]:
        """The targeted gate's status and the output of everything it started."""

        output: list[str] = []

        def capture(argv: list[str], **options: object) -> SimpleNamespace:
            result = subprocess.run(
                argv,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                **options,  # type: ignore[arg-type]
            )
            output.append(result.stdout)
            return SimpleNamespace(returncode=result.returncode)

        with (
            patch.object(dispatch, "_to_stderr", capture),
            patch.object(dispatch, "_reader_gates", lambda _plan: ()),
            redirect_stderr(io.StringIO()) as stderr,
        ):
            status = dispatch.targeted_gate(root, self.plan(*staged), inline=inline)
        return status, "".join(output) + stderr.getvalue()

    def launches(self, root: Path, *staged: str) -> list[tuple[list[str], dict]]:
        """Every argv and options the targeted gate hands its process runner, run nothing."""

        launched: list[tuple[list[str], dict]] = []

        def record(argv: list[str], **options: dict) -> SimpleNamespace:
            launched.append((list(argv), options))
            return SimpleNamespace(returncode=0)

        with (
            patch.object(dispatch, "_to_stderr", record),
            patch.object(dispatch, "_reader_gates", lambda _plan: ()),
            patch.object(dispatch.host_gate_lock, "call", lambda _what, run: run()),
            redirect_stderr(io.StringIO()),
        ):
            self.assertEqual(0, dispatch.targeted_gate(root, self.plan(*staged)))
        return launched

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_consumer_test_runs_and_a_broken_one_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                {
                    "scripts/widget.py": "def val():\n    return 1\n",
                    "scripts/test_widget.py": self.PASSING,
                    "scripts/orphan.py": "X = 1\n",
                },
            )
            for staged in ("scripts/test_widget.py", "scripts/widget.py"):
                with self.subTest(staged=staged):
                    status, output = self.gate(root, staged, inline=True)
                    self.assertEqual(0, status, output)
                    self.assertIn("Ran 1 test", output)
            self.write(
                root, {"scripts/test_widget.py": self.PASSING.replace("1)", "2)")}
            )
            status, output = self.gate(root, "scripts/widget.py", inline=True)
            self.assertNotEqual(0, status)
            self.assertIn("AssertionError", output)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_file_no_test_reaches_still_refuses_with_the_unchanged_text(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                {
                    "scripts/test_widget.py": self.PASSING,
                    "scripts/orphan.py": "X = 1\n",
                    # Imported only by a test in a skipped directory, under a name the
                    # staged path derives: the skip alone keeps `lib/only.py` unreached.
                    "lib/only.py": "",
                    ".venv/test_only.py": "from lib import only\n",
                },
            )
            for staged in ("scripts/orphan.py", "lib/only.py"):
                with self.subTest(staged=staged):
                    with self.assertRaises(dispatch.DispatchRefused) as raised:
                        self.gate(root, staged, inline=True)
                    self.assertEqual(
                        f"TARGETED_GATE_SELECTS_NOTHING: {staged} reaches no test "
                        "module; commit .plumbrule/integration-gate.json, or take the "
                        "full route",
                        str(raised.exception),
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_dispatcher_reading_runs_end_to_end_on_a_staged_index(self) -> None:
        def git(root: Path, *argv: str) -> None:
            subprocess.run(["git", *argv], cwd=root, check=True, capture_output=True)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            for argv in (
                ("init", "-q"),
                ("config", "user.email", "t@e"),
                ("config", "user.name", "t"),
            ):
                git(root, *argv)
            self.write(
                root,
                {
                    "scripts/widget.py": "def val():\n    return 1\n",
                    "scripts/test_widget.py": self.PASSING,
                    "scripts/orphan.py": "X = 1\n",
                },
            )
            git(root, "add", ".")
            git(root, "commit", "-qm", "seed")
            outcomes = []
            for path, text in (
                ("scripts/test_widget.py", self.PASSING + "# ok\n"),
                ("scripts/test_widget.py", self.PASSING.replace("1)", "2)")),
                ("scripts/orphan.py", "X = 2\n"),
            ):
                self.write(root, {path: text})
                git(root, "add", path)
                try:
                    with (
                        patch.object(dispatch, "_to_stderr", self.quiet_run),
                        redirect_stderr(io.StringIO()),
                    ):
                        plan = dispatch.derive_staged_gate_plan(root)
                        outcomes.append(dispatch.targeted_gate(root, plan, inline=True))
                except dispatch.DispatchRefused as refusal:
                    outcomes.append(str(refusal).split(":")[0])
                git(root, "reset", "-q", "--hard", "HEAD")
            self.assertEqual([0, 1, "TARGETED_GATE_SELECTS_NOTHING"], outcomes)

    @staticmethod
    def quiet_run(argv: list[str], **options: object) -> SimpleNamespace:
        result = subprocess.run(
            argv,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            **options,  # type: ignore[arg-type]
        )
        return SimpleNamespace(returncode=result.returncode)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_testcase_module_runs_with_or_without_a_main_block(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            main = 'if __name__ == "__main__":\n    unittest.main()\n'
            body = "class T(unittest.TestCase):\n    def test_v(self): {check}\n"
            self.write(
                root,
                {
                    "scripts/test_plain.py": "import unittest\n"
                    + body.format(check="self.assertTrue(True)"),
                    "scripts/test_main.py": "import unittest\n"
                    + body.format(check="self.assertTrue(True)")
                    + main,
                    "scripts/test_broken.py": "import unittest\n"
                    + body.format(check="self.assertTrue(False)"),
                    "scripts/test_broken_main.py": "import unittest\n"
                    + body.format(check="self.assertTrue(False)")
                    + main,
                    # A `TestCase` class with no test method ran no test.
                    "scripts/test_empty.py": "import unittest\n"
                    "class T(unittest.TestCase):\n    pass\n",
                },
            )
            results = {
                name: self.gate(root, f"scripts/{name}.py")[0]
                for name in (
                    "test_plain",
                    "test_main",
                    "test_broken",
                    "test_broken_main",
                    "test_empty",
                )
            }
            self.assertEqual(
                {
                    "test_plain": 0,
                    "test_main": 0,
                    "test_broken": 1,
                    "test_broken_main": 1,
                    "test_empty": 5,
                },
                results,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_directory_named_like_an_importable_package_still_runs_its_tests(
        self,
    ) -> None:
        # `test` is the standard library's regular package: a dotted `test.test_widget`
        # resolves there, never to this directory, unless the file is imported by name.
        for init in (False, True):
            with self.subTest(init=init), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                files = {
                    "test/widget.py": "def val():\n    return 1\n",
                    "test/test_widget.py": self.PASSING,
                }
                if init:
                    files["test/__init__.py"] = ""
                self.write(root, files)
                for staged in ("test/test_widget.py", "test/widget.py"):
                    status, output = self.gate(root, staged, inline=True)
                    self.assertEqual(0, status, output)
                    self.assertIn("Ran 1 test", output)
                # The negative control: the same file broken still fails.
                self.write(
                    root, {"test/test_widget.py": self.PASSING.replace("1)", "2)")}
                )
                status, output = self.gate(root, "test/widget.py", inline=True)
                self.assertNotEqual(0, status)
                self.assertIn("AssertionError", output)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_test_inside_a_package_chain_is_imported_from_the_chain_top(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                {
                    "src/__init__.py": "",
                    "src/helper.py": "VALUE = 1\n",
                    "src/test_rel.py": "import unittest\nfrom . import helper\n"
                    "class T(unittest.TestCase):\n"
                    "    def test_v(self): self.assertEqual(helper.VALUE, 1)\n",
                },
            )
            self.assertEqual(0, self.gate(root, "src/test_rel.py")[0])
            argv = self.launches(root, "src/test_rel.py")[0][0]
            # The module is named from the top of its package chain, so its relative
            # import resolves; a directory without `__init__.py` is its own top.
            self.assertEqual(self.module_argv("src.test_rel"), argv)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_test_file_runs_alone_and_its_own_result_decides(self) -> None:
        failing = self.PASSING.replace("1)", "2)")
        broken_init = "import not_installed_dependency\n"
        # Each layout holds a staged test that passes, then the same layout with its own
        # assertion broken: the second is the control that the first reads the file itself.
        layouts = {
            "a failing same-named test in a sub-package": (
                "scripts/test_widget.py",
                {
                    "scripts/widget.py": "def val():\n    return 1\n",
                    "scripts/pkg/__init__.py": "",
                    "scripts/pkg/widget.py": "def val():\n    return 1\n",
                    "scripts/pkg/test_widget.py": failing,
                },
            ),
            "a sub-package whose __init__ cannot import": (
                "scripts/test_widget.py",
                {
                    "scripts/widget.py": "def val():\n    return 1\n",
                    "scripts/pkg/__init__.py": broken_init,
                },
            ),
            "an unrelated package that cannot import beside a root-level test": (
                "test_widget.py",
                {
                    "widget.py": "def val():\n    return 1\n",
                    "other/__init__.py": broken_init,
                },
            ),
        }
        for label, (staged, files) in layouts.items():
            with self.subTest(label), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write(root, {**files, staged: self.PASSING})
                status, output = self.gate(root, staged)
                self.assertEqual(0, status, output)
                self.assertIn("Ran 1 test", output)
                self.write(root, {staged: failing})
                self.assertNotEqual(0, self.gate(root, staged)[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_package_load_tests_hook_does_not_replace_the_staged_file(self) -> None:
        passing = (
            "import unittest\nclass T(unittest.TestCase):\n    def test_v(self): pass\n"
        )
        failing = passing.replace("pass", "self.fail('broken')")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                {
                    "pkg/__init__.py": "def load_tests(loader, tests, pattern):\n"
                    "    return loader.loadTestsFromName('pkg.test_a')\n",
                    "pkg/test_a.py": passing,
                    "pkg/test_b.py": failing,
                },
            )
            status, output = self.gate(root, "pkg/test_b.py")
            self.assertEqual(1, status, output)
            self.assertIn("broken", output)
            # The negative control: the same staged file passing reads 0.
            self.write(root, {"pkg/test_b.py": passing})
            self.assertEqual(0, self.gate(root, "pkg/test_b.py")[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_file_without_a_testcase_fails_closed_naming_the_declaration(
        self,
    ) -> None:
        for path, text in {
            "scripts/test_pytest_only.py": "def test_v():\n    assert True\n",
            "scripts/test_syntax.py": "def (:\n",
            "scripts/test_script.py": "if __name__ == '__main__':\n    pass\n",
            # Inside the runner's universe the runner refuses it: no test ran.
            "tests/test_pytest_style.py": "def test_v():\n    assert True\n",
        }.items():
            with self.subTest(path=path), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write(root, {path: text})
                if path.startswith("tests/"):
                    self.write(root, {"tests/__init__.py": ""})
                status, output = self.gate(root, path)
                self.assertNotEqual(0, status)
                lines = [
                    line
                    for line in output.splitlines()
                    if line.startswith(f"targeted gate: {path} ")
                ]
                self.assertEqual(1, len(lines), output)
                self.assertIn("cannot be run", lines[0])
                self.assertIn(dispatch.round_evidence.INTEGRATION_GATE, lines[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_testcase_subclass_name_is_a_test_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                {
                    "scripts/test_async.py": "import unittest\n"
                    "class T(unittest.IsolatedAsyncioTestCase):\n"
                    "    async def test_v(self): pass\n"
                },
            )
            status, output = self.gate(root, "scripts/test_async.py")
            self.assertEqual(0, status, output)
            self.assertIn("Ran 1 test", output)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_first_non_zero_file_status_is_returned_and_stops_the_rest(
        self,
    ) -> None:
        case = "import unittest\nclass T(unittest.TestCase):\n    pass\n"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                {
                    "scripts/test_a_bad.py": case + "raise SystemExit(7)\n",
                    "scripts/test_b_ok.py": case + 'print("B-RAN")\n',
                },
            )
            status, output = self.gate(
                root, "scripts/test_b_ok.py", "scripts/test_a_bad.py"
            )
            self.assertEqual(7, status)
            # The failing file ran first and the passing one after it never started.
            self.assertNotIn("B-RAN", output)
            # The negative control: with nothing failing, both files run.
            ran = [
                argv
                for argv, _options in self.launches(
                    root, "scripts/test_b_ok.py", "scripts/test_a_bad.py"
                )
            ]
            self.assertEqual(2, len(ran))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_runner_modules_keep_the_runner_and_other_files_run_directly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            case = "import unittest\nclass T(unittest.TestCase):\n    pass\n"
            self.write(
                root,
                {
                    "tests/__init__.py": "",
                    "tests/test_alpha.py": case,
                    "tests/unit/test_beta.py": case,
                    "scripts/test_gamma.py": case,
                },
            )
            with patch.dict(
                os.environ,
                {
                    dispatch.GATE_SCOPE_ENVIRONMENT: "staged-artifact",
                    "PYTHONPATH": "/elsewhere",
                },
            ):
                launched = self.launches(
                    root,
                    "tests/test_alpha.py",
                    "tests/unit/test_beta.py",
                    "scripts/test_gamma.py",
                )
            argvs = [argv for argv, _options in launched]
            runner_argvs = [argv for argv in argvs if "--module" in argv]
            self.assertEqual(1, len(runner_argvs))
            self.assertEqual(
                ["tests.test_alpha"],
                [
                    value
                    for flag, value in zip(
                        runner_argvs[0], runner_argvs[0][1:], strict=False
                    )
                    if flag == "--module"
                ],
            )
            self.assertEqual(
                sorted(
                    [
                        self.module_argv("test_gamma"),
                        self.module_argv("test_beta"),
                    ]
                ),
                sorted(argv for argv in argvs if "unittest" in argv),
            )
            for argv, options in launched:
                with self.subTest(argv=argv[-1]):
                    directory = {
                        "test_gamma": "scripts",
                        "test_beta": "tests/unit",
                    }.get(argv[-1], "")
                    self.assertEqual(root, options["cwd"])
                    environment = options["env"]
                    self.assertNotIn(dispatch.GATE_SCOPE_ENVIRONMENT, environment)
                    self.assertEqual("1", environment["PYTHONDONTWRITEBYTECODE"])
                    if "unittest" in argv:
                        # The file's own directory is its top here, so it comes first once.
                        self.assertEqual(
                            os.pathsep.join(
                                [
                                    str(root / directory),
                                    str(root),
                                    "/elsewhere",
                                ]
                            ),
                            environment["PYTHONPATH"],
                        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_set_reaching_only_non_runner_files_never_starts_the_runner(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                {
                    "tests/__init__.py": "",
                    "tests/test_alpha.py": "import unittest\n",
                    "tests/unit/test_x.py": "import unittest\n"
                    "class T(unittest.TestCase):\n    pass\n",
                },
            )
            launched = self.launches(root, "tests/unit/test_x.py")
            self.assertEqual(
                [self.module_argv("test_x")],
                [argv for argv, _options in launched],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_this_repository_still_routes_its_tests_through_the_runner_alone(
        self,
    ) -> None:
        for staged in (("tools/gate_depth.py",), ("tests/test_gate_depth.py",)):
            with self.subTest(staged=staged):
                launched = self.launches(ROOT, *staged)
                self.assertEqual(1, len(launched))
                argv = launched[0][0]
                self.assertEqual(
                    str(ROOT / "tools" / "concurrent_test_run.py"), argv[1]
                )
                modules = [
                    value
                    for flag, value in zip(argv, argv[1:], strict=False)
                    if flag == "--module"
                ]
                self.assertTrue(modules)
                self.assertTrue(
                    all(re.fullmatch(r"tests\.test_\w+", name) for name in modules),
                    modules,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_non_python_path_runs_every_discovered_test_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            case = "import unittest\nclass T(unittest.TestCase):\n    pass\n"
            self.write(
                root,
                {
                    "tests/__init__.py": "",
                    "tests/test_alpha.py": case,
                    "scripts/test_gamma.py": case,
                    ".venv/test_skipped.py": case,
                },
            )
            argvs = [argv for argv, _options in self.launches(root, "notes.md")]
            self.assertEqual(
                [
                    "tests.test_alpha",
                    self.module_argv("test_gamma"),
                ],
                [
                    argvs[0][argvs[0].index("--module") + 1],
                    *argvs[1:],
                ],
            )
            self.assertEqual(2, len(argvs))


class ReaderBatchTests(unittest.TestCase):
    """One child runs a dispatch's consecutive staged-artifact readers.

    `_run_fixed` batches only for this module's own process runners; the table,
    the transcript and the observer line are untouched, so one status per gate
    still comes back in gate order.
    """

    SCOPE = ((dispatch.GATE_SCOPE_ENVIRONMENT, dispatch.STAGED_ARTIFACT_SCOPE),)

    def stage_note(self) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        for args in (
            ("init", "-q"),
            ("config", "user.email", "t@e"),
            ("config", "user.name", "t"),
        ):
            subprocess.run(["git", "-C", str(root), *args], check=True)
        (root / "README.md").write_text("hi\n", encoding="utf-8")
        (root / "docs").mkdir()
        (root / "docs/note.md").write_text("# Note\n", encoding="utf-8")
        for args in (
            ("add", "README.md"),
            ("commit", "-q", "-m", "init"),
            ("add", "docs/note.md"),
        ):
            subprocess.run(["git", "-C", str(root), *args], check=True)
        return root

    def reader_commands(self, workdir: str, modules: tuple[str, ...]) -> tuple:
        return tuple(
            dispatch.GateCommand(
                (sys.executable, "-m", "unittest", module),
                "toolkit",
                workdir,
                env=self.SCOPE,
            )
            for module in modules
        )

    def test_one_process_runs_every_staged_reader_in_gate_order(self) -> None:
        root = self.stage_note()
        original = subprocess.Popen
        spawned: list[tuple[str, ...]] = []

        def spy(args: object, *rest: object, **options: object) -> object:
            spawned.append(tuple(map(str, args)))  # type: ignore[call-overload]
            options.setdefault("stdout", subprocess.DEVNULL)
            options.setdefault("stderr", subprocess.DEVNULL)
            return original(args, *rest, **options)  # type: ignore[call-overload]

        with patch.object(subprocess, "Popen", spy):
            plan, results = dispatch.dispatch_staged(root)

        self.assertEqual(plan.gates[0], dispatch.GateId.LOSSLESS)
        self.assertEqual(len(plan.gates), 8)
        self.assertEqual([result.returncode for result in results], [0] * 8)
        transcript = dispatch.parse_executed_gate_observer_line(
            dispatch._executed_gate_observer_line(
                dispatch.executed_gate_transcript(plan, results)
            )
        )
        self.assertEqual(transcript.gate_ids, plan.gates)
        children = [
            argv
            for argv in spawned
            if Path(argv[0]).name != "git" and Path(argv[1]).name != "finding_guard.py"
        ]
        self.assertEqual(len(children), 1)
        self.assertEqual(
            children[0][4:],
            tuple(
                ",".join(dispatch.GATE_COMMANDS[gate].argv[3:])
                for gate in plan.gates[1:]
            ),
        )

    def test_a_failing_reader_stops_the_batch_and_keeps_its_own_exit_status(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "rb_ok.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_ok(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (work / "rb_bad.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_bad(self):\n"
                "        self.fail('second reader')\n",
                encoding="utf-8",
            )
            (work / "rb_never.py").write_text(
                "import pathlib, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_never(self):\n"
                f"        pathlib.Path({str(work / 'ran')!r}).write_text('x')\n",
                encoding="utf-8",
            )
            commands = self.reader_commands(directory, ("rb_ok", "rb_bad", "rb_never"))

            def quiet(argv: object, **options: object) -> object:
                return subprocess.run(
                    argv,
                    capture_output=True,
                    **options,  # type: ignore[call-overload]
                )

            with patch.object(dispatch, "_BATCHING_RUNNERS", (quiet,)):
                results = dispatch._run_fixed(commands, Path(directory), quiet)

            self.assertEqual([result.returncode for result in results], [0, 1])
            self.assertFalse((work / "ran").exists())

    def test_an_injected_runner_still_receives_one_call_per_gate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            commands = dispatch.commands_for_gate_ids(
                tuple(
                    dispatch.GateId(gate.value) for gate in finding_guard._MARKDOWN_FULL
                ),
                root,
            )
            calls: list[tuple[tuple[str, ...], dict[str, object]]] = []

            def runner(argv: tuple[str, ...], **options: object) -> object:
                calls.append((argv, options))
                return SimpleNamespace(returncode=0)

            results = dispatch._run_fixed(commands, root.resolve(), runner)

        self.assertEqual(len(results), len(commands))
        self.assertEqual([argv for argv, _ in calls], [c.argv for c in commands])
        for command, (_argv, options) in zip(commands, calls, strict=True):
            self.assertIs(options["shell"], False)
            self.assertIs(options["check"], False)
            self.assertEqual(
                options["cwd"],
                (dispatch.ROOT / command.workdir).resolve()
                if command.cwd == "toolkit"
                else root.resolve(),
            )
            self.assertEqual("env" in options, bool(command.env))

    @staticmethod
    def child_reporting(written: str | None, exit_status: int) -> Callable[..., object]:
        """A stand-in child that writes ``written`` as its status file and exits."""

        def child(argv: tuple[str, ...], **_options: object) -> object:
            if written is not None:
                Path(argv[argv.index("--internal-reader-batch") + 1]).write_text(
                    written, encoding="utf-8"
                )
            return SimpleNamespace(returncode=exit_status)

        return child

    def test_a_child_without_a_complete_status_list_fails_closed(self) -> None:
        reported_by_case: dict[str, tuple[str | None, int, list[int]]] = {
            "no status file, clean exit": (None, 0, [1]),
            "no status file, killed by a signal": (None, -9, [-9]),
            "status file that is not JSON": ("not json", 0, [1]),
            "first gate only, clean exit": ("[0]", 0, [0, 1]),
            "first gate only, killed by a signal": ("[0]", -15, [0, -15]),
            "more statuses than gates": ("[0, 0, 0, 0]", 0, [1]),
            "a boolean is no status": ("[true, 0, 0]", 0, [1]),
            "complete list, child exits non-zero": ("[0, 0, 0]", 3, [0, 0, 3]),
            "nothing counts after a failure": ("[0, 2, 0]", 2, [0, 2]),
        }
        for case, (written, exit_status, expected) in reported_by_case.items():
            with self.subTest(case):
                child = self.child_reporting(written, exit_status)
                commands = dispatch.commands_for_gate_ids(
                    (
                        dispatch.GateId.FINDING_READER,
                        dispatch.GateId.FALSIFIABILITY_READER,
                        dispatch.GateId.GOAL_READER,
                    ),
                    dispatch.ROOT,
                )
                with patch.object(dispatch, "_BATCHING_RUNNERS", (child,)):
                    results = dispatch._run_fixed(commands, dispatch.ROOT, child)
                self.assertEqual([r.returncode for r in results], expected)

    def test_lossless_and_integration_gates_keep_their_own_process_and_place(
        self,
    ) -> None:
        gates = (
            dispatch.GateId.LOSSLESS,
            dispatch.GateId.FINDING_READER,
            dispatch.GateId.GOAL_READER,
            dispatch.GateId.PYTHON_INTEGRATION,
            dispatch.GateId.LIGHTWEIGHT_READER,
            dispatch.GateId.REPORT_READER,
        )
        commands = dispatch.commands_for_gate_ids(gates, dispatch.ROOT)
        calls: list[tuple[str, ...]] = []

        def child(argv: tuple[str, ...], **_options: object) -> object:
            calls.append(argv)
            if "--internal-reader-batch" in argv:
                position = argv.index("--internal-reader-batch")
                Path(argv[position + 1]).write_text(
                    json.dumps([0] * len(argv[position + 2 :])), encoding="utf-8"
                )
            return SimpleNamespace(returncode=0)

        with patch.object(dispatch, "_BATCHING_RUNNERS", (child,)):
            results = dispatch._run_fixed(commands, dispatch.ROOT, child)

        self.assertEqual([result.returncode for result in results], [0] * 6)
        self.assertEqual(
            [
                "batch" if "--internal-reader-batch" in argv else argv[1:3]
                for argv in calls
            ],
            [
                commands[0].argv[1:3],
                "batch",
                commands[3].argv[1:3],
                "batch",
            ],
        )
        self.assertEqual(
            [len(argv) - 4 for argv in calls if "--internal-reader-batch" in argv],
            [2, 2],
        )

    def test_main_routes_the_internal_batch_flag_to_its_child(self) -> None:
        argv = ["dispatch", "--internal-reader-batch", "/status.json", "a.b,a.c", "a.d"]
        with (
            patch.object(sys, "argv", argv),
            patch.object(dispatch, "_internal_reader_batch", return_value=4) as routed,
        ):
            self.assertEqual(dispatch.main(), 4)
        routed.assert_called_once_with(Path("/status.json"), ["a.b,a.c", "a.d"])


@test_level(E2E_LEVEL)
class RootRetainedEvidenceDispatchTests(unittest.TestCase):
    def test_root_json_dispatches_as_retained_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for args in (
                ("init", "-q"),
                ("config", "user.email", "test@example.com"),
                ("config", "user.name", "Test"),
            ):
                subprocess.run(
                    ["git", "-C", str(root), *args], check=True, capture_output=True
                )
            path = "docs/cycle-state/evidence/outcome-accounting.json"
            target = root / path
            target.parent.mkdir(parents=True)
            target.write_text('{"schema":"ok","count":1}\n', encoding="utf-8")
            subprocess.run(
                ["git", "-C", str(root), "add", "--", path],
                check=True,
                capture_output=True,
            )

            stdout, stderr = io.StringIO(), io.StringIO()
            with (
                patch.object(
                    sys, "argv", ["dispatch", "--root", str(root), "--execute"]
                ),
                patch.object(
                    dispatch,
                    "dispatch_plan",
                    return_value=[SimpleNamespace(returncode=0)],
                ),
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                self.assertEqual(dispatch.main(), 0)

        plan = json.loads(stdout.getvalue().splitlines()[0])
        self.assertEqual(plan["paths"][0]["role"], "retained-evidence")
        self.assertNotIn("no validator for retained program kind", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
