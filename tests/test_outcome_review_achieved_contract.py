"""Executable report-shape contract for outcome-review's measured no-finding outcomes."""

from __future__ import annotations

import itertools
import re
import tempfile
import unittest
from pathlib import Path

from tests.support import load_guard


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "outcome-review" / "SKILL.md"
GUARD = load_guard("finding_guard_achieved_contract")

ACHIEVED_REPORT = """# Outcome Review — achieved fixture

## Measurements
| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/source.md#OP-01` | achieved | fixture counter | 1 | 2 | `printf 2` |

## Handoff
- Source: `docs/audits/source.md`, `docs/impl-guides/verify.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `fixture measurement`
- Next: `none`
"""

SETTLED_BASELINE_REPORT = ACHIEVED_REPORT.replace(
    "achieved | fixture counter | 1 | 2 | `printf 2`",
    "B — settled historical baseline | fixture counter | 1 | 1 | `printf 1`; "
    "docs/impl-guides/fix.md#IMPL-01 verified by "
    "docs/impl-guides/fix-verify.md#IMPL-01",
)

DETECTION_REPORT = """# Outcome Review — detection fixture

## Measurements
| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/source.md#OP-01` | A | fixture counter | 1 | 1 | `printf 1` |

## Findings
| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|---|---|---|---|---|---|---|
| EFF-01 | A | ⚠️ med. | `docs/audits/source.md#OP-01` | `docs/impl-guides/fix.md#IMPL-01` | unchanged | rerun |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/detection.md#EFF-01` | fixture counter | `printf 1` | 1 |

## Handoff
- Source: `docs/audits/source.md`, `docs/impl-guides/verify.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `fixture measurement`
- Next: `/impl-guide docs/audits/detection.md`
"""

NOT_READ_REPORT = DETECTION_REPORT.replace(
    "| `docs/audits/source.md#OP-01` | A | fixture counter | 1 | 1 | `printf 1` |",
    "| `docs/audits/source.md#OP-01` | not read | fixture counter | 1 | not read | "
    "`printf unavailable` |",
).replace("| EFF-01 | A |", "| EFF-01 | not read |")

CLASS_C_REPORT = DETECTION_REPORT.replace(
    "| `docs/audits/source.md#OP-01` | A |", "| `docs/audits/source.md#OP-01` | C |"
)

ACHIEVED_PLUS_CLASS_A_REPORT = ACHIEVED_REPORT.replace(
    "| `docs/audits/source.md#OP-01` | achieved | fixture counter | 1 | 2 | `printf 2` |",
    "| `docs/audits/source.md#OP-01` | achieved | fixture counter | 1 | 2 | `printf 2` |\n"
    "| `docs/audits/source.md#OP-02` | A | second fixture counter | 1 | 1 | `printf 1` |",
)


def report_classes(report: str) -> list[str]:
    """Read fixture measurement rows, rather than inferring their outcomes."""
    rows = (
        line for line in report.splitlines() if line.startswith("| `docs/audits/source")
    )
    return [[cell.strip() for cell in row.strip("|").split("|")][1] for row in rows]


def report_shape_defects(skill: str, report: str) -> set[str]:
    """Model the lost-work rule against small materialized reports."""
    defects: set[str] = set()
    measured_classes = report_classes(report)
    has_findings = "## Findings" in report
    exemption = re.search(
        r"unless its class is exactly `([^`]+)` or `B — settled historical\s+baseline`",
        skill,
    )
    if "achieved" in measured_classes and (
        exemption is None or exemption.group(1) != "achieved"
    ):
        defects.add("achieved-exemption")
    if measured_classes == ["achieved"] and has_findings:
        defects.add("achieved-fixture-not-clean")
    if (
        any(
            measured_class not in {"achieved", "B — settled historical baseline"}
            for measured_class in measured_classes
        )
        and not has_findings
    ):
        defects.add("detection-class-lost")
    return defects


# --- Step 6: the round-completion reading -------------------------------------------
#
# `docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#OP-03`. A packing
# error is invisible except as a repair commit nobody attributes to it, and the
# tagless case must say so out loud: a `0` there reads as "no collisions" when
# nothing was measured. Both branch strings are read out of the skill rather than
# restated here, so deleting either one reddens this module instead of silently
# degrading the reading to `0`.
TAGLESS_BRANCH = re.compile(
    r"records `(unmeasurable[^`]*)`, naming the two tags it wanted: the "
    r"`([^`]+)` headings and the `([^`]+)` card lists"
)
ZERO_COLLISION_BRANCH = re.compile(r"records `(0 collisions)`")
READING_BLOCK = re.compile(r"```bash\npython3 - .*?<<'PY'\n(.*?)\nPY\n```", re.S)


def round_completion_reading(
    skill: str,
    waves: dict[int, list[list[str]]],
    repairs: list[tuple[str, list[str]]],
) -> tuple[str, list[object]]:
    """Model Step 6's reading against a small materialized round record."""
    tagless = TAGLESS_BRANCH.search(skill)
    zero = ZERO_COLLISION_BRANCH.search(skill)
    if not any(cards for agents in waves.values() for cards in agents):
        return (
            tagless.group(1) if tagless is not None else "0",
            [tagless.group(2), tagless.group(3)] if tagless is not None else [],
        )
    concurrent = {
        tuple(sorted(pair))
        for agents in waves.values()
        for first, second in itertools.combinations(agents, 2)
        for pair in itertools.product(first, second)
    }
    hits = [
        (commit, pair)
        for commit, named in repairs
        for pair in itertools.combinations(sorted(set(named)), 2)
        if pair in concurrent
    ]
    if not hits:
        return (zero.group(1) if zero is not None else "0", [])
    return f"{len(hits)} collisions", list(hits)


class RoundCompletionReadingTests(unittest.TestCase):
    """A concurrent pair a repair commit had to fix is derived, or named unmeasurable."""

    def skill(self) -> str:
        return SKILL.read_text(encoding="utf-8")

    def test_a_tagless_round_is_unmeasurable_and_names_the_absent_tags(self) -> None:
        text, tags = round_completion_reading(self.skill(), {1: [], 2: []}, [])
        self.assertTrue(text.startswith("unmeasurable"), text)
        self.assertNotEqual(text, "0")
        self.assertEqual(len(tags), 2, tags)
        self.assertIn("Guide execution wave", str(tags[0]))
        self.assertIn("Agent", str(tags[1]))

    def test_deleting_the_unmeasurable_branch_reddens_instead_of_reading_zero(
        self,
    ) -> None:
        skill = self.skill()
        branch = TAGLESS_BRANCH.search(skill)
        self.assertIsNotNone(branch)
        assert branch is not None
        without = skill[: branch.start()] + skill[branch.end() :]
        self.assertEqual(round_completion_reading(without, {1: []}, [])[0], "0")
        self.assertNotEqual(
            round_completion_reading(skill, {1: []}, [])[0],
            round_completion_reading(without, {1: []}, [])[0],
        )

    def test_tags_and_no_repair_commit_read_zero_collisions_not_unmeasurable(
        self,
    ) -> None:
        waves = {1: [["IMPL-53"], ["IMPL-54"]]}
        text, hits = round_completion_reading(self.skill(), waves, [])
        self.assertEqual(text, "0 collisions")
        self.assertEqual(hits, [])

    def test_the_reading_names_exactly_the_colliding_same_wave_pair(self) -> None:
        waves = {1: [["IMPL-53"], ["IMPL-54"]], 2: [["IMPL-60"]]}
        repairs = [
            ("abc1234", ["IMPL-53", "IMPL-54"]),
            ("def5678", ["IMPL-54", "IMPL-60"]),
        ]
        text, hits = round_completion_reading(self.skill(), waves, repairs)
        self.assertEqual(text, "1 collisions")
        self.assertEqual(hits, [("abc1234", ("IMPL-53", "IMPL-54"))])

    def test_one_agent_running_both_cards_in_sequence_is_not_a_concurrent_pair(
        self,
    ) -> None:
        waves = {1: [["IMPL-53", "IMPL-54"]]}
        repairs = [("abc1234", ["IMPL-53", "IMPL-54"])]
        text, hits = round_completion_reading(self.skill(), waves, repairs)
        self.assertEqual(text, "0 collisions")
        self.assertEqual(hits, [])

    def test_the_skill_carries_an_executable_reading_not_only_the_phrase(self) -> None:
        skill = self.skill()
        self.assertIn("concurrent pair", skill)
        self.assertIn("repair commit touching both", skill)
        block = READING_BLOCK.search(skill)
        self.assertIsNotNone(block, "Step 6 records no runnable reading")
        assert block is not None
        source = block.group(1)
        compile(source, "outcome-review-step-6", "exec")
        for fragment in ("git", "log", "### Guide execution wave", "- **Agent "):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, source)


class OutcomeReviewAchievedContractTests(unittest.TestCase):
    def test_source_reading_reports_both_legal_no_finding_shapes(self) -> None:
        skill = SKILL.read_text(encoding="utf-8")
        self.assertEqual(report_shape_defects(skill, ACHIEVED_REPORT), set())
        self.assertEqual(
            report_shape_defects(skill, ACHIEVED_PLUS_CLASS_A_REPORT),
            {"detection-class-lost"},
        )
        self.assertIn("achieved", skill)
        self.assertIn("B — settled historical baseline", skill)

    def test_all_achieved_fixture_is_lossless_and_has_no_findings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = root / "docs" / "audits" / "achieved.md"
            report.parent.mkdir(parents=True)
            report.write_text(ACHIEVED_REPORT, encoding="utf-8")
            analysis = GUARD.analyze(root)
            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.findings, set())
            self.assertNotIn("## Findings", ACHIEVED_REPORT)

    def test_class_a_and_not_read_fixtures_still_require_findings(self) -> None:
        skill = SKILL.read_text(encoding="utf-8")
        for name, fixture in (
            ("class-a", DETECTION_REPORT),
            ("class-c", CLASS_C_REPORT),
            ("not-read", NOT_READ_REPORT),
        ):
            with self.subTest(fixture=name):
                expected_class = (
                    name.replace("class-", "").upper()
                    if name != "not-read"
                    else "not read"
                )
                self.assertIn(expected_class, report_classes(fixture))
                self.assertIn("EFF-01", fixture)
                self.assertEqual(report_shape_defects(skill, fixture), set())

    def test_settled_historical_baseline_remains_independent(self) -> None:
        skill = SKILL.read_text(encoding="utf-8")
        self.assertEqual(
            report_classes(SETTLED_BASELINE_REPORT),
            ["B — settled historical baseline"],
        )
        self.assertEqual(report_shape_defects(skill, SETTLED_BASELINE_REPORT), set())

    def test_removing_only_achieved_exemption_reddens_achieved_fixture(self) -> None:
        skill = SKILL.read_text(encoding="utf-8")
        probed = skill.replace(
            "unless its class is exactly `achieved` or `B — settled historical baseline`",
            "unless its class is exactly `B — settled historical baseline`",
            1,
        )
        self.assertEqual(
            report_shape_defects(probed, ACHIEVED_REPORT), {"achieved-exemption"}
        )
        self.assertEqual(report_shape_defects(probed, SETTLED_BASELINE_REPORT), set())

    def test_detection_fixture_without_eff_row_is_rejected_by_lossless_reader(
        self,
    ) -> None:
        missing_effect = DETECTION_REPORT.replace(
            "| `docs/audits/detection.md#EFF-01` | fixture counter | `printf 1` | 1 |\n",
            "",
        ).replace("- Scope: `EFF-01`", "- Scope: `none`")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = root / "docs" / "audits" / "detection.md"
            report.parent.mkdir(parents=True)
            report.write_text(missing_effect, encoding="utf-8")
            self.assertNotEqual(GUARD.analyze(root).errors, [])


if __name__ == "__main__":
    unittest.main()
