"""Pin every quality fallback state to explicit, non-misleading advice."""

from __future__ import annotations

import re
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
REFERENCE = REPOSITORY_ROOT / "references" / "quality-feedback-loop.md"
STATE = re.compile(r"^(?P<number>\d+)\. \*\*(?P<condition>.+)\*\* → (?P<advice>.+)$")
PINNED_CLASSIFICATION = (
    'A CI-only suite is a local-environment limit, never a "no test infrastructure" '
    "finding."
)


class QualityFeedbackLoopContractTests(unittest.TestCase):
    """Keep the hierarchy exhaustive without pinning its future state count."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = REFERENCE.read_text(encoding="utf-8")
        cls.fallback = cls.text.split("## Fallback Hierarchy", 1)[1].split(
            "### No Tests Exist", 1
        )[0]
        cls.numbered_lines = [
            line for line in cls.fallback.splitlines() if re.match(r"^\d+\. ", line)
        ]
        cls.states = [STATE.fullmatch(line) for line in cls.numbered_lines]

    def test_every_enumerated_fallback_state_carries_advice(self) -> None:
        self.assertTrue(self.numbered_lines)
        self.assertTrue(all(self.states), self.numbered_lines)
        numbers = [int(state.group("number")) for state in self.states if state]
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))
        for state in self.states:
            assert state is not None
            with self.subTest(condition=state.group("condition")):
                self.assertTrue(state.group("advice").strip())

    def test_the_fallback_hierarchy_has_a_ci_only_branch(self) -> None:
        ci_only = [
            state
            for state in self.states
            if state is not None and "CI-only" in state.group("condition")
        ]
        self.assertEqual(len(ci_only), 1)
        advice = ci_only[0].group("advice").lower()
        for required in ("workflow", "job", "local", "no local test signal"):
            with self.subTest(required=required):
                self.assertIn(required, advice)
        self.assertEqual(self.text.count(PINNED_CLASSIFICATION), 1)

    def test_zero_tests_remains_a_critical_infrastructure_gap(self) -> None:
        no_tests = self.text.split("### No Tests Exist", 1)[1].split(
            "## Execution Ladder", 1
        )[0]
        self.assertIn("zero tests", no_tests)
        self.assertIn("critical gap", no_tests)
        self.assertIn(
            '❌ critical finding in Area 4 (Tests) — "no test infrastructure"', no_tests
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
