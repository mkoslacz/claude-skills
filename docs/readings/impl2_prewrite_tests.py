"""IMPL-2's "Pre-write validation tests unchanged" reading, as adjudicated by IV-01.

Run from the repository root: python3 docs/readings/impl2_prewrite_tests.py

It compares the `test_*` functions of `tests/test_observation_targets.py` at
`95affcb3` with the working tree, byte for byte, except the one committed-row
test the card's own step 3 changes (`test_exact_retry_does_not_bless_a_committed_row_with_missing_targets`)
and one statement: `test_four_kinds_at_once_are_refused_with_one_route`'s
fourth body statement (index 3), the committed-route assertion step 3 removes.
Every other statement of that test is byte-compared, and the fourth must be
`self.assertIsNone(...)` over `committed=True`. Prints the count of compared
tests and the conjunction: `15 True` at target.
"""

import ast
import pathlib
import subprocess

BASE = "95affcb335c2f8d7f4368f59a34c80d0fa3d25e2"
PATH = "tests/test_observation_targets.py"
EXCLUDED = "test_exact_retry_does_not_bless_a_committed_row_with_missing_targets"
MASKED = "test_four_kinds_at_once_are_refused_with_one_route"
MASKED_INDEX = 3


def segments(source: str) -> dict[str, list[str]]:
    """Each test's body statements as source text, keyed by test name."""
    return {
        node.name: [ast.get_source_segment(source, stmt) or "" for stmt in node.body]
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.FunctionDef)
        and node.name.startswith("test_")
        and node.name != EXCLUDED
    }


def unchanged(name: str, before: list[str], after: list[str] | None) -> bool:
    if after is None:
        return False
    if name != MASKED:
        return before == after
    if len(before) != len(after) or len(after) <= MASKED_INDEX:
        return False
    kept = [i for i in range(len(before)) if i != MASKED_INDEX]
    committed = after[MASKED_INDEX]
    return (
        all(before[i] == after[i] for i in kept)
        and committed.startswith("self.assertIsNone(")
        and "committed=True" in committed
    )


base = segments(
    subprocess.run(
        ["git", "show", f"{BASE}:{PATH}"], capture_output=True, text=True, check=True
    ).stdout
)
head = segments(pathlib.Path(PATH).read_text())
print(len(base), all(unchanged(k, v, head.get(k)) for k, v in base.items()))
