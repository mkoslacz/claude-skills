"""One reader per lifecycle Source field, in every surface form the toolkit writes.

`docs/audits/pragmatic-review-report-v144.md#CR-01`. `impl-guide`'s template and
`references/goal-loop.md` write a guide's `**Source:**` bare; delivery reports write
a backticked tuple; a card's Source may be bare, soft-wrapped, grouped
(`` `path#{CR-01,CR-02}` ``) or abbreviated (`` `#CR-02` ``). Readers that took only
code spans from one physical line read a bare guide Source as empty: a consumer's
target-IV replan guide could not launch its first wave, and a class-sourced card
with a wrapped Source escaped `class_card_errors`.

A path-tuple Source (guide header, report header, Goal, Handoff) has one reader,
`round_close.source_entries` (`source_field` joins a wrapped value first). A card's
Source refs have one reader, `finding_guard._card_source_refs`. The census below
fails when a new site reads a Source value by another route.
"""

from __future__ import annotations

import ast
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests import test_context_packet as packet_tests
from tests import test_inner_redispatch as redispatch
from tests import test_round_close as round_close_base
from tests.test_round_close import build_replan_history
from tests.test_wave_driver import LAUNCHABLE_GUIDE
from tools import (
    context_packet,
    inner_redispatch,
    report_preflight,
    round_close,
    wave_driver,
)

ROOT = Path(__file__).resolve().parents[1]

#: Field labels whose value is a lifecycle Source tuple.
SOURCE_LABELS = frozenset({"Source", "Source reports"})
#: Calls that hand back a raw, unparsed Source value.
RAW_SOURCE_CALLS = frozenset({"standalone_sources", "_handoff_source"})
#: Compiled patterns that extract code spans only.
CODE_SPAN_PATTERNS = frozenset(
    {"BACKTICKED", "_BACKTICKED", "BACKTICK", "SOURCE_CELL_ITEM"}
)
#: The one grammar every path-tuple Source value is read through.
CANONICAL_GRAMMAR = ("tools/round_close.py", "source_entries")
#: Every function or module scope allowed to recognise a `**Source:**` line itself,
#: each with why it is not a second reader.
SOURCE_LINE_READERS = {
    ("references/finding_guard.py", "<module>"): "SOURCE_FIELD: the card reader",
    ("tools/report_preflight.py", "standalone_sources"): (
        "the delivery-report validator's line selector; its value goes to the "
        "strict `_tuple` writer contract or to `source_entries`"
    ),
    ("tools/round_close.py", "<module>"): (
        "STANDALONE_SOURCE_LINE and _HEAD_SOURCE_LINE: a rendered-facts shape "
        "check and the correct-head byte mask, both writer-side"
    ),
}
#: Field readers that return one physical line's value.
SINGLE_LINE_READERS = frozenset({"_field", "get"})
#: Every scope allowed to hand a Source label to a single-line field reader, each
#: with why it is not a divergent reader.
SINGLE_LINE_SOURCE_READS = {
    ("tools/outcome_measurement_recovery.py", "_source_subject_uncached"): (
        "its `_field` wraps `round_close._visible_fields`, which joins a Source "
        "label's continuation lines"
    ),
    ("tools/pre_admission_report.py", "pre_admission_blocked_report_errors"): (
        "writer-contract validator: a blocked Handoff Source must be the exact "
        "canonical tuple"
    ),
    ("tools/report_preflight.py", "source_errors"): (
        "writer-contract validator: Handoff Source and Source reports must equal "
        "the strict `_tuple` the report itself carries"
    ),
    ("tools/reader_adjudications.py", "read_reader_adjudications"): (
        "a validated one-line Verification-moment item; its path pattern reads "
        "backticked, bare and comma forms alike"
    ),
    ("tools/reader_adjudications.py", "historical_measurement_corrections"): (
        "a Goal `Source reports` item; its path pattern reads backticked, bare "
        "and comma forms alike"
    ),
    ("tools/reader_adjudications.py", "historical_adjudication_subject"): (
        "a Goal `Source reports` item; its path pattern reads backticked, bare "
        "and comma forms alike"
    ),
}
CENSUS_FILES = (
    "tools/*.py",
    "references/*.py",
    "tests/test_falsifiable_card_contract.py",
)


def _call_name(node: ast.Call) -> str | None:
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    if isinstance(node.func, ast.Name):
        return node.func.id
    return None


def _receiver(node: ast.Call) -> str | None:
    if not isinstance(node.func, ast.Attribute):
        return None
    value = node.func.value
    if isinstance(value, ast.Name):
        return value.id
    if isinstance(value, ast.Attribute):
        return value.attr
    return None


def _source_bearing(node: ast.AST, tainted: set[str]) -> bool:
    """Whether *node* evaluates to a raw Source value, not to something derived from it.

    A raw value is a Source label handed to a field reader, a call returning raw
    Source values, a name bound to one, an item of one, or one of those `or ""`.
    """
    if isinstance(node, ast.BoolOp):
        return any(_source_bearing(value, tainted) for value in node.values)
    if isinstance(node, ast.Subscript):
        if isinstance(node.slice, ast.Constant) and node.slice.value in SOURCE_LABELS:
            return True
        return _source_bearing(node.value, tainted)
    if isinstance(node, ast.Name):
        return node.id in tainted
    if isinstance(node, ast.Call):
        return _call_name(node) in RAW_SOURCE_CALLS or any(
            isinstance(argument, ast.Constant) and argument.value in SOURCE_LABELS
            for argument in node.args
        )
    return False


def _code_span_read(node: ast.Call) -> list[ast.AST]:
    """The arguments a code-span-only extraction reads, or nothing."""
    name = _call_name(node)
    if name not in {"findall", "finditer", "search", "match", "fullmatch"}:
        return []
    if _receiver(node) in CODE_SPAN_PATTERNS:
        return list(node.args)
    if (
        _receiver(node) == "re"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, str)
        and node.args[0].value.startswith("`")
    ):
        return list(node.args[1:])
    return []


def _scopes(tree: ast.Module) -> list[tuple[str, ast.AST]]:
    scopes: list[tuple[str, ast.AST]] = [("<module>", tree)]
    scopes.extend(
        (node.name, node)
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
    )
    return scopes


def _own_nodes(scope: ast.AST) -> list[ast.AST]:
    """Nodes of *scope*, without the bodies of the functions nested in it."""
    nodes: list[ast.AST] = []
    stack = list(ast.iter_child_nodes(scope))
    while stack:
        node = stack.pop()
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            if isinstance(node, ast.ClassDef):
                stack.extend(ast.iter_child_nodes(node))
            continue
        nodes.append(node)
        stack.extend(ast.iter_child_nodes(node))
    return nodes


def _tainted_names(nodes: list[ast.AST]) -> set[str]:
    tainted: set[str] = set()
    while True:
        before = len(tainted)
        for node in nodes:
            pairs: list[tuple[ast.AST, ast.AST]] = []
            if isinstance(node, ast.Assign):
                pairs = [(target, node.value) for target in node.targets]
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                pairs = [(node.target, node.value)]
            elif isinstance(node, ast.For | ast.comprehension):
                pairs = [(node.target, node.iter)]
            for target, value in pairs:
                if _source_bearing(value, tainted):
                    tainted.update(
                        sub.id for sub in ast.walk(target) if isinstance(sub, ast.Name)
                    )
        if len(tainted) == before:
            return tainted


def _is_source_line_literal(value: object) -> bool:
    return isinstance(value, str) and (
        "**Source:**" in value or r"\*\*Source:\*\*" in value
    )


def single_line_reads(root: Path) -> list[str]:
    """Unlisted Source labels handed to a reader that returns one physical line."""
    found: list[str] = []
    paths = sorted({path for pattern in CENSUS_FILES for path in root.glob(pattern)})
    for path in paths:
        relative = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for name, scope in _scopes(tree):
            if (relative, name) in SINGLE_LINE_SOURCE_READS:
                continue
            found.extend(
                f"{relative}:{node.lineno}"
                for node in _own_nodes(scope)
                if isinstance(node, ast.Call)
                and _call_name(node) in SINGLE_LINE_READERS
                and any(
                    isinstance(argument, ast.Constant)
                    and argument.value in SOURCE_LABELS
                    for argument in node.args
                )
            )
    return sorted(set(found))


def census(root: Path) -> tuple[list[str], list[str]]:
    """Code-span-only Source reads, and unlisted `**Source:**` line readers."""
    code_span: list[str] = []
    line_readers: list[str] = []
    paths = sorted({path for pattern in CENSUS_FILES for path in root.glob(pattern)})
    for path in paths:
        relative = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for name, scope in _scopes(tree):
            nodes = _own_nodes(scope)
            tainted = _tainted_names(nodes)
            for node in nodes:
                if not isinstance(node, ast.Call):
                    continue
                if (relative, name) != CANONICAL_GRAMMAR and any(
                    _source_bearing(argument, tainted)
                    for argument in _code_span_read(node)
                ):
                    code_span.append(f"{relative}:{node.lineno}")
                if (relative, name) not in SOURCE_LINE_READERS and any(
                    isinstance(argument, ast.Constant)
                    and _is_source_line_literal(argument.value)
                    for argument in node.args
                ):
                    line_readers.append(f"{relative}:{node.lineno}")
    return sorted(set(code_span)), sorted(set(line_readers))


class SourceFieldCensusTests(unittest.TestCase):
    def test_no_source_value_is_read_by_a_code_span_only_route(self) -> None:
        code_span, line_readers = census(ROOT)
        self.assertEqual([], code_span)
        self.assertEqual([], line_readers)

    def test_no_source_label_is_read_as_one_physical_line(self) -> None:
        self.assertEqual([], single_line_reads(ROOT))

    def test_the_single_line_census_sees_a_planted_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory)
            (planted / "tools").mkdir()
            (planted / "tools" / "planted.py").write_text(
                "def guide(text):\n"
                '    return _entries(_first_fields(text).get("Source") or "")\n'
                "def goal(text):\n"
                '    return goal_source_roots(_field(text, "Source reports"))\n'
                "def fine(text):\n"
                '    return source_field(text, "Source reports")\n',
                encoding="utf-8",
            )
            self.assertEqual(
                ["tools/planted.py:2", "tools/planted.py:4"],
                single_line_reads(planted),
            )

    def test_the_census_sees_each_divergent_shape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory)
            (planted / "tools").mkdir()
            (planted / "tools" / "planted.py").write_text(
                "def guide(text):\n"
                '    return BACKTICKED.findall(_field(text, "Source") or "")\n'
                "def report(text):\n"
                "    for value in standalone_sources(text):\n"
                "        yield BACKTICKED.findall(value)\n"
                "def roots(text):\n"
                '    declared = _field(text, "Source reports")\n'
                '    return re.findall(r"`([^`]+)`", declared)\n'
                "def card(lines):\n"
                '    return [line for line in lines if line.startswith("**Source:** ")]\n'
                "def fine(text):\n"
                '    return source_entries(_field(text, "Source"))\n',
                encoding="utf-8",
            )
            self.assertEqual(
                (
                    [
                        "tools/planted.py:2",
                        "tools/planted.py:5",
                        "tools/planted.py:8",
                    ],
                    ["tools/planted.py:10"],
                ),
                census(planted),
            )


class SourceFieldFormTests(unittest.TestCase):
    PATH_A = "docs/impl-guides/a-verify-report-20261128-1200.md"
    PATH_B = "docs/impl-guides/b-impl-report-20261128-1100.md"

    def test_every_written_form_of_a_path_tuple_reads_the_same(self) -> None:
        a, b = self.PATH_A, self.PATH_B
        for form in (
            f"**Source:** `{a}`, `{b}`\n",
            f"**Source:** {a}, {b}\n",
            f"**Source:** `{a}`,\n`{b}`\n",
            f"**Source:** {a},\n  {b}\n",
            f"- **Source:** `{a}`, `{b}`\n",
        ):
            with self.subTest(form=form):
                self.assertEqual(
                    (a, b),
                    round_close.source_field(f"# Guide\n\n{form}\n**Wave:** 1\n"),
                )

    def test_a_continuation_stops_at_the_next_field_and_at_a_blank_line(self) -> None:
        a = self.PATH_A
        self.assertEqual(
            (a,),
            round_close.source_field(f"**Source:** {a}\n**Generated:** `x`, `y`\n"),
        )
        self.assertEqual(
            (a,), round_close.source_field(f"**Source:** {a}\n\n- `docs/x.md`\n")
        )
        self.assertEqual((), round_close.source_field("# No source\n"))

    def test_progress_and_goal_readers_join_a_wrapped_source(self) -> None:
        a, b = self.PATH_A, self.PATH_B
        text = (
            f"# Guide\n\n**Source:** {a},\n  {b}\n\n**Source reports:** `{a}`,\n`{b}`\n"
        )
        self.assertEqual([[a, b]], list(round_close._source_tuples(text)))
        self.assertEqual(
            [f"`{a}`, `{b}`"], round_close._visible_fields(text, "Source reports")
        )
        self.assertEqual((a, b), round_close.source_field(text, "Source reports"))

    def test_progress_and_resume_read_one_grammar(self) -> None:
        value = f"{self.PATH_A}, {self.PATH_B}"
        self.assertEqual(
            list(round_close.source_entries(value)), round_close._entries(value)
        )
        self.assertEqual(
            round_close.source_entries(value), round_close.goal_source_roots(value)
        )


CLASS_SOURCE = "docs/audits/class-report.md"
CLASS_REPORT = f"""# Code review

## Findings

| ID | Area | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| CR-01 | 1 | med. | `src/a.py` | Class: readers share one grammar; sweep: `git grep -n x -- src`; instances: 2 | fix |
| CR-02 | 1 | med. | `src/c.py` | Class: writers share one grammar; sweep: `git grep -n y -- src`; instances: 1 | fix |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `{CLASS_SOURCE}#CR-01` | readers | `git grep -n x -- src` | 2 instances: `src/a.py`, `src/b.py`; target: 0 |
| `{CLASS_SOURCE}#CR-02` | writers | `git grep -n y -- src` | 1 instances: `src/c.py`; target: 0 |
"""


class CardSourceFormTests(unittest.TestCase):
    """A card's Source refs read as `finding_guard` reads them, in every form."""

    def guide(self, source_lines: str) -> str:
        return (
            "# Guide\n\n## Cards\n\n### IMPL-1: one\n\n"
            f"{source_lines}\n**Wave:** 1\n\n#### Scope\n- Files: `src/a.py`\n\n"
            "#### Definition of Done\n- done\n"
        )

    def test_every_written_card_source_form_names_its_refs(self) -> None:
        one, two = f"{CLASS_SOURCE}#CR-01", f"{CLASS_SOURCE}#CR-02"
        for form in (
            f"**Source:** `{one}`, `{two}`",
            f"**Source:** {one}, {two}",
            f"**Source:** `{one}`,\n`{two}`",
            f"**Source:** `{CLASS_SOURCE}#{{CR-01,CR-02}}`",
            f"**Source:** `{one}`, `#CR-02`",
            f"**Source:** `{one}`\n**Source:** `{two}`",
        ):
            with self.subTest(form=form):
                cards = report_preflight._guide_cards(self.guide(form))
                self.assertEqual([(one, two)], [card.sources for card in cards])

    def test_a_wrapped_or_grouped_class_source_cannot_escape_its_card_check(
        self,
    ) -> None:
        for form in (
            f"**Source:** `docs/audits/other.md#CR-09`,\n`{CLASS_SOURCE}#CR-01`",
            f"**Source:** `{CLASS_SOURCE}#{{CR-01,CR-02}}`",
            f"**Source:** {CLASS_SOURCE}#CR-01",
        ):
            with self.subTest(form=form):
                errors = report_preflight.class_card_errors(
                    self.guide(form), {CLASS_SOURCE: CLASS_REPORT}
                )
                self.assertIn(
                    f"IMPL-1: Scope omits src/b.py from {CLASS_SOURCE}#CR-01", errors
                )


class PacketCardSourceFormTests(unittest.TestCase):
    """A protected context packet reads a card's Source as `finding_guard` does."""

    def setUp(self) -> None:
        helper = packet_tests.LosslessContextPacketTests()
        helper.setUp()
        self.addCleanup(helper.tearDown)
        self.helper = helper

    def included(self, card_source: str) -> tuple[str, list[str]]:
        helper = self.helper
        helper.write(
            "docs/impl-guides/guide.md",
            packet_tests.GUIDE.replace(
                "**Source:** `docs/audits/source.md#OP-01`", card_source
            ),
        )
        helper.git("add", "docs/impl-guides/guide.md")
        helper.git("commit", "-qm", "card source form")
        commit = helper.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(helper.root, commit, [helper.request])
        return str(decision["decision"]), sorted(
            selection["ref"]
            for selection in decision.get("coverage", {}).get("included", [])
            if "#OP-" in selection["ref"]
        )

    def test_a_bare_card_source_packets_its_finding(self) -> None:
        self.assertEqual(
            ("packet", ["docs/audits/source.md#OP-01"]),
            self.included("**Source:** docs/audits/source.md#OP-01"),
        )

    def test_a_grouped_card_source_fails_closed_to_a_full_read(self) -> None:
        # The packet's own cross-reference scan refuses a grouped token: the
        # packet degrades to a full read of the originals, never a silent drop.
        self.assertEqual(
            ("full-read", []),
            self.included("**Source:** `docs/audits/source.md#{OP-01}`"),
        )


OLD = "docs/impl-guides/old-impl-guide-20261128-1000.md"
OLD_IMPL = "docs/impl-guides/old-impl-guide-20261128-1000-impl-report-20261128-1100.md"
HEAD = "docs/impl-guides/old-impl-guide-20261128-1000-verify-report-20261128-1200.md"
REPLAN = (
    "docs/impl-guides/old-impl-guide-20261128-1000-verify-report-20261128-1200"
    "-impl-guide-20261128-1300.md"
)


class TargetIVReplanFirstPassTests(redispatch.RedispatchFixture):
    """End to end: a target-IV replan guide's first wave prepares from a bare Source.

    The first pass of a target-IV replan is fed by the verification report the
    guide's Source names, before the guide has any verification of its own:

        wave_driver.py prepare <guide> <N> <base> --execution-budget <request>
            --verification <head> --cards <wave N's cards>

    with the request's `feedback` set to that same `<head>`.
    """

    def replan(self, source: str) -> Path:
        folder = self.root / "docs" / "impl-guides"
        folder.mkdir(parents=True, exist_ok=True)
        (self.root / OLD).write_text(
            "# Old guide\n\n## Cards\n\n### IMPL-1: one\n\n"
            "**Source:** `docs/audits/r.md#CR-01`\n\n#### Scope\n- Files: `src/a.py`\n"
        )
        (self.root / HEAD).write_text(
            f"# Verification report\n\n**Source:** `{OLD}`, `{OLD_IMPL}`, `none`\n\n"
            "## Verification moment\n"
            f"- **Impl guide:** `{OLD}`\n- **Implementation report:** `{OLD_IMPL}`\n"
            "- **Previous verification-chain head:** `none`\n\n"
            "## Card verification\n\n| Card | Status |\n|---|---|\n"
            f"| `{OLD}#IMPL-1` | partial |\n\n"
            "## Findings\n\n| ID | Class | Severity | Card | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|\n"
            f"| IV-01 | regression | med. | `{OLD}#IMPL-1` | broke. Reach: a | fix |\n\n"
            f"## Handoff\n- Source: `{OLD}`, `{OLD_IMPL}`, `none`\n- Scope: `IV-01`\n"
            "- State: verified\n- Evidence: uncommitted\n- Next: none\n"
        )
        body = LAUNCHABLE_GUIDE.replace(
            "**Wave:** ", f"**Source:** {HEAD}#IV-01\n**Wave:** "
        )
        guide = self.root / REPLAN
        guide.write_text(
            f"**Parent cycle:** `cycle.md`\n**Source:** {source}\n\n{body}"
        )
        (self.root / "cycle.md").write_text(f"# Cycle\n\n**First guide:** `{OLD}`\n")
        self.commit()
        return guide

    def prepare(self, guide: Path, **arguments: object) -> dict[str, object]:
        runs = tempfile.TemporaryDirectory()
        self.addCleanup(runs.cleanup)
        return wave_driver.prepare(
            claude_catalogue=self.model_catalogue,
            root=self.root.resolve(),
            guide=guide.resolve(),
            wave=1,
            base=self.git("rev-parse", "HEAD"),
            records_root=Path(runs.name).resolve() / "records",
            run_id="wave1",
            **arguments,  # type: ignore[arg-type]
        )

    def first_wave(self, source: str) -> list[tuple[str, ...]]:
        guide = self.replan(source)
        self.prepare(
            guide,
            execution_budget=self.request(feedback=HEAD),
            verification=HEAD,
            cards=("IMPL-1", "IMPL-2"),
        )
        return [
            (row[0], row[1], row[4], row[6])
            for row in inner_redispatch._rows(self.ledger.read_text())
        ]

    def test_a_bare_source_replan_prepares_its_first_wave(self) -> None:
        self.assertEqual(
            [(REPLAN, HEAD, "planned", "Agent 1,Agent 2")], self.first_wave(HEAD)
        )

    def test_a_backticked_source_replan_prepares_the_same_first_wave(self) -> None:
        self.assertEqual(
            [(REPLAN, HEAD, "planned", "Agent 1,Agent 2")], self.first_wave(f"`{HEAD}`")
        )

    def test_a_bare_source_resolves_the_initial_first_pass_feedback(self) -> None:
        guide = self.replan(HEAD)
        self.assertEqual(
            HEAD,
            wave_driver._initial_target_iv_feedback(
                self.root,
                guide,
                guide.read_text(),
                {"feedback": "initial", "record": "ledger.md"},
            ),
        )


class BareSourceReplanResumeTests(unittest.TestCase):
    """`round_close.py resume` follows a target-IV replan whose Source is bare."""

    def setUp(self) -> None:
        helper = round_close_base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root

    def bare(self, paths: dict[str, str]) -> None:
        guide = self.root / paths["g1"]
        guide.write_text(
            guide.read_text().replace(
                f"**Source:** `{paths['v5']}`", f"**Source:** {paths['v5']}", 1
            )
        )
        subprocess.run(
            ["git", "-C", str(self.root), "commit", "-qa", "--amend", "--no-edit"],
            check=True,
        )

    def resume(self, guide: str, verification: str) -> dict[str, object]:
        with patch.object(round_close, "validate_record_bytes", return_value=[]):
            return round_close.resume_machine(
                root=self.root,
                guide=guide,
                verification=verification,
                ledger=self.helper.ledger,
            )[1]

    def test_resume_admits_a_bare_source_replans_first_attempt(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        self.bare(paths)
        result = self.resume(paths["g1"], paths["v5"])
        self.assertEqual(
            ("implement", 5, 6, 6),
            tuple(
                result[key]
                for key in ("phase", "spent_rounds", "round_bound", "next_attempt")
            ),
        )

    def test_a_bare_source_replan_still_retires_its_predecessor_head(self) -> None:
        paths = build_replan_history(self.helper)
        self.bare(paths)
        with self.assertRaisesRegex(
            round_close.RoundCloseError, "already starts the replan guide"
        ):
            self.resume(paths["g0"], paths["v5"])

    def test_progress_reads_the_same_bare_source(self) -> None:
        paths = build_replan_history(self.helper)
        self.bare(paths)
        self.assertEqual(
            [paths["v5"]],
            [
                entry
                for named in round_close._source_tuples(
                    (self.root / paths["g1"]).read_text()
                )
                for entry in named[:1]
            ][:1],
        )


if __name__ == "__main__":
    unittest.main()
