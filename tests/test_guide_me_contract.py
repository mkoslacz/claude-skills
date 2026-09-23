"""Executable contract fixtures for the operator-facing guide-me walkthrough."""

from __future__ import annotations

import re
import unittest
from dataclasses import dataclass
from pathlib import Path

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject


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


def parse_answer_lines(
    reply: str, decisions: tuple[Decision, ...]
) -> tuple[dict[str, Option], list[str]]:
    """Fixture model of per-decision consent; prose is retained, never consent."""
    chosen: dict[str, Option] = {}
    conflicted: set[str] = set()
    questions: list[str] = []
    for line in reply.splitlines():
        match = re.fullmatch(r"(D[1-9][0-9]*-[A-Z])(?:\s+(.*))?", line.strip())
        if match is None:
            questions.append(line)
            continue
        code, remainder = match.groups()
        decision = code.split("-")[0]
        option = parse_reply(code, decisions)
        if (
            option is None
            or decision in chosen
            or re.search(r"\bD[1-9][0-9]*-[A-Z]\b", remainder or "")
        ):
            conflicted.add(decision)
        else:
            chosen[decision] = option
        if remainder:
            questions.append(remainder)
    return {
        key: value for key, value in chosen.items() if key not in conflicted
    }, questions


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


BULK_EXCLUSIONS = (
    "foreclosed decision",
    "authority decision",
    "irreversible act",
    "evidence-missing decision",
    "equally-supported product choice",
    "mixed walkthrough",
)


def normalized(text: str) -> str:
    """Soft wraps are not semantics; compare on one collapsed line."""
    return " ".join(text.split())


def bulk_paragraph(text: str) -> str:
    """The one Step-4 paragraph that carries the bulk contract."""
    return next(
        block
        for block in step_four_slice(text).split("\n\n")
        if "all-recommended" in block and "literal token" in block
    )


def has_step_four_bulk_contract(text: str) -> bool:
    """The whole bulk contract must live inside the Step-4 slice itself."""
    try:
        paragraph = normalized(bulk_paragraph(text))
    except (IndexError, StopIteration):
        return False
    return "mixed walkthrough removes the bulk route" in paragraph and all(
        exclusion in paragraph for exclusion in BULK_EXCLUSIONS
    )


OPTIONS_TABLE_HEADER = "| Code | Option | What happens | What it costs or forecloses |"

RECOMMENDATION_FIELDS = ("Recommendation:", "Recommendation reason:")


def recommendation_below_options(section: str) -> bool:
    """The recommendation is read after the options it ranks, never before them."""
    if OPTIONS_TABLE_HEADER not in section:
        return False
    header_index = section.index(OPTIONS_TABLE_HEADER)
    return all(
        field in section and section.index(field) > header_index
        for field in RECOMMENDATION_FIELDS
    )


ELI5_RESTATEMENT_CLAUSE = "restatement, not a replacement"

ELI5_PRECISE_COMPANIONS = (
    "Evidence:",
    "Affects:",
    "| Code | Option | What happens | What it costs or forecloses |",
)


def has_eli5_restatement_without_displacement(text: str) -> bool:
    """ELI5 is a restatement: it may never stand in for the precise fields."""
    return (
        "ELI5:" in text
        and ELI5_RESTATEMENT_CLAUSE in text
        and all(marker in text for marker in ELI5_PRECISE_COMPANIONS)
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
        self.assertIn(ELI5_RESTATEMENT_CLAUSE, template)
        self.assertIn("best evidenced cost/benefit", template)
        self.assertIn("Code:", template)

        for removed in (
            "Recommendation:",
            "Recommendation reason:",
            "ELI5:",
            "Code:",
            ELI5_RESTATEMENT_CLAUSE,
        ):
            mutated = template.replace(removed, "", 1)
            self.assertFalse(
                has_answer_surface(mutated)
                and has_eli5_restatement_without_displacement(mutated),
                f"mutation must redden: {removed}",
            )

    def test_eli5_never_displaces_the_evidence_and_consequence_table(self) -> None:
        template = step_four_slice(SKILL).split("```text", 1)[1].split("```", 1)[0]
        self.assertTrue(has_eli5_restatement_without_displacement(template))

        for dropped in ELI5_PRECISE_COMPANIONS:
            with self.subTest(dropped=dropped):
                mutated = template.replace(dropped, "", 1)
                self.assertIn("ELI5:", mutated)
                self.assertFalse(
                    has_eli5_restatement_without_displacement(mutated),
                    f"dropping {dropped} must redden",
                )

        eli5_only = "Question: the exact question, verbatim\nELI5: plain language\n"
        self.assertFalse(has_eli5_restatement_without_displacement(eli5_only))
        self.assertFalse(has_answer_surface(eli5_only))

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

    def test_recommendation_is_emitted_below_the_options_table(self) -> None:
        self.assertTrue(recommendation_below_options(step_four_slice(SKILL)))

        old_order = step_four_slice(SKILL)
        for field in RECOMMENDATION_FIELDS:
            line = next(
                candidate
                for candidate in old_order.splitlines()
                if candidate.startswith(field)
            )
            old_order = old_order.replace(line + "\n", "", 1).replace(
                "ELI5:", line + "\nELI5:", 1
            )
        self.assertIn("Recommendation:", old_order)
        self.assertIn("Recommendation reason:", old_order)
        self.assertFalse(
            recommendation_below_options(old_order),
            "the pre-move order must redden this assertion",
        )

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

    def test_round16_choices_survive_accompanying_approval_reference_question(
        self,
    ) -> None:
        decisions = (
            Decision(
                "product choice",
                None,
                (Option("D1-D", "re-pin and fixture exception"),),
            ),
            Decision(
                "product choice",
                None,
                (Option("D2-A", "pure read"), Option("D2-B", "defer")),
            ),
        )
        selected, questions = parse_answer_lines(
            "D1-D\nD2-A ale nie rozumiem czym jest ten approval reference", decisions
        )
        self.assertEqual(
            {key: value.code for key, value in selected.items()},
            {"D1": "D1-D", "D2": "D2-A"},
        )
        self.assertEqual(
            questions, ["ale nie rozumiem czym jest ten approval reference"]
        )
        for conflict in ("D2-A\nD2-B", "D2-A\nD2-A", "D2-A or D2-B", "why D2-A?"):
            with self.subTest(conflict=conflict):
                selected, _ = parse_answer_lines("D1-D\n" + conflict, decisions)
                self.assertEqual(set(selected), {"D1"})

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_reply_instructions_answer_questions_and_bind_real_consent(self) -> None:
        normalized_skill = normalized(SKILL)
        for obligation in (
            "questions or explanations are retained and answered",
            "not another approval",
            "never ask the operator to invent a technical identifier",
            "first prepare and show that content",
            "Never fabricate acceptance",
            "already granted permission",
        ):
            self.assertIn(obligation, normalized_skill)
        cycle = normalized((ROOT / "review-cycle/SKILL.md").read_text())
        self.assertIn("answer questions accompanying it", cycle)
        self.assertIn("fixture exceptions", cycle)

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
        self.assertIn("all-recommended", step_four_slice(SKILL))

    def test_codes_are_walkthrough_unique_and_bulk_token_is_literal(self) -> None:
        self.assertRegex(SKILL, r"D\{n\}-\{letter\}")
        self.assertIn("case-sensitive displayed code", SKILL)
        section = normalized(step_four_slice(SKILL))
        self.assertIn("literal token", section)
        self.assertIn("mixed walkthrough removes the bulk route", section)

    def test_bulk_contract_is_pinned_inside_the_step_four_slice(self) -> None:
        self.assertTrue(has_step_four_bulk_contract(SKILL))
        section = step_four_slice(SKILL)
        for exclusion in BULK_EXCLUSIONS:
            with self.subTest(exclusion=exclusion):
                self.assertIn(exclusion, normalized(section))
                self.assertIn(exclusion, normalized(bulk_paragraph(SKILL)))

    def test_dropping_one_documented_exclusion_reddens_the_contract(self) -> None:
        paragraph = bulk_paragraph(SKILL)
        for exclusion in BULK_EXCLUSIONS:
            with self.subTest(exclusion=exclusion):
                mutated = SKILL.replace(
                    paragraph, normalized(paragraph).replace(exclusion, "", 1), 1
                )
                self.assertFalse(has_step_four_bulk_contract(mutated))

    def test_relocating_the_bulk_paragraph_out_of_step_four_reddens(self) -> None:
        paragraph = bulk_paragraph(SKILL)
        relocated = SKILL.replace(paragraph, "", 1).replace(
            "## Edge cases", "## Edge cases\n\n" + paragraph + "\n", 1
        )
        self.assertIn("all-recommended", relocated)
        self.assertFalse(has_step_four_bulk_contract(relocated))


if __name__ == "__main__":
    unittest.main()
