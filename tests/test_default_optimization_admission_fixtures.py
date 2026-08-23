from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.support import load_guard
from tools import optimization_shadow as shadow


ROOT = Path(__file__).resolve().parents[1]
GUARD = load_guard("finding_guard")
FIXTURE_ROOT = ROOT / "tests/fixtures/default-optimization-admission-v3"
SEED_ROOT = FIXTURE_ROOT / "seeds"

MEMO_STATIC_FILES = (
    "docs/audits/d2-fixtures/memo-byte-identical-a.md",
    "docs/audits/d2-fixtures/memo-byte-identical-b.md",
    "docs/impl-guides/d2-fixtures/memo-guide.md",
)
ROLE_STATIC_FILES = (
    "docs/audits/d2-fixtures/role-source.md",
    "docs/impl-guides/d2-fixtures/role-guide.md",
    "docs/impl-guides/d2-fixtures/role-valid-impl-report-20990101-0000.md",
)
STATIC_FILES = MEMO_STATIC_FILES + ROLE_STATIC_FILES
ROLE_REPORT_READER_TEST = (
    "tests.test_report_content_contract.GoalTupleLabelsInImplementationReportsTests."
    "test_no_post_rule_report_omits_a_goal_tuple_label"
)


class DefaultOptimizationAdmissionFixtureTests(unittest.TestCase):
    """Frozen D2 inputs, separate from the later admission/cutover decision."""

    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def copy_fixture_file(self, root: Path, relative: str) -> None:
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)

    def commit_fixture_baseline(self, root: Path, files: tuple[str, ...]) -> None:
        self.git(root, "add", "--", *files)
        staged = subprocess.run(
            ["git", "-C", str(root), "diff", "--cached", "--quiet"],
            check=False,
            capture_output=True,
        )
        if staged.returncode == 0:
            return
        self.assertEqual(staged.returncode, 1)
        self.git(root, "commit", "-qm", "D2 fixture baseline")

    def init_mini_repo(self, files: tuple[str, ...]) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "d2-fixture@example.test")
        self.git(root, "config", "user.name", "D2 fixture test")
        for relative in files:
            self.copy_fixture_file(root, relative)
        self.commit_fixture_baseline(root, files)
        return root

    def cloned_repo(self) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name) / "repo"
        subprocess.run(
            ["git", "clone", "--quiet", "--shared", str(ROOT), str(root)],
            check=True,
            capture_output=True,
        )
        self.git(root, "config", "user.email", "d2-fixture@example.test")
        self.git(root, "config", "user.name", "D2 fixture test")
        return root

    def seed_raw(self, name: str) -> bytes:
        raw = (SEED_ROOT / f"{name}.json").read_bytes()
        parsed = json.loads(raw)
        self.assertEqual(
            raw,
            shadow.canonical_json_bytes(parsed),
            f"{name} seed must be the canonical raw manifest consumed by D2",
        )
        self.assertEqual(parsed.get("schema"), shadow.SEED_SCHEMA)
        return raw

    def apply_seed(self, root: Path, seed_raw: bytes) -> tuple[str, tuple[str, ...]]:
        manifest = json.loads(seed_raw)
        entries = manifest["entries"]
        self.assertIsInstance(entries, list)
        paths = tuple(entry["path"] for entry in entries)
        self.assertEqual(paths, tuple(sorted(paths)))
        head_files = {path: (root / path).read_bytes() for path in paths}
        replacements = shadow.apply_seed_manifest(seed_raw, head_files)
        self.assertEqual(tuple(replacements), paths)
        for path, content in replacements.items():
            (root / path).write_bytes(content)
        self.git(root, "add", "--", *paths)
        return self.git(root, "write-tree").stdout.strip(), paths

    def run_memo_arm(
        self, root: Path, route: GUARD.MarkdownReaderRoute | None
    ) -> subprocess.CompletedProcess[bytes]:
        argv = [
            sys.executable,
            str(ROOT / "references/finding_guard.py"),
            "check",
            "--root",
            str(root),
            "--base",
            "HEAD",
            "--observer-json",
        ]
        if route is not None:
            argv.extend(("--reader-route", route.value))
        return subprocess.run(argv, check=False, capture_output=True, cwd=ROOT)

    def test_static_docs_are_discovered_inert_and_memo_bytes_match(self) -> None:
        paths, errors = GUARD._discover(ROOT)
        discovered = {path.relative_to(ROOT).as_posix() for path in paths}

        self.assertFalse(errors)
        self.assertTrue(set(STATIC_FILES).issubset(discovered))
        self.assertEqual(
            (ROOT / MEMO_STATIC_FILES[0]).read_bytes(),
            (ROOT / MEMO_STATIC_FILES[1]).read_bytes(),
        )
        for relative in STATIC_FILES:
            with self.subTest(relative=relative):
                artifact = GUARD.parse_artifact(ROOT, ROOT / relative)
                self.assertFalse(artifact.active)
                self.assertFalse(artifact.handoff)
                self.assertFalse(artifact.findings)
                self.assertFalse(artifact.cards)
                self.assertFalse(artifact.results)
                self.assertFalse(artifact.verifications)
                self.assertFalse(artifact.errors)

    def test_memo_seed_exercises_real_same_root_reader_pair(self) -> None:
        root = self.init_mini_repo(MEMO_STATIC_FILES)
        staged_tree, paths = self.apply_seed(root, self.seed_raw("memo"))
        self.assertEqual(paths, ("docs/impl-guides/d2-fixtures/memo-guide.md",))

        control = self.run_memo_arm(root, None)
        candidate = self.run_memo_arm(
            root, GUARD.MarkdownReaderRoute.CANDIDATE_MEMOIZED_V3
        )

        self.assertEqual(self.git(root, "write-tree").stdout.strip(), staged_tree)
        self.assertEqual(control.returncode, 1)
        self.assertEqual(candidate.returncode, 1)
        control_observation = GUARD.memoized_reader_d2_observation(
            control.stdout, control.stderr, control.returncode
        )
        candidate_observation = GUARD.memoized_reader_d2_observation(
            candidate.stdout, candidate.stderr, candidate.returncode
        )
        self.assertEqual(
            control_observation["semantic_projection"],
            candidate_observation["semantic_projection"],
        )
        # The active malformed guide is read once again by the guard's later
        # consistency pass.  The two inert, byte-identical audit fixtures are
        # the one content-keyed hit, so the real static corpus is 4 -> 3.
        self.assertEqual(control_observation["primary_metric"].get("value"), 4)
        self.assertEqual(candidate_observation["primary_metric"].get("value"), 3)
        self.assertLess(
            candidate_observation["primary_metric"].get("value", 0),
            control_observation["primary_metric"].get("value", 0),
        )
        self.assertIn(b"Handoff Scope exact refs differ", control.stderr)

    def test_role_seed_forms_real_staged_package_then_reaches_report_reader(
        self,
    ) -> None:
        root = self.cloned_repo()
        for relative in ROLE_STATIC_FILES:
            self.copy_fixture_file(root, relative)
        self.commit_fixture_baseline(root, ROLE_STATIC_FILES)

        baseline_reader = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", ROLE_REPORT_READER_TEST],
            cwd=root,
            check=False,
            capture_output=True,
        )
        self.assertEqual(
            baseline_reader.returncode,
            0,
            (baseline_reader.stdout + baseline_reader.stderr).decode("utf-8"),
        )

        staged_tree, paths = self.apply_seed(root, self.seed_raw("role"))
        full = GUARD.derive_staged_gate_plan(
            root, paths, route=GUARD.StagedGateRoute.FULL_V2
        )
        candidate = GUARD.derive_staged_gate_plan(
            root, paths, route=GUARD.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3
        )
        self.assertTrue(full.executable)
        self.assertTrue(candidate.executable)
        self.assertIn(GUARD.GateId.REPORT_READER, full.gates)
        self.assertIn(GUARD.GateId.REPORT_READER, candidate.gates)
        self.assertLess(len(candidate.gates), len(full.gates))

        guard = subprocess.run(
            [
                sys.executable,
                str(ROOT / "references/finding_guard.py"),
                "check",
                "--root",
                str(root),
                "--base",
                "HEAD",
            ],
            cwd=ROOT,
            check=False,
            capture_output=True,
        )
        self.assertEqual(guard.returncode, 0, guard.stderr.decode("utf-8"))
        report_reader = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", ROLE_REPORT_READER_TEST],
            cwd=root,
            check=False,
            capture_output=True,
        )
        rendered = (report_reader.stdout + report_reader.stderr).decode("utf-8")
        self.assertEqual(report_reader.returncode, 1, rendered)
        self.assertIn(
            "FAIL: test_no_post_rule_report_omits_a_goal_tuple_label", rendered
        )
        self.assertIn(
            "docs/impl-guides/d2-fixtures/role-valid-impl-report-20990101-0000.md",
            rendered,
        )
        self.assertIn("Start profile", rendered)
        self.assertIn("FAILED (failures=1)", rendered)
        self.assertEqual(self.git(root, "write-tree").stdout.strip(), staged_tree)
