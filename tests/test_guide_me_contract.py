"""Executable contract fixtures for the operator-facing guide-me walkthrough."""

from __future__ import annotations

import re
import unittest
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "guide-me" / "SKILL.md").read_text(encoding="utf-8")


@dataclass(frozen=True)
class Option:
    code: str
    label: str
    recommended: bool = False


@dataclass(frozen=True)
class Decision:
    reason: str
    recommendation: str | None
    options: tuple[Option, ...]


def parse_reply(reply: str, decisions: tuple[Decision, ...]) -> Option | None:
    """Resolve only one exact displayed code; ambiguity selects nothing."""
    codes = [option.code for decision in decisions for option in decision.options]
    folded = [code.casefold() for code in codes]
    if len(codes) != len(set(codes)) or len(folded) != len(set(folded)):
        return None
    if reply.strip() != reply or not re.fullmatch(r"D[1-9][0-9]*-[A-Z]", reply):
        return None
    if sum(reply == code for code in codes) != 1:
        return None
    return next(
        option
        for decision in decisions
        for option in decision.options
        if option.code == reply
    )


def accepts_bulk(decisions: tuple[Decision, ...]) -> bool:
    """Bulk selection is available only for wholly recommendable choices."""
    blocked = {"evidence missing", "authority", "irreversible act"}
    return bool(decisions) and all(
        decision.recommendation is not None
        and decision.reason not in blocked
        and any(
            option.code == decision.recommendation and option.recommended
            for option in decision.options
        )
        for decision in decisions
    )


def step_four_slice(text: str) -> str:
    """The exact Step-4 slice the finding's own reader counts fields inside."""
    return text.split("## Step 4 — emit the walkthrough", 1)[1].split(
        "## What this skill never does", 1
    )[0]


def has_step_four_recommendation(text: str) -> bool:
    """Both recommendation fields must live inside the Step-4 slice itself."""
    section = step_four_slice(text)
    return (
        section.count("Recommendation:") >= 1
        and section.count("Recommendation reason:") >= 1
    )


def has_answer_surface(text: str) -> bool:
    return all(
        marker in text
        for marker in (
            "Question:",
            "Evidence:",
            "Why not decided here:",
            "Affects:",
            "Recommendation:",
            "Recommendation reason:",
            "ELI5:",
            "Code:",
            "| Code | Option |",
        )
    )


class GuideMeContractTests(unittest.TestCase):
    def test_answer_surface_preserves_precise_fields_and_adds_compact_fields(
        self,
    ) -> None:
        for field in (
            "Question:",
            "Evidence:",
            "Why not decided here:",
            "Affects:",
            "Asked by:",
            "Recommendation:",
            "Recommendation reason:",
            "ELI5:",
            "| Code | Option | What happens | What it costs or forecloses |",
        ):
            with self.subTest(field=field):
                self.assertIn(field, SKILL)

    def test_renderer_contract_requires_eli5_and_recommendation_reason(self) -> None:
        decision_block = step_four_slice(SKILL)
        template = decision_block.split("```text", 1)[1].split("```", 1)[0]
        self.assertIn("Recommendation:", template)
        self.assertIn("Recommendation reason:", template)
        self.assertIn("ELI5:", template)
        self.assertIn("best evidenced cost/benefit", template)
        self.assertIn("Code:", template)

        for removed in (
            "Recommendation:",
            "Recommendation reason:",
            "ELI5:",
            "Code:",
        ):
            mutated = template.replace(removed, "", 1)
            self.assertFalse(
                has_answer_surface(mutated), f"mutation must redden: {removed}"
            )

    def test_recommendation_fields_are_pinned_inside_the_step_four_slice(self) -> None:
        section = step_four_slice(SKILL)
        self.assertGreaterEqual(section.count("Recommendation:"), 1)
        self.assertGreaterEqual(section.count("Recommendation reason:"), 1)
        self.assertTrue(has_step_four_recommendation(SKILL))

        lines = [
            line
            for line in section.splitlines()
            if "Recommendation:" in line or "Recommendation reason:" in line
        ]
        self.assertTrue(lines)
        relocated = SKILL
        for line in lines:
            relocated = relocated.replace(line + "\n", "", 1)
        relocated = relocated.replace(
            "## Edge cases", "## Edge cases\n\n" + "\n".join(lines) + "\n", 1
        )
        self.assertIn("Recommendation:", relocated)
        self.assertIn("Recommendation reason:", relocated)
        self.assertFalse(has_step_four_recommendation(relocated))

    def test_single_exact_code_resolves_one_option_and_rejects_ambiguity(self) -> None:
        decisions = (
            Decision(
                "product choice",
                "D1-A",
                (Option("D1-A", "keep", True), Option("D1-B", "change")),
            ),
            Decision(
                "product choice",
                "D2-A",
                (Option("D2-A", "keep", True), Option("D2-B", "change")),
            ),
        )
        selected = parse_reply("D1-A", decisions)
        self.assertIsNotNone(selected)
        assert selected is not None
        self.assertEqual("keep", selected.label)
        for reply in ("D1", "d1-a", "D1-A D2-A", "choose D1-A", "", "D9-Z"):
            with self.subTest(reply=reply):
                self.assertIsNone(parse_reply(reply, decisions))
        duplicate = (
            Decision(
                "product choice", "D1-A", (Option("D1-A", "one"), Option("D1-A", "two"))
            ),
        )
        self.assertIsNone(parse_reply("D1-A", duplicate))
        collision = (
            Decision(
                "product choice", "D1-A", (Option("D1-A", "one"), Option("d1-a", "two"))
            ),
        )
        self.assertIsNone(parse_reply("D1-A", collision))

    def test_all_recommended_is_only_available_for_wholly_recommendable_fixtures(
        self,
    ) -> None:
        good = (
            Decision(
                "product choice",
                "D1-A",
                (Option("D1-A", "best", True), Option("D1-B", "other")),
            ),
            Decision(
                "product choice",
                "D2-B",
                (Option("D2-A", "other"), Option("D2-B", "best", True)),
            ),
        )
        self.assertTrue(accepts_bulk(good))
        for reason in ("evidence missing", "authority", "irreversible act"):
            with self.subTest(reason=reason):
                self.assertFalse(
                    accepts_bulk(
                        (Decision(reason, "D1-A", (Option("D1-A", "best", True),)),)
                    )
                )
        foreclosed = (
            Decision("product choice", None, (Option("D1-A", "foreclosed", True),)),
        )
        self.assertFalse(accepts_bulk(foreclosed))
        self.assertFalse(accepts_bulk(good + foreclosed))
        self.assertIn("all-recommended", SKILL)

    def test_codes_are_walkthrough_unique_and_bulk_token_is_literal(self) -> None:
        self.assertRegex(SKILL, r"D\{n\}-\{letter\}")
        self.assertIn("case-sensitive displayed code", SKILL)
        self.assertIn("literal token", SKILL)
        self.assertIn("mixed walkthrough removes the bulk route", SKILL)


if __name__ == "__main__":
    unittest.main()
