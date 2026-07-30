"""Hold every over-threshold function in `lineage/` to the stays-whole criterion.

The function-length rule has now been broken twice in the same way, and both
times by the same mechanism rather than by anyone disagreeing with it.  v4's
finding 11 named five functions; the card that closed it bound only some of
them.  v5's IMPL-7 then bound the four that remained, all four held, and the
round *after* it grew a fifth past the threshold — invisibly, because the rule
lived in a list of four names measured at one ref, and a list cannot notice a
member it never had.  `cli.parser`'s docstring had meanwhile asserted "it is the
one function in `lineage/` over the 150-line threshold", which the fifth
function silently falsified in shipped code.

So the rule is stated here as a criterion over a set this module *derives*, and
never as a set of names:

    a function in `lineage/` at or over the threshold is either split at a
    named seam, or declares on its own docstring's summary line that it
    stays whole.

Nothing below hard-codes which functions are over the threshold.  `ast` answers
that against the source at the moment the test runs, so a sixth function is
caught the first time the suite runs after it grows, and a function that gets
split simply leaves the set with no test to update.  The failure message prints
the derived set, because the useful information at that moment is *which*
function crossed.

Two things this deliberately does not do.  It does not live in `lineage/`: it
checks a convention about the source, not runtime behaviour, and a new
`lineage/*.py` module would also make `tests/test_claude_md_enumerations.py`
demand a `CLAUDE.md` edit for a file that ships no capability.  And it does not
try to judge whether a justification is *good* — no test can.  It checks that a
decision was recorded at the symbol, which is the part a reader needs and the
part that was missing.
"""

from __future__ import annotations

import ast
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LINEAGE_PACKAGE = REPO_ROOT / "lineage"

# Inherited from `docs/audits/code-review-report-v4.md` finding 11 and carried
# through v5's IMPL-7; this module restates it rather than choosing it.  Naming
# it in two places (here and in `cli.parser`'s docstring) is not the drift this
# file exists to stop: a policy constant does not change when the code changes,
# whereas "there is one function over it" was a measurement of the tree and went
# stale on the next commit that touched an unrelated file.
#
# It is also not an arbitrary round number against this codebase.  Measured over
# the 260 functions in `lineage/`, the lengths just below the line are 147, 146,
# 142 and 132: the threshold sits above the package's ordinary ceiling, so it
# separates genuine outliers instead of cutting through the body of the
# distribution.  Lowering it to 130 would put four more functions under review
# for being ordinary; raising it to 200 would have caught neither of the two
# functions this rule was actually written about.
FUNCTION_LENGTH_THRESHOLD = 150

# The phrase a stays-whole decision is written with.  `cli.parser` already used
# it as its docstring summary line before this check existed, so the marker is
# the project's own wording rather than a new ceremony bolted onto it.
#
# It is required on the *summary line* — the first line of the docstring — and
# nowhere else, which is not fussiness.  The first draft of this check searched
# the whole docstring, and the mutation probe caught it immediately: `cli.parser`
# is also where the rule is written down, so its explanatory prose quotes this
# very phrase, and the quotation satisfied the search.  Deleting the real
# declaration from the summary line changed nothing and the check still passed.
# That is this project's recorded "a cross-reference satisfies an unscoped pin"
# failure, arriving inside the marker instead of inside a test assertion.  The
# summary line is where a reader looks for a declaration and where prose about
# the rule never lands, so scoping to it separates the two for good.
STAYS_WHOLE_MARKER = "Deliberately left whole"


def over_threshold_functions(package: Path) -> dict[str, int]:
    """Map ``module:function`` to its line span for every function at or over the threshold.

    The span is ``end_lineno - lineno + 1`` — the measure every previous round
    reported, so the figures in the audits remain comparable with these.  It
    counts the signature and the docstring, which is deliberate: a reader
    scrolling the function pays for those lines too.
    """

    found: dict[str, int] = {}
    for path in sorted(package.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            span = node.end_lineno - node.lineno + 1 if node.end_lineno else 0
            if span >= FUNCTION_LENGTH_THRESHOLD:
                found[f"{path.name}:{node.name}"] = span
    return found


def unjustified_functions(package: Path) -> dict[str, int]:
    """The over-threshold functions whose docstring summary line declares no stays-whole decision.

    Only the summary line counts.  See ``STAYS_WHOLE_MARKER`` for why: a search
    over the whole docstring is satisfied by prose that merely quotes the rule,
    which is how the first version of this check passed a mutation it should
    have failed.
    """

    justified: set[str] = set()
    for path in sorted(package.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            summary = (ast.get_docstring(node) or "").strip().splitlines()
            if summary and STAYS_WHOLE_MARKER in summary[0]:
                justified.add(f"{path.name}:{node.name}")
    return {
        name: span
        for name, span in over_threshold_functions(package).items()
        if name not in justified
    }


class FunctionLengthCriterionTests(unittest.TestCase):
    """The criterion, over the set derived from `lineage/` at test time."""

    def test_every_over_threshold_function_records_a_stays_whole_decision(self) -> None:
        offenders = unjustified_functions(LINEAGE_PACKAGE)
        self.assertEqual(
            offenders,
            {},
            "these functions in `lineage/` are at or over the "
            f"{FUNCTION_LENGTH_THRESHOLD}-line threshold and declare no decision at the "
            f"symbol: {offenders}. Either split at a named seam, or open the function's "
            f"own docstring with a summary line containing {STAYS_WHOLE_MARKER!r} and "
            "argue below it why splitting would cost more than it buys.",
        )

    def test_the_derived_set_is_read_from_the_source_not_assumed_empty(self) -> None:
        """A rule over an empty set proves nothing, so assert the walker sees the package.

        This is the guard against the failure mode where `over_threshold_functions`
        silently stops finding anything — a bad glob, a moved package, a parse
        that raises and gets swallowed — and the criterion test then passes for
        the wrong reason.  It asserts the walker reached real code without
        naming which functions it found, so a split or a growth changes nothing
        here.
        """

        modules = sorted(LINEAGE_PACKAGE.glob("*.py"))
        self.assertGreater(len(modules), 1, "the `lineage/` package was not found")
        total = 0
        for path in modules:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            total += sum(
                isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
                for node in ast.walk(tree)
            )
        self.assertGreater(total, 100, "the AST walk found implausibly few functions")


class FunctionLengthCriterionMechanismTests(unittest.TestCase):
    """The criterion against synthetic packages, so the check is provably not vacuous.

    `lineage/` currently satisfies the rule, which means the criterion test
    above would also pass if the rule had been written wrongly.  These three
    cases pin the mechanism itself: it fires on an unjustified long function,
    stays silent once the marker is added, and does not fire on a short one.
    """

    def _package(self, source: str) -> Path:
        directory = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, directory, True)
        (directory / "scratch.py").write_text(source, encoding="utf-8")
        return directory

    @staticmethod
    def _long_function(docstring: str, *, body_lines: int) -> str:
        body = "\n".join(f"    value_{index} = {index}" for index in range(body_lines))
        return f'def grown():\n    """{docstring}"""\n\n{body}\n    return value_0\n'

    def test_an_over_threshold_function_without_the_marker_is_reported(self) -> None:
        package = self._package(
            self._long_function("Says nothing about staying whole.", body_lines=200)
        )
        offenders = unjustified_functions(package)
        self.assertIn("scratch.py:grown", offenders)
        self.assertGreaterEqual(
            offenders["scratch.py:grown"], FUNCTION_LENGTH_THRESHOLD
        )

    def test_the_same_function_passes_once_it_records_the_decision(self) -> None:
        package = self._package(
            self._long_function(
                f"{STAYS_WHOLE_MARKER}. It is one flat table.", body_lines=200
            )
        )
        self.assertIn("scratch.py:grown", over_threshold_functions(package))
        self.assertEqual(unjustified_functions(package), {})

    def test_a_function_under_the_threshold_needs_no_marker(self) -> None:
        package = self._package(self._long_function("Short enough.", body_lines=10))
        self.assertEqual(over_threshold_functions(package), {})
        self.assertEqual(unjustified_functions(package), {})

    def test_quoting_the_marker_in_the_body_does_not_count_as_declaring_it(
        self,
    ) -> None:
        """The defect the mutation probe found, pinned so it cannot come back.

        A function that only *discusses* the rule — as `cli.parser`'s docstring
        now does, since it is where the rule is written down — must still be
        reported.  The first version of this check searched the whole docstring
        and was therefore satisfied by the quotation, which made the marker
        unfalsifiable at the one symbol that most needed it.
        """

        docstring = (
            "Summary line that declares nothing.\n\n"
            f"    Body prose explaining that a long function may say {STAYS_WHOLE_MARKER}\n"
            "    on its summary line to record the decision.\n    "
        )
        package = self._package(self._long_function(docstring, body_lines=200))
        offenders = unjustified_functions(package)
        self.assertIn(
            "scratch.py:grown",
            offenders,
            "a docstring that merely quotes the marker in its body was accepted as a "
            "declaration; the marker must be read from the summary line only",
        )


if __name__ == "__main__":
    unittest.main()
