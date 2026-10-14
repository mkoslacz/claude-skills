"""Executable report-shape contract for outcome-review's measured no-finding outcomes."""

from __future__ import annotations

import itertools
import os
import re
import subprocess
import sys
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
# `OP-04`: the three corpus figures the block prints beside its count. Read out of
# the skill's own prose, exactly as the two branch strings above are, so deleting a
# label there reddens this module instead of silently degrading the reading back to
# a bare hit count nobody can tell from a corpus neither arm could reach.
FIGURE_LABELS = re.compile(
    r"the three figures it always records are `([^`]+)`, `([^`]+)` and `([^`]+)`"
)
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


# --- IV-04: the shipped block's own tagless output must be run, not only compiled ----
#
# `test_the_skill_carries_an_executable_reading_not_only_the_phrase` above compiles the
# block and checks four unrelated fragments (`git`, `log`, the two heading forms); none
# of them is the block's `print(...)` literal, and `round_completion_reading` is this
# module's own re-implementation of the block's logic, so its assertions about
# `"unmeasurable"`/`"0 collisions"` say nothing about the text actually shipped in
# `outcome-review/SKILL.md`. Rewriting the shipped
# `print("unmeasurable - no per-wave agent card tags")` to `print("0 collisions")`
# leaves every test above green.
#
# Two legal routes were on the table: extend the existing fragment tuple with the exact
# output literal, or execute the block's tagless branch against a fixture round record
# and assert what it prints. The fragment-tuple route was rejected on purpose: it would
# only prove the literal string appears *somewhere* in the block's source (a comment, an
# unreachable branch, a docstring would all satisfy it), which is the same
# fragment-of-shipped-text shape `#IV-04` was raised to stop, one level up. The tests
# below instead extract the real shipped source and run it as a subprocess against a
# fixture guide file, so what is asserted is the block's actual stdout.
GOOD_TAGLESS_LITERAL = "unmeasurable - no per-wave agent card tags"

TAGLESS_FIXTURE_GUIDE = """# Fixture guide

## Execution plan

No `### Guide execution wave` heading and no `- **Agent ` card list appear anywhere in
this fixture plan, so the shipped block's tagless branch is the only branch it can take.
"""


def extract_reading_block(skill: str) -> str:
    """Pull the real Step 6 source out of the skill text; never a copy of it."""
    block = READING_BLOCK.search(skill)
    assert block is not None, "Step 6 records no runnable reading"
    return block.group(1)


def run_reading_block(
    source: str, guide_path: Path, commit_range: str, *, cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    """Execute the shipped Step 6 block itself, as a real subprocess.

    The tagless branch returns via `raise SystemExit(0)` before the block's own
    `subprocess.run(["git", "log", ...])` call, so no repository state is touched.
    `cwd` is the git repository the block's own `git log`/`git diff-tree` calls run
    against (the block resolves both from the process's working directory, exactly
    as `Run it against the guide and the round's commit range, from the repository
    root` instructs); omitted for the tagless fixture, which never reaches Git.
    """
    with tempfile.TemporaryDirectory() as directory:
        script = Path(directory) / "step_6.py"
        script.write_text(source, encoding="utf-8")
        environment = os.environ.copy()
        environment["PYTHONPATH"] = os.pathsep.join(
            value for value in (str(ROOT), environment.get("PYTHONPATH", "")) if value
        )
        return subprocess.run(
            [sys.executable, str(script), str(guide_path), commit_range],
            capture_output=True,
            text=True,
            check=False,
            cwd=str(cwd) if cwd is not None else None,
            env=environment,
        )


def assert_prints_the_tagless_literal(
    case: unittest.TestCase, result: subprocess.CompletedProcess[str]
) -> None:
    """The one assertion the positive test and its negative control both run."""
    case.assertEqual(result.returncode, 0, result.stderr)
    case.assertEqual(result.stdout.strip(), GOOD_TAGLESS_LITERAL)


class ShippedTaglessBranchExecutionTests(unittest.TestCase):
    """Runs the real Step 6 source, closing the gap the reimplementation could not."""

    def skill(self) -> str:
        return SKILL.read_text(encoding="utf-8")

    def test_the_shipped_tagless_branch_prints_the_exact_recorded_literal(self) -> None:
        source = extract_reading_block(self.skill())
        with tempfile.TemporaryDirectory() as directory:
            guide = Path(directory) / "guide.md"
            guide.write_text(TAGLESS_FIXTURE_GUIDE, encoding="utf-8")
            result = run_reading_block(source, guide, "aaaaaaa..bbbbbbb")
        assert_prints_the_tagless_literal(self, result)

    def test_rewriting_the_shipped_print_to_zero_collisions_is_rejected(self) -> None:
        """Negative control: the finding's own substitution, applied in-process to a
        copy of the skill text (never written to `outcome-review/SKILL.md`), must make
        the shared assertion above fail against the resulting output — proving the new
        check, not an incidental one, is what would catch this rewrite."""
        skill = self.skill()
        mutated_skill = skill.replace(
            'print("unmeasurable - no per-wave agent card tags")',
            'print("0 collisions")',
            1,
        )
        self.assertNotEqual(
            mutated_skill, skill, "the substitution found nothing to replace"
        )
        mutated_source = extract_reading_block(mutated_skill)
        with tempfile.TemporaryDirectory() as directory:
            guide = Path(directory) / "guide.md"
            guide.write_text(TAGLESS_FIXTURE_GUIDE, encoding="utf-8")
            result = run_reading_block(mutated_source, guide, "aaaaaaa..bbbbbbb")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0 collisions")
        with self.assertRaises(AssertionError):
            assert_prints_the_tagless_literal(self, result)


# --- OP-13: a card id counts only from a touched file or the subject line -----------
#
# `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-13`. The shipped
# block used to derive card ids from `git log --format=%B` (the full raw body), so a
# producing commit whose *prose* merely named a sibling agent's card read as a packing
# collision that never happened. The repair reads a card id off a commit only where the
# commit's own subject line names it, or where the commit actually changed a file the
# colliding pair jointly owns (the planner-level overlap a real packing mistake turns
# on) — never from prose the commit's longer body happens to mention. These tests run
# the real shipped block against small, real git histories; `round_completion_reading`
# above is a reimplementation of the wave/pair arithmetic only and cannot see this
# extraction rule at all, so it cannot exercise the fix.
PACKING_FIXTURE_GUIDE = """# Fixture guide

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: a.txt** — IMPL-1 — files: `a.txt` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: b.txt** — IMPL-2 — files: `b.txt` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: shared.txt** — IMPL-3 — files: `shared.txt` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: shared.txt too** — IMPL-4 — files: `shared.txt` — complexity: M — reasoning: standard
"""


class PackingCollisionRepo:
    """A tiny real git history: disjoint cards, a jointly owned file, and a commit
    whose subject alone names an unrelated pair."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Fixture")
        for name in ("a.txt", "b.txt", "shared.txt", "c.txt"):
            (self.root / name).write_text("before\n", encoding="utf-8")
        self.base = self.commit("base")

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def write(self, name: str, content: str) -> None:
        (self.root / name).write_text(content, encoding="utf-8")


class SubjectOrSharedFileCollisionTests(unittest.TestCase):
    """The real shipped Step 6 block against real, small git histories."""

    def source(self) -> str:
        return extract_reading_block(SKILL.read_text(encoding="utf-8"))

    def guide(self, directory: Path) -> Path:
        guide = directory / "guide.md"
        guide.write_text(PACKING_FIXTURE_GUIDE, encoding="utf-8")
        return guide

    def test_a_commit_whose_prose_names_a_disjoint_sibling_is_not_a_collision(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            repo.write("a.txt", "after\n")
            repo.commit(
                "feat: fix a [IMPL-1]\n\n"
                "Prose mentions the sibling card IMPL-2 here, but this commit "
                "touches only a.txt."
            )
            head = repo.git("rev-parse", "HEAD")
            result = run_reading_block(
                self.source(),
                self.guide(Path(directory)),
                f"{repo.base}..{head}",
                cwd=repo.root,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[0], "0 collisions")

    def test_a_commit_touching_the_jointly_owned_file_is_a_collision_unnamed(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            repo.write("shared.txt", "after\n")
            repo.commit("fix: reconcile shared.txt for IMPL-3 [IMPL-3]")
            head = repo.git("rev-parse", "HEAD")
            result = run_reading_block(
                self.source(),
                self.guide(Path(directory)),
                f"{repo.base}..{head}",
                cwd=repo.root,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(lines[0], "1 collisions")
        self.assertIn("IMPL-3+IMPL-4", lines[1])

    def test_a_subject_naming_both_cards_is_a_collision_off_their_own_files(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            repo.write("c.txt", "after\n")
            repo.commit("fix: settle a tie-break [IMPL-1, IMPL-2]")
            head = repo.git("rev-parse", "HEAD")
            result = run_reading_block(
                self.source(),
                self.guide(Path(directory)),
                f"{repo.base}..{head}",
                cwd=repo.root,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(lines[0], "1 collisions")
        self.assertIn("IMPL-1+IMPL-2", lines[1])

    def test_a_padded_plan_matches_an_unpadded_subject(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            guide = Path(directory) / "guide.md"
            guide.write_text(
                PACKING_FIXTURE_GUIDE.replace(
                    "IMPL-1 — files", "IMPL-01 — files"
                ).replace("IMPL-2 — files", "IMPL-02 — files"),
                encoding="utf-8",
            )
            repo.write("c.txt", "after\n")
            head = repo.commit("fix: settle a tie-break [IMPL-1, IMPL-2]")
            result = run_reading_block(
                self.source(), guide, f"{repo.base}..{head}", cwd=repo.root
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(lines[0], "1 collisions")
        self.assertEqual(lines[1].split()[1], "IMPL-1+IMPL-2")

    def test_subject_aliases_of_one_card_count_once(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            guide = self.guide(Path(directory))
            repo.write("c.txt", "after\n")
            head = repo.commit("fix: name one card twice [IMPL-1, IMPL-01]")
            result = run_reading_block(
                self.source(), guide, f"{repo.base}..{head}", cwd=repo.root
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(lines[0], "0 collisions")
        self.assertEqual(lines[3], "subject arm: 0 commits name two or more cards")

    def test_same_agent_sequential_cards_are_not_a_concurrent_pair(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            guide = Path(directory) / "guide.md"
            guide.write_text(
                "# Fixture guide\n\n## Execution plan\n\n"
                "### Guide execution wave 1 (parallel)\n"
                "- **Agent 1 — Workstream A: a.txt** — IMPL-1, IMPL-2 — "
                "files: `a.txt`, `b.txt`\n",
                encoding="utf-8",
            )
            repo.write("c.txt", "after\n")
            head = repo.commit("fix: settle sequential cards [IMPL-1, IMPL-2]")
            result = run_reading_block(
                self.source(), guide, f"{repo.base}..{head}", cwd=repo.root
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(
            lines,
            [
                "0 collisions",
                "corpus: 0 concurrent pairs",
                "shared-file arm: 0 pairs share a declared file",
                "subject arm: 1 commits name two or more cards",
            ],
        )

    def test_two_agents_listing_card_aliases_do_not_form_a_self_pair(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            guide = Path(directory) / "guide.md"
            guide.write_text(
                "# Fixture guide\n\n## Execution plan\n\n"
                "### Guide execution wave 1 (parallel)\n"
                "- **Agent 1 — Workstream A: a.txt** — IMPL-01 — "
                "files: `a.txt`\n"
                "- **Agent 2 — Workstream B: b.txt** — IMPL-1 — "
                "files: `b.txt`\n",
                encoding="utf-8",
            )
            repo.write("c.txt", "after\n")
            head = repo.commit("fix: name one card twice [IMPL-01, IMPL-1]")
            result = run_reading_block(
                self.source(), guide, f"{repo.base}..{head}", cwd=repo.root
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(
            lines,
            [
                "0 collisions",
                "corpus: 0 concurrent pairs",
                "shared-file arm: 0 pairs share a declared file",
                "subject arm: 0 commits name two or more cards",
            ],
        )

    def test_the_full_scenario_names_exactly_the_two_real_collisions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            repo.write("a.txt", "after\n")
            repo.commit(
                "feat: fix a [IMPL-1]\n\n"
                "Prose mentions the sibling card IMPL-2 here, but this commit "
                "touches only a.txt."
            )
            repo.write("shared.txt", "after\n")
            repo.commit("fix: reconcile shared.txt for IMPL-3 [IMPL-3]")
            repo.write("c.txt", "after\n")
            repo.commit("fix: settle a tie-break [IMPL-1, IMPL-2]")
            head = repo.git("rev-parse", "HEAD")
            result = run_reading_block(
                self.source(),
                self.guide(Path(directory)),
                f"{repo.base}..{head}",
                cwd=repo.root,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[0], "2 collisions")

    def test_the_reading_no_longer_scans_the_full_commit_body(self) -> None:
        """Pin the extraction rule itself: the shipped block reads the commit
        *subject* (`%s`) and the real changed-path set (`git diff-tree`), and no
        longer the full raw body (`%B`) a prose mention hid inside."""
        source = self.source()
        self.assertIn("%s", source)
        self.assertIn("diff-tree", source)
        self.assertNotIn("%B", source)


# --- OP-04: `0 collisions` must carry the corpus it searched ------------------------
#
# `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-04`. The block
# used to print only the hits it found, so a range over which *neither* arm could fire
# returned the same `0 collisions` as a range that was really checked and found sound —
# measured on round 15, whose reviewer had to state in prose that 0 of its 486
# concurrent pairs shared a declared file. The count line is unchanged; the three
# figures below it are what tell those two runs apart. The four full-stdout equality
# assertions above therefore index the count line instead of pinning the whole output,
# and the labels are read from the skill so a deletion there reddens here.
DISJOINT_FIXTURE_GUIDE = """# Fixture guide

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: a.txt** — IMPL-1 — files: `a.txt` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: b.txt** — IMPL-2 — files: `b.txt` — complexity: M — reasoning: standard
"""


def figure_values(output: str, labels: tuple[str, ...]) -> dict[str, int]:
    """Read each labelled figure off the block's real stdout, by its own label."""
    values: dict[str, int] = {}
    for line in output.splitlines():
        for label in labels:
            if line.startswith(label):
                values[label] = int(line[len(label) :].split()[0])
    return values


def assert_names_the_corpus(
    case: unittest.TestCase, output: str, labels: tuple[str, ...]
) -> dict[str, int]:
    """The one assertion the positive cases and the deletion control both run."""
    figures = figure_values(output, labels)
    case.assertEqual(set(figures), set(labels), output)
    return figures


class CorpusFigureTests(unittest.TestCase):
    """The shipped block reports what it searched beside what it found."""

    def skill(self) -> str:
        return SKILL.read_text(encoding="utf-8")

    def labels(self) -> tuple[str, str, str]:
        match = FIGURE_LABELS.search(self.skill())
        self.assertIsNotNone(match, "Step 6 names no corpus figures")
        assert match is not None
        return (match.group(1), match.group(2), match.group(3))

    def measure(self, guide_text: str, touched: str, subject: str) -> str:
        source = extract_reading_block(self.skill())
        return self.run_source(source, guide_text, touched, subject)

    def run_source(
        self, source: str, guide_text: str, touched: str, subject: str
    ) -> str:
        with tempfile.TemporaryDirectory() as directory:
            repo = PackingCollisionRepo(Path(directory) / "repo")
            repo.write(touched, "after\n")
            repo.commit(subject)
            head = repo.git("rev-parse", "HEAD")
            guide = Path(directory) / "guide.md"
            guide.write_text(guide_text, encoding="utf-8")
            result = run_reading_block(
                source, guide, f"{repo.base}..{head}", cwd=repo.root
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_a_shared_file_round_reports_a_corpus_both_arms_could_reach(self) -> None:
        corpus, shared, _ = self.labels()
        output = self.measure(PACKING_FIXTURE_GUIDE, "a.txt", "feat: fix a [IMPL-1]")
        figures = assert_names_the_corpus(self, output, self.labels())
        self.assertEqual(output.splitlines()[0], "0 collisions")
        self.assertGreater(figures[corpus], 0, output)
        self.assertGreater(figures[shared], 0, output)

    def test_a_disjoint_round_says_out_loud_that_no_pair_shares_a_file(self) -> None:
        corpus, shared, subject_arm = self.labels()
        output = self.measure(DISJOINT_FIXTURE_GUIDE, "a.txt", "feat: fix a [IMPL-1]")
        figures = assert_names_the_corpus(self, output, self.labels())
        self.assertEqual(output.splitlines()[0], "0 collisions")
        self.assertGreater(figures[corpus], 0, output)
        self.assertEqual(figures[shared], 0, output)
        self.assertEqual(figures[subject_arm], 0, output)
        self.assertIn(f"{shared} 0", output)

    def test_deleting_the_figures_from_the_shipped_block_is_rejected(self) -> None:
        """Negative control: strip the three figure lines out of a copy of the block
        (never written to `outcome-review/SKILL.md`) and the shared assertion above
        must fail on what is left, proving it is the new check that catches this."""
        labels = self.labels()
        source = extract_reading_block(self.skill())
        stripped = "\n".join(
            line
            for line in source.splitlines()
            if not any(line.startswith(f'print(f"{label}') for label in labels)
        )
        self.assertNotEqual(stripped, source, "the substitution found nothing to strip")
        output = self.run_source(
            stripped, PACKING_FIXTURE_GUIDE, "a.txt", "feat: fix a [IMPL-1]"
        )
        self.assertEqual(output, "0 collisions")
        with self.assertRaises(AssertionError):
            assert_names_the_corpus(self, output, labels)


class RoundTwelveOwnRangeRegressionTests(unittest.TestCase):
    """The card's own guide-time reading (`IMPL-11`), re-run against the real,
    already-committed round-12 guide and the round's own real commit range — the
    exact evidence `OP-13` measured at `10 collisions`."""

    ROUND_12_GUIDE = (
        ROOT
        / "docs"
        / "impl-guides"
        / "operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md"
    )
    ROUND_12_RANGE = (
        "dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1"
        "..3bebd46f964f4d651b94c5829521a628c53f9838"
    )

    def test_the_round_12_range_now_reads_zero_collisions(self) -> None:
        self.assertTrue(self.ROUND_12_GUIDE.is_file(), self.ROUND_12_GUIDE)
        source = extract_reading_block(SKILL.read_text(encoding="utf-8"))
        result = run_reading_block(
            source, self.ROUND_12_GUIDE, self.ROUND_12_RANGE, cwd=ROOT
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[0], "0 collisions")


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
