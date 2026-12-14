from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLASS_HISTORY_SEEDS = (
    {
        "commit": "765123eb433131f82e6c7a056a7bc6ee83631eb4",
        "paths": ("references/critical-paths.md", "references/full-measurements.md"),
        "sites": (
            "references/critical-paths.md:142",
            "references/full-measurements.md:264",
        ),
    },
)

# Joined at run time so this module never holds the text the sweep greps for,
# and no compiler folds the two parts back into one constant.
RUN_WRAPPER = "".join(("host_gate_lock.py", " run --"))
HEAVY_CLASS = "heavy"
HEAVY_FLAG = f"--lock-class {HEAVY_CLASS}"
# The wrapper's own options, each taking one value: they mirror `runner.add_argument`
# in `tools/host_gate_lock.py` `main`. Anything after the `--` separator is the gate's argv.
WRAPPER_OPTIONS = ("--wait-seconds", "--purpose", "--lock-class")
# Never walked: the scratch work root, harness worktrees and the lifecycle corpus
# (the sweep's own `:!docs` pathspec).
PRUNED = ("docs", ".git", ".plumbrule/tmp.noindex", ".claude/worktrees")


def wrapper_lock_class(line: str) -> str | None:
    """The `--lock-class` value the wrapper's `run` parser reads on a line holding RUN_WRAPPER."""
    # Start at the trailing ` --` of the needle so a flag glued to `run` is read too.
    tokens = [
        token.strip("`")
        for token in line[line.index(RUN_WRAPPER) + len(RUN_WRAPPER) - 2 :].split()
    ]
    lock_class = None
    position = 0
    while position < len(tokens):
        option, equals, value = tokens[position].partition("=")
        if option not in WRAPPER_OPTIONS:
            break
        position += 1
        if not equals:
            if position == len(tokens):
                break
            value = tokens[position].strip("`")
            position += 1
        if option == "--lock-class":
            lock_class = value
    return lock_class


def class_history_sites(root: Path) -> list[str]:
    sites: list[str] = []
    for directory, subdirectories, files in os.walk(root):
        here = Path(directory)
        subdirectories[:] = sorted(
            name
            for name in subdirectories
            if (here / name).relative_to(root).as_posix() not in PRUNED
            and name not in {"__pycache__", "node_modules"}
        )
        for name in sorted(files):
            path = here / name
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeDecodeError):
                continue
            relative = path.relative_to(root).as_posix()
            sites.extend(
                f"{relative}:{number}"
                for number, line in enumerate(lines, start=1)
                if RUN_WRAPPER in line and wrapper_lock_class(line) != HEAVY_CLASS
            )
    return sorted(sites)


class HostGateRouteCensusTests(unittest.TestCase):
    def test_sweep_finds_no_unwrapped_whole_tree_route(self) -> None:
        self.assertEqual([], class_history_sites(ROOT))

    def test_census_reports_its_historical_sites(self) -> None:
        for seed in CLASS_HISTORY_SEEDS:
            with (
                self.subTest(commit=seed["commit"]),
                tempfile.TemporaryDirectory() as temporary,
            ):
                root = Path(temporary)
                for path in seed["paths"]:
                    historical = subprocess.run(
                        ["git", "show", f"{seed['commit']}:{path}"],
                        cwd=ROOT,
                        capture_output=True,
                        check=True,
                    ).stdout
                    target = root / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(historical)
                self.assertEqual(list(seed["sites"]), class_history_sites(root))

    def test_only_the_line_without_the_heavy_class_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "references").mkdir()
            (root / "docs").mkdir()
            (root / "references" / "route.md").write_text(
                f"intro\n`{RUN_WRAPPER} ./check.sh`\n"
                f"`{RUN_WRAPPER[:-2]}{HEAVY_FLAG} -- ./check.sh`\n",
                encoding="utf-8",
            )
            (root / "docs" / "history.md").write_text(
                f"`{RUN_WRAPPER} ./check.sh`\n", encoding="utf-8"
            )
            (root / "references" / "blob.bin").write_bytes(b"\xff\xfe\x00" + b"\n")
            self.assertEqual(["references/route.md:2"], class_history_sites(root))

    def test_the_wrapper_flags_alone_decide_the_class(self) -> None:
        cases = (
            ("--lock-class heavy -- ./x", False),
            ("--lock-class=heavy -- ./x", False),
            ("--wait-seconds 5 --lock-class heavy -- ./x", False),
            ("--lock-class heavy --` and prose", False),
            ("--lock-class heavy ./x", False),
            ("-- ./x", True),
            ("-- ./x --lock-class heavy", True),
            ("--lock-class light -- ./x", True),
            ("--wait-seconds 5 ./x --lock-class heavy", True),
        )
        for after_run, reported in cases:
            with (
                self.subTest(after_run=after_run),
                tempfile.TemporaryDirectory() as temporary,
            ):
                root = Path(temporary)
                (root / "references").mkdir()
                (root / "references" / "route.md").write_text(
                    f"`python3 tools/{RUN_WRAPPER[:-2]}{after_run}\n", encoding="utf-8"
                )
                expected = ["references/route.md:1"] if reported else []
                self.assertEqual(expected, class_history_sites(root))


if __name__ == "__main__":
    unittest.main()
