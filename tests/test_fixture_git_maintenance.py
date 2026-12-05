from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAINTENANCE_KEY = ".".join(("maintenance", "auto"))
CLASS_HISTORY_SEEDS = (
    {
        "commit": "9c90028983151bfe82bc9425d0b3796473add058",
        "paths": ("tests/__init__.py",),
        "sites": (
            "tests/test_report_content_contract.py",
            "tests/test_fixture_git_maintenance.py",
        ),
    },
)
CLASS_HISTORY_SCRIPT = (
    "import ast,sys,subprocess as S,tempfile,pathlib as P;"
    "sys.path.insert(0,'.');import tests;d=tempfile.mkdtemp();"
    "S.run(['git','init','-q',d],check=True);"
    "maintenance_key='maintenance'+'.auto';"
    "on=S.run(['git','-C',d,'config','--get',maintenance_key],"
    "capture_output=True,text=True).stdout.strip() not in ('false','0');"
    "[print(p.as_posix()) for p in sorted(P.Path('tests').glob('*.py')) "
    "if on for c in [{n.value for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) "
    "if isinstance(n,ast.Constant) and isinstance(n.value,str)}] "
    "if 'init' in c and 'commit' in c "
    "and not any(maintenance_key in x for x in c)]"
)


def clean_git_environment() -> dict[str, str]:
    environment = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("GIT_CONFIG_") and key != "PLUMBRULE_TEST_ARTIFACT_LAYOUT"
    }
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    return environment


def class_history_sites(root: Path = ROOT) -> list[str]:
    environment = clean_git_environment()
    with tempfile.TemporaryDirectory() as settings:
        global_config = Path(settings) / "gitconfig"
        global_config.touch()
        environment["GIT_CONFIG_GLOBAL"] = str(global_config)
        environment["GIT_CONFIG_NOSYSTEM"] = "1"
        result = subprocess.run(
            [sys.executable, "-c", CLASS_HISTORY_SCRIPT],
            cwd=root,
            env=environment,
            capture_output=True,
            check=True,
            text=True,
        )
    return result.stdout.splitlines()


class FixtureGitMaintenanceTests(unittest.TestCase):
    def test_imported_tests_disables_maintenance_for_new_repositories(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["git", "init", "-q", directory], check=True)
            result = subprocess.run(
                ["git", "-C", directory, "config", "--get", MAINTENANCE_KEY],
                capture_output=True,
                check=True,
                text=True,
            )
        self.assertEqual("false", result.stdout.strip())

    def test_inherited_config_pair_survives_and_count_increments(self) -> None:
        environment = clean_git_environment()
        environment.update(
            {
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "custom.setting",
                "GIT_CONFIG_VALUE_0": "inherited",
            }
        )
        code = (
            "import os,sys;sys.path.insert(0,sys.argv[1]);import tests;"
            "print(os.environ['GIT_CONFIG_COUNT']);"
            "print(os.environ['GIT_CONFIG_KEY_0']);"
            "print(os.environ['GIT_CONFIG_VALUE_0']);"
            "print(os.environ['GIT_CONFIG_KEY_1']==('maintenance'+'.auto'));"
            "print(os.environ['GIT_CONFIG_VALUE_1'])"
        )
        result = subprocess.run(
            [sys.executable, "-c", code, str(ROOT)],
            capture_output=True,
            check=True,
            env=environment,
            text=True,
        )
        expected = "\n".join(("2", "custom.setting", "inherited", "True", "false"))
        self.assertEqual(expected, result.stdout.strip())

    def test_class_history_sweep_is_empty_at_this_commit(self) -> None:
        self.assertEqual([], class_history_sites())

    def test_class_history_seed_detects_historical_sites(self) -> None:
        for seed in CLASS_HISTORY_SEEDS:
            with self.subTest(paths=seed["paths"]):
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    package = root / "tests"
                    package.mkdir()
                    for source in (ROOT / "tests").glob("*.py"):
                        (package / source.name).write_bytes(source.read_bytes())
                    for path in seed["paths"]:
                        historical = subprocess.run(
                            ["git", "show", f"{seed['commit']}:{path}"],
                            capture_output=True,
                            check=True,
                            cwd=ROOT,
                        ).stdout
                        (root / path).write_bytes(historical)
                    (package / "artifact_layout.py").write_text(
                        "def install_selected_layout():\n    return 'legacy'\n",
                        encoding="utf-8",
                    )
                    found = set(class_history_sites(root))
                self.assertTrue(set(seed["sites"]).issubset(found), sorted(found))


if __name__ == "__main__":
    unittest.main()
