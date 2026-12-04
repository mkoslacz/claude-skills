from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.class_history import ClassHistorySeed, discover, seed_failures


def _git_environment() -> dict[str, str]:
    return {
        key: value
        for key, value in os.environ.items()
        if key != "GIT_CONFIG_COUNT"
        and re.fullmatch(r"GIT_CONFIG_(?:KEY|VALUE)_\d+", key) is None
    }


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "git",
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=root,
        check=True,
        capture_output=True,
        env=_git_environment(),
        text=True,
    )


def _repository(
    root: Path,
    census_source: str,
    history_source: str = "a.py:1\n",
    package_source: str = "",
) -> str:
    tests = root / "tests"
    tests.mkdir()
    (tests / "__init__.py").write_text(package_source, encoding="utf-8")
    (tests / "test_census.py").write_text(census_source, encoding="utf-8")
    (root / "history.txt").write_text(history_source, encoding="utf-8")
    _git(root, "init", "--quiet")
    _git(root, "add", "tests", "history.txt")
    _git(
        root,
        "-c",
        "user.name=Class History Test",
        "-c",
        "user.email=class-history@example.test",
        "commit",
        "--quiet",
        "-m",
        "seed",
    )
    return _git(root, "rev-parse", "HEAD").stdout.strip()


def _seed(commit: str, sites: tuple[str, ...]) -> ClassHistorySeed:
    return {"commit": commit, "paths": ("history.txt",), "sites": sites}


class ClassHistoryTests(unittest.TestCase):
    def test_every_discovered_seed_reports_its_own_historical_site(self) -> None:
        root = Path(__file__).resolve().parents[1]
        seeds = discover(root)
        failures = [
            failure
            for module, rows in seeds.items()
            for seed in rows
            for failure in seed_failures(root, module, seed)
        ]
        self.assertIn("tests.test_admission_parity_census", seeds)
        self.assertEqual([], failures)

    def test_expected_sites_pass_and_missing_sites_are_named(self) -> None:
        source = "def class_history_sites(root):\n    return ['a.py:1']\n"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            commit = _repository(root, source)
            (root / "history.txt").write_text("changed\n", encoding="utf-8")
            self.assertEqual(
                [],
                seed_failures(root, "tests.test_census", _seed(commit, ("a.py:1",))),
            )
            self.assertEqual(
                [f"tests.test_census seed {commit}: missing site a.py:2"],
                seed_failures(root, "tests.test_census", _seed(commit, ("a.py:2",))),
            )

    def test_a_raising_census_is_named_as_an_error(self) -> None:
        source = (
            "def class_history_sites(root):\n    raise RuntimeError('census broke')\n"
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            commit = _repository(root, source)
            failures = seed_failures(
                root, "tests.test_census", _seed(commit, ("a.py:1",))
            )
        self.assertEqual(
            [
                f"tests.test_census seed {commit}: census raised RuntimeError: census broke"
            ],
            failures,
        )
        self.assertNotIn("a.py:1", failures[0])

    def test_a_missing_commit_is_refused_by_seed_name(self) -> None:
        source = "def class_history_sites(root):\n    return ['a.py:1']\n"
        missing = "0" * 40
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _repository(root, source)
            failure = seed_failures(
                root, "tests.test_census", _seed(missing, ("a.py:1",))
            )
        self.assertEqual(
            [
                f"tests.test_census seed {missing}: commit is absent from this repository"
            ],
            failure,
        )

    def test_discover_reads_literal_seeds_without_importing_the_module(self) -> None:
        seed_source = (
            "CLASS_HISTORY_SEEDS = ({'commit': '"
            + "1" * 40
            + "', 'paths': ('history.txt',), 'sites': ('a.py:1',)},)\n"
            "raise RuntimeError('module must not be imported')\n"
        )
        with tempfile.TemporaryDirectory() as temporary:
            tests = Path(temporary) / "tests"
            tests.mkdir()
            (tests / "test_census.py").write_text(seed_source, encoding="utf-8")
            seeds = discover(Path(temporary))
        self.assertEqual(1, len(seeds["tests.test_census"]))

    def test_malformed_seed_is_refused_with_its_module_and_row(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            tests = Path(temporary) / "tests"
            tests.mkdir()
            (tests / "test_census.py").write_text(
                "CLASS_HISTORY_SEEDS = ({'commit': 'short'},)\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(
                ValueError, r"tests\.test_census: CLASS_HISTORY_SEEDS 1:"
            ):
                discover(Path(temporary))

    def test_child_drops_git_overrides_and_uses_its_tests_initializer(self) -> None:
        source = (
            "import os\n"
            "def class_history_sites(root):\n"
            "    keys = [key for key in os.environ if key.startswith('GIT_CONFIG_')]\n"
            "    if keys:\n"
            "        return ['git-config-leaked']\n"
            "    return [os.environ.get('PLUMBRULE_TEST_ARTIFACT_LAYOUT', 'missing')]\n"
        )
        initializer = (
            "import os\n"
            "os.environ['PLUMBRULE_TEST_ARTIFACT_LAYOUT'] = 'overlay-selected'\n"
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            commit = _repository(root, source, package_source=initializer)
            with patch.dict(
                os.environ,
                {
                    "GIT_CONFIG_COUNT": "1",
                    "GIT_CONFIG_KEY_0": "class-history.test",
                    "GIT_CONFIG_VALUE_0": "inherited",
                    "PLUMBRULE_TEST_ARTIFACT_LAYOUT": "new",
                },
            ):
                self.assertEqual(
                    [],
                    seed_failures(
                        root,
                        "tests.test_census",
                        _seed(commit, ("overlay-selected",)),
                    ),
                )


if __name__ == "__main__":
    unittest.main()
