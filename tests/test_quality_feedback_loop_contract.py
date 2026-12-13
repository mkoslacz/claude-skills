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

    def test_review_areas_keep_their_operative_requirements(self) -> None:
        text = (REFERENCE.parent / "review-areas.md").read_text(encoding="utf-8")
        headings = list(re.finditer(r"^### (\d+)\. .+$", text, re.MULTILINE))
        self.assertEqual(list(range(1, 25)), [int(h[1]) for h in headings])
        areas = {
            int(heading[1]): " ".join(
                text[
                    heading.end() : headings[index + 1].start()
                    if index + 1 < len(headings)
                    else len(text)
                ].split()
            )
            for index, heading in enumerate(headings)
        }
        requirements = {
            17: (
                "Tier 1 (every project — absence = high finding)",
                "`area-17-local-toolkit-medium`",
                "For local/internal script toolkits, missing lint or format automation rates medium",
                "unless it actively masks correctness or data-integrity failures",
            ),
            18: (
                "`cross-file-contradiction-matrix`",
                "Compare SKILL.md, runbooks, templates, reviewer briefs and external overrides",
                "Exercise behavior with an absent reference, unavailable vault and unavailable MCP independently",
                "Test framing and confirmation bias",
            ),
            20: (
                "`routing-collision-check`",
                "decision table for every pair of declared routes",
                "verify that the explicit tie-breaker selects the intended route",
                "A missing tie-breaker is a gap even when both routes have evals",
                "Apply Area 21's `independent-auditor-check`",
                "when scripts miss semantic, framing or visual failures",
                "high-stakes, multi-step or executive/rendered AI work",
            ),
            21: (
                "`independent-auditor-check`",
                "require zero parent history and direct inspection of the final artifact",
                "Give the blind reader only the raw brief, the task question without an answer key and the final rendition",
                "Require adversarial `attack_questions` beyond the author's evidence",
                "FAIL blocks delivery",
                "hard limit of two to three rounds",
                "Exempt simple deterministic one-shot tasks",
            ),
            23: (
                "`route-eval-coverage-matrix`",
                "Link each declared route to a runnable eval",
                "separately from manual prompt packs, which cannot establish automated coverage",
                "Audit grader falsifiability, drift from runbooks and duplication of deterministic validators",
            ),
        }
        for area, obligations in requirements.items():
            for obligation in obligations:
                with self.subTest(area=area, obligation=obligation):
                    self.assertIn(obligation, areas[area])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
