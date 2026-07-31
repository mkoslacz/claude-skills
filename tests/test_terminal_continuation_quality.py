"""Focused executable-quality tests for the public terminal continuation path."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_terminal_continuation_router import ROUTER, facts


REPO_ROOT = Path(__file__).resolve().parents[1]
WRITER = REPO_ROOT / "brain-memory" / "tools" / "record-terminal-continuation.py"
QUALITY_CHECKER = (
    REPO_ROOT / "design-prototype" / "tools" / "quality" / "check-python-coverage.py"
)
QUALITY_SPEC = importlib.util.spec_from_file_location(
    "terminal_quality_checker", QUALITY_CHECKER
)
assert QUALITY_SPEC is not None and QUALITY_SPEC.loader is not None
QUALITY = importlib.util.module_from_spec(QUALITY_SPEC)
sys.modules[QUALITY_SPEC.name] = QUALITY
QUALITY_SPEC.loader.exec_module(QUALITY)


class TerminalContinuationExecutableQualityTests(unittest.TestCase):
    """Exercise importable routing plus the append-only writer executable."""

    maxDiff = None

    def make_vault(self, root: Path) -> tuple[Path, dict[str, str]]:
        vault = (root / "vault").resolve()
        ai = vault / "AI"
        ai.mkdir(parents=True)
        (ai / "__manifest.md").write_text("# fixture vault\n", encoding="utf-8")
        config_home = root / "xdg"
        config = config_home / "brain-memory" / "config.json"
        config.parent.mkdir(parents=True)
        config.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "vault_root": str(vault),
                    "installed_agents": ["codex"],
                    "mcp_configured": False,
                }
            ),
            encoding="utf-8",
        )
        environment = os.environ.copy()
        environment["XDG_CONFIG_HOME"] = str(config_home)
        environment["PYTHONPYCACHEPREFIX"] = (
            "/private/tmp/terminal-continuation-quality-pycache"
        )
        return vault, environment

    def run_writer(
        self, request: Path, environment: dict[str, str]
    ) -> tuple[subprocess.CompletedProcess[str], dict[str, object]]:
        completed = subprocess.run(
            [sys.executable, str(WRITER), "--request", str(request)],
            capture_output=True,
            check=False,
            cwd=REPO_ROOT,
            env=environment,
            text=True,
            timeout=30,
        )
        self.assertEqual("", completed.stderr, completed.stderr)
        self.assertEqual(1, len(completed.stdout.splitlines()), completed.stdout)
        return completed, json.loads(completed.stdout)

    def test_importable_router_prepares_stable_writer_input(self) -> None:
        prepared = ROUTER.prepare_terminal_continuation(facts())

        self.assertEqual(2, prepared["contract"])
        self.assertTrue(str(prepared["continuation_id"]).startswith("tc_"))
        self.assertEqual(
            prepared["handoff_digest"], ROUTER.handoff_digest(prepared["handoff"])
        )
        self.assertEqual("unobserved", prepared["handoff_delivery"])
        self.assertEqual("pending", prepared["memory_write"])

    def test_passing_router_matrix_keeps_stdout_empty(self) -> None:
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "unittest",
                "tests.test_terminal_continuation_router.TerminalContinuationRouterTests.test_priority_matrix_selects_one_primary_and_proactive_branch",
            ],
            capture_output=True,
            check=False,
            cwd=REPO_ROOT,
            text=True,
            timeout=30,
        )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stdout)
        self.assertIn("Ran 1 test", completed.stderr)
        self.assertIn("OK", completed.stderr)

    def test_writer_success_and_rejection_preserve_the_atomic_append_only_boundary(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, environment = self.make_vault(root)
            request = root / "prepared.json"
            request.write_text(
                json.dumps(ROUTER.prepare_terminal_continuation(facts())),
                encoding="utf-8",
            )

            created, created_body = self.run_writer(request, environment)
            self.assertEqual(0, created.returncode, created.stdout)
            self.assertEqual(True, created_body["created"])
            self.assertEqual("available", created_body["memory_write"])
            self.assertEqual("host_required", created_body["handoff_delivery"])
            continuations = vault / "AI" / "Continuations"
            records = list(continuations.glob("*tc_*.md"))
            self.assertEqual(1, len(records))
            self.assertFalse(
                any(path.name.startswith(".") for path in continuations.iterdir())
            )
            original = records[0].read_bytes()

            invalid = root / "invalid.json"
            invalid.write_text('{"handoff":"not a prepared request"}', encoding="utf-8")
            rejected, rejected_body = self.run_writer(invalid, environment)
            self.assertNotEqual(0, rejected.returncode)
            self.assertEqual("REQUEST_INVALID", rejected_body["code"])
            self.assertEqual(original, records[0].read_bytes())
            self.assertEqual(1, len(list(continuations.glob("*tc_*.md"))))

    def test_terminal_coverage_ratchet_rejects_removed_tests_and_uncovered_source(
        self,
    ) -> None:
        baseline = {
            "schema": "design-prototype/executable-quality-baseline/v1",
            "terminal_python": {
                "minimum_tests": 2,
                "required_files": {
                    "brain-memory/tools/terminal_continuation.py": {
                        "branches": 50,
                        "lines": 50,
                    }
                },
            },
        }
        coverage = {
            "files": {
                "brain-memory/tools/terminal_continuation.py": {
                    "summary": {
                        "covered_branches": 3,
                        "covered_lines": 5,
                        "num_branches": 4,
                        "num_statements": 8,
                    }
                }
            }
        }
        result = QUALITY.assert_python_coverage(
            coverage, "Ran 2 tests in 0.001s", baseline
        )
        self.assertEqual(2, result["tests"])
        with self.assertRaisesRegex(
            QUALITY.ExecutableQualityError, "TEST_COUNT_REGRESSION"
        ):
            QUALITY.assert_python_coverage(coverage, "Ran 1 test in 0.001s", baseline)
        with self.assertRaisesRegex(
            QUALITY.ExecutableQualityError, "COVERAGE_REGRESSION"
        ):
            QUALITY.assert_python_coverage(
                {
                    "files": {
                        "brain-memory/tools/terminal_continuation.py": {
                            "summary": {
                                "covered_branches": 1,
                                "covered_lines": 5,
                                "num_branches": 4,
                                "num_statements": 8,
                            }
                        }
                    }
                },
                "Ran 2 tests in 0.001s",
                baseline,
            )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
