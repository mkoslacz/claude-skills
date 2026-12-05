"""v166 `CR-03`: every test selection a wave makes goes through `gate_depth.test_reach`.

The class is a function that selects tests for a writer, a wave close or a
staged gate and calls no `test_reach`: it decides from its own list, and a
module its change reaches outside that list is found a wave late (R1).
"""

from __future__ import annotations

import ast
import subprocess
import unittest
from pathlib import Path

from tools import gate_depth

ROOT = Path(__file__).resolve().parents[1]
#: Each selecting function, by the file that defines it.
SELECTORS = {
    "tools/wave_driver.py": ("writer_test_scope", "close_round_plan"),
    "tools/lifecycle_gate_dispatch.py": ("targeted_gate",),
}
#: R1: the v165 IMPL-4 commit whose change reddened `tests.test_delivery_flow_e2e`
#: outside its writer's modules, found only a wave later.
R1_COMMIT = "85604780"
CLASS_HISTORY_SEEDS = (
    {
        "commit": "28a3f298516986cce3fdd454847f4a46dfc0dc46",
        "paths": ("tools/wave_driver.py", "tools/lifecycle_gate_dispatch.py"),
        "sites": (
            "tools/wave_driver.py:994",
            "tools/wave_driver.py:6736",
            "tools/lifecycle_gate_dispatch.py:1838",
        ),
    },
    {
        "commit": "9c90028983151bfe82bc9425d0b3796473add058",
        "paths": ("tools/wave_driver.py", "tools/lifecycle_gate_dispatch.py"),
        "sites": (
            "tools/wave_driver.py:994",
            "tools/wave_driver.py:6833",
            "tools/lifecycle_gate_dispatch.py:1838",
        ),
    },
)


def class_history_sites(root: Path) -> list[str]:
    """Each selecting function that calls no `test_reach`, as `path:line`."""

    return [
        f"{relative}:{function.lineno}"
        for relative, names in SELECTORS.items()
        for function in ast.parse((root / relative).read_text(encoding="utf-8")).body
        if isinstance(function, ast.FunctionDef)
        and function.name in names
        and "test_reach"
        not in {
            getattr(call.func, "attr", getattr(call.func, "id", ""))
            for call in ast.walk(function)
            if isinstance(call, ast.Call)
        }
    ]


class ReachCensusTests(unittest.TestCase):
    def test_every_selector_selects_through_test_reach(self) -> None:
        self.assertEqual([], class_history_sites(ROOT))

    def test_r1_s_own_change_reaches_the_module_it_reddened(self) -> None:
        changed = subprocess.run(
            ["git", "diff", "--name-only", f"{R1_COMMIT}^", R1_COMMIT],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
        ).stdout.split()
        self.assertIn(
            "tests.test_delivery_flow_e2e",
            gate_depth.test_reach(ROOT, changed)["default"],
        )


if __name__ == "__main__":  # pragma: no cover - direct invocation
    unittest.main()
