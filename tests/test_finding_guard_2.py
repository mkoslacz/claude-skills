from __future__ import annotations

import io
import sys
import tempfile
import unicodedata
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch


from tests.gate_scope import (
    E2E_LEVEL,
    PROSE_CONTRACT_SUBJECT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
    gate_scope_load_tests,
    test_level,
)

from tests.test_finding_guard import (
    _FindingGuardSupport,
    ABBREVIATED_SOURCE_GUIDE,
    AMBIGUOUS_SOURCE_GUIDE,
    CANONICAL_PRE_ADMISSION_FIXTURE,
    COLUMN_ZERO_FENCE_WITH_INNER_MARKER,
    CONSCIOUSLY_OPEN_SCOPE_GUIDE,
    CROSS_GUIDE_REVERIFIED_ABBREVIATED,
    CROSS_GUIDE_REVERIFIED_BARE,
    CROSS_GUIDE_REVERIFIED_EXACT,
    DECIDABLE_SOURCE,
    DECISION_ROW,
    DISCHARGE_GUIDE,
    DISCHARGE_ROW,
    DISCHARGE_VERIFICATION,
    DOUBLE_DOWNGRADE,
    EFFECT_ROWS,
    EFFECT_ROW_ONE,
    EFFECT_ROW_TWO,
    EFFECT_ROW_WITH_LITERAL_BARS,
    EFFECT_SOURCE,
    GUARD,
    identity,
    GUIDE,
    GUIDE_B,
    IMPLEMENTATION,
    IV_ROW_BARE_ID,
    IV_ROW_FULL_REF,
    IV_ROW_GROUPED,
    IV_ROW_MENTION_IN_PROSE,
    IV_ROW_REF_INSIDE_A_SENTENCE,
    IV_ROW_TRAILING_PERIOD,
    LANDED_ROW,
    LEGACY_EFF_DECISION,
    LEGACY_EFF_DECISION_ROW,
    LEGACY_EFF_GUIDE,
    LEGACY_EFF_SOURCE,
    MIXED_GUIDE_SINGLE_DOWNGRADE,
    NON_IV_ROW_NAMING_THE_CARD,
    ONE_DECISION,
    ONE_DISCHARGE,
    ONE_LANDED,
    OUTCOME_FINDINGS,
    OUTSIDE_MENTION,
    QUOTED_DECISION,
    QUOTED_EFFECTS,
    REGRESSION_ROW,
    REVERIFIED,
    ROOT,
    ROWLESS_FINDINGS,
    SCOPE_MISMATCH_GUIDE,
    SOLE_CARD_ROW,
    SOURCE,
    TAB_FENCE,
    TWO_CARD_GUIDE_A,
    TWO_DECISIONS,
    VERIFICATION,
    VERIFIED,
    VERIFIED_ONE_CARD,
    VERIFIED_THREE_CARDS,
    ZERO_CARD_CYCLE_PLAN,
    ZERO_CARD_NON_PLAN,
    git_call_sites,
    visible,
)


load_tests = gate_scope_load_tests()


# OP-01 (`…-1233-inline-repair-and-opus-high.md`): one finding naming `pkg/mod.py`,
# with the exact ref its `landed` row and its `Inline-repair:` trailer cite.
INLINE_SOURCE = """# Inline repair source

## Findings
| ID | Severity | Problem |
|---|---|---|
| {finding} | low | `VALUE_1` in `pkg/mod.py` is wrong |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/inline.md#{finding}` | `VALUE_1` | `python3 -c "from pkg import mod; print(mod.VALUE_1)"` | 1 |

## Handoff
- Source: `operator request`
- Scope: `{finding}`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""
INLINE_TEST = (
    "def test_value_0():\n    value = 0\n    expected = 0\n    assert value == expected\n"
    + "".join(f"# Fixture line {number}\n" for number in range(17))
)
INLINE_ADDED_TEST = INLINE_TEST + "\n\ndef test_value_1():\n    pass\n"
INLINE_REFUSED = "an Inline-repair commit outside its bound"


def inline_module(changed: range = range(0)) -> str:
    """`pkg/mod.py`, with every `VALUE_n` in ``changed`` moved by 100."""
    return "".join(f"VALUE_{n} = {100 + n if n in changed else n}\n" for n in range(24))


@test_level(E2E_LEVEL)
class FindingGuardTestsShard2(_FindingGuardSupport, unittest.TestCase):
    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_info_string_of_only_whitespace_opens_a_fence(self) -> None:
        """The empty-info edge case, in both roles.

        Trailing whitespace after a marker is an empty info string, so the line
        opens exactly as a bare marker does — and closes exactly as one does,
        since the closer rule reads the same stripped info.
        """
        for pad in (" ", "   ", "\t", " \t "):
            with self.subTest(pad=pad):
                self.assertEqual(
                    visible(
                        f"```{pad}", "## Card verification", f"```{pad}", "## Handoff"
                    ),
                    ["## Handoff"],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_widening_an_info_string_never_moves_a_line_from_quoted_to_live(
        self,
    ) -> None:
        """The corpus sweep's property, reduced to an executable invariant.

        Measured over the 444 tracked `*.md` at this commit, 91,611 lines:
        the rule carrying the delimitation lookahead and the rule without it
        move **0 lines in either direction**, quoted→live or live→quoted. The
        counting rule is stated because the number is meaningless without it —
        each of a file's N lines is live or quoted under each rule, and the
        delta is the count of *positions* whose answer changed. Counting
        *values* instead (set or multiset difference over the returned line
        strings) is what made the previous round's 1,742 and an independent
        re-measurement's 1,780 both honest and both unreproducible: a document
        repeating `|---|---|` makes the total depend on how many duplicates
        land on each side of the boundary.

        Zero is evidence rather than a shrug because of the census behind it:
        the corpus holds 55 empty-info candidates, 176 one-token ones, exactly
        1 multi-token candidate — and that one carries an inline backtick, so
        CommonMark's own info-string rule refuses it under both rules — and 0
        files that end inside an unclosed fence. The two rules can only
        disagree on a *clean* multi-token candidate, of which the corpus has
        none, which is why deleting the lookahead reparses nothing that ships.

        The sweep itself is a report; this is the part of it a regression can
        fail. A file is not needed — the property is about the function.
        """
        document = [
            "# Report",
            "",
            "```markdown",
            "## Card verification",
            "| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |",
            "```",
            "",
            "## Findings",
            "| CR-01 | critical | real |",
        ]
        widened = [
            line + " example" if line == "```markdown" else line for line in document
        ]

        self.assertEqual(visible(*widened), visible(*document))
        self.assertNotIn("## Card verification", visible(*widened))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_indented_closer_must_still_match_and_be_long_enough(self) -> None:
        """The other rule the widening had to leave alone.

        A shorter run, or the other fence character, closes nothing — so a
        `~~~` line inside an indented four-backtick fence leaves the quoted
        rows quoted rather than reopening the document mid-block.
        """
        block = [
            "      ````markdown",
            "      ## Card verification",
            "      ~~~",
            "      ```",
            "      | `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
            "      ````",
            "## Handoff",
        ]

        self.assertEqual(visible(*block), ["## Handoff"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_closer_indented_past_its_opener_is_content_not_a_closer(self) -> None:
        """The closer is bound to its opener: a marker past the tolerance is content.

        Widening the opener to any indentation widened the *closer* with it,
        because one pattern served both roles. A marker indented four or more
        spaces then terminated a fence opened at column 0, so the tail of a
        document a renderer shows entirely quoted parsed as live lifecycle
        state — CR-01's own invariant failing in the opposite direction, and
        silently: the identical document was rejected before that change and
        closed a real critical finding after it. CommonMark allows a closing
        fence at most three columns of indentation, measured here from the
        opener's own column, and past that the line is literal content.

        The class is every indentation past the tolerance and both markers,
        not the one reported reproduction. The trailing column-0 marker is what
        makes the fixture bite: with the bound reverted the indented marker
        closes, the quoted row becomes visible, and the *real* closer opens a
        second fence that swallows `## Handoff` — a different visible set
        either way round.
        """
        self.assertEqual(
            visible("```markdown", "    ```", "## Card verification"),
            [],
        )

        for marker in ("```", "~~~"):
            for indent in range(4, 13):
                with self.subTest(marker=marker, indent=indent):
                    block = [
                        f"{marker}markdown",
                        "## Card verification",
                        f"{' ' * indent}{marker}",
                        "| `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                        marker,
                        "## Handoff",
                    ]
                    self.assertEqual(visible(*block), ["## Handoff"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_tab_indented_marker_cannot_close_a_column_zero_fence(self) -> None:
        """Four columns is four columns however it is spelled.

        The bound is measured in columns, so a leading tab — four columns in
        CommonMark — is refused as a closer for a column-0 fence exactly as four
        spaces are. Reading the pad as a character count would let one
        indentation pass in its tab spelling and fail in its space spelling,
        which is the same rule reading two ways and the same silent closure
        reachable through the cheaper spelling.
        """
        for marker in ("```", "~~~"):
            for pad in ("\t", " \t", "\t\t", "\t   "):
                with self.subTest(marker=marker, pad=pad):
                    block = [
                        f"{marker}markdown",
                        f"{pad}{marker}",
                        "## Card verification",
                        marker,
                        "## Handoff",
                    ]
                    self.assertEqual(visible(*block), ["## Handoff"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_list_item_fence_closes_at_its_container_content_column(self) -> None:
        """The paired negative for `IV-01`: a legitimate list-item fence still closes.

        The closer is bounded by the *container*, so a fence opened three
        columns deep inside a list item is closed by a marker at the item's own
        content column and everything after it is live again. Without this half
        the container rule could be satisfied by never closing anything, which
        would strand every list-item fence open and swallow the rest of each
        such document.

        The sweep is over the closer's indent inside the item, and the assertion
        is the pair: the quoted table never survives, and the Handoff below the
        item always does.
        """
        for marker in ("```", "~~~"):
            for indent in (2, 3, 4, 5):
                with self.subTest(marker=marker, indent=indent):
                    block = [
                        "- Copy this:",
                        "",
                        f"  {marker}markdown",
                        "  ## Card verification",
                        "  | `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                        f"{' ' * indent}{marker}",
                        "",
                        "## Handoff",
                    ]
                    shown = visible(*block)

                    self.assertNotIn("  ## Card verification", shown)
                    self.assertIn("## Handoff", shown)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_tab_indented_block_is_quoted_like_its_space_spelling(self) -> None:
        """Indentation is whitespace, not spaces, and a tab is four columns.

        `^ *` matched spaces only, so a tab-indented block stayed fully visible
        and a quoted `## Card verification` table indented with a tab parsed as
        live rows — byte-for-byte the CR-01 observable, at an indentation
        character the pattern did not cover. A leading tab is four columns, so
        each of these documents is one indented code block and the space
        spelling of the same width must give the same answer. Mixed pads are in
        the class because they are what real editors emit.
        """
        self.assertEqual(
            visible("\t```markdown", "\t## Card verification", "\t```"),
            [],
        )

        for marker in ("```", "~~~"):
            for pad in ("\t", "\t\t", "\t ", " \t", "  \t", "\t  ", "\t\t \t"):
                with self.subTest(marker=marker, pad=pad):
                    block = [
                        f"{pad}{marker}markdown",
                        f"{pad}## Card verification",
                        f"{pad}| `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                        f"{pad}{marker}",
                    ]
                    self.assertEqual(visible(*block), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_column_zero_quote_survives_an_indented_marker_inside_it(self) -> None:
        """The same bound end to end: a wholly quoted document closes no card.

        The control at three columns is a legal closer, so the identical rows go
        live there. That is what proves the quoted half is measuring the closer
        bound rather than the column-anchored heading regexes — the trap this
        subject has already produced twice.
        """
        for marker in ("```", "~~~"):
            for indent in (4, 5, 8, 12):
                with (
                    self.subTest(marker=marker, indent=indent),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    self.write(
                        root,
                        "docs/impl-guides/quote.md",
                        COLUMN_ZERO_FENCE_WITH_INNER_MARKER.format(
                            pad=" " * indent, marker=marker
                        ),
                    )

                    artifact = GUARD.parse_artifact(
                        root, root / "docs/impl-guides/quote.md"
                    )

                    self.assertEqual(artifact.verifications, {})
                    self.assertTrue(artifact.active)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/impl-guides/control.md",
                COLUMN_ZERO_FENCE_WITH_INNER_MARKER.format(pad="   ", marker="```"),
            )

            control = GUARD.parse_artifact(root, root / "docs/impl-guides/control.md")

            self.assertEqual(
                control.verifications,
                {identity("docs/impl-guides/guide.md#IMPL-01"): "verified"},
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_tab_indented_quote_closes_nothing(self) -> None:
        """The tab half end to end, with its own unquoted control.

        The control removes the pad and the two marker lines and nothing else:
        the identical rows then register as a real verification, so the quoted
        half is measuring the indentation rather than an inert fixture.

        The visible-line assertion carries the same weight it does for the
        space spelling — an indented block is inert for the column-anchored
        reason too, so `verifications == {}` alone would hold with no quoting
        at all.
        """
        for marker in ("```", "~~~"):
            for pad in ("\t", "\t\t", " \t", "\t "):
                with (
                    self.subTest(marker=marker, pad=pad),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    document = TAB_FENCE.format(pad=pad, marker=marker)
                    self.write(root, "docs/impl-guides/quote.md", document)

                    artifact = GUARD.parse_artifact(
                        root, root / "docs/impl-guides/quote.md"
                    )
                    visible = GUARD._drop_quoted(*GUARD._read_markdown(document))

                    self.assertEqual(artifact.verifications, {})
                    self.assertTrue(artifact.active)
                    self.assertEqual(
                        [line for line in visible if "IMPL-01" in line],
                        [],
                        "a row of the quoted block survived",
                    )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            unquoted = (
                TAB_FENCE.format(pad="", marker="```")
                .replace("```markdown\n", "")
                .replace("```\n", "")
            )
            self.write(root, "docs/impl-guides/control.md", unquoted)

            control = GUARD.parse_artifact(root, root / "docs/impl-guides/control.md")

            self.assertEqual(
                control.verifications,
                {identity("docs/impl-guides/guide.md#IMPL-01"): "verified"},
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_without_a_base_guards_against_git_head(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("immutable", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_without_a_base_warns_outside_a_git_work_tree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("guards were skipped", result.stderr)
            self.assertTrue(result.stdout.startswith("finding guard: ok"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_without_a_base_warns_in_a_repository_without_commits(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("guards were skipped", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_fast_on_a_nonexistent_root(self) -> None:
        """A typo'd `--root` must not fall through to a hollow `ok`.

        Before this fix `check --root /nonexistent` printed the no-HEAD
        warning and `ok (0 findings, 0 cards)` at exit 0 — a CI typo silently
        disabled the whole gate.
        """
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "does-not-exist"

            result = self.run_guard(missing, "check")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(missing.resolve()), result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_fails_fast_on_a_nonexistent_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "does-not-exist"

            result = self.run_guard(missing, "open")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(missing.resolve()), result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_fast_when_root_is_a_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            file_root = Path(directory) / "not-a-directory.md"
            file_root.write_text("fixture\n", encoding="utf-8")

            result = self.run_guard(file_root, "check")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(file_root.resolve()), result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_fails_fast_when_root_is_a_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            file_root = Path(directory) / "not-a-directory.md"
            file_root.write_text("fixture\n", encoding="utf-8")

            result = self.run_guard(file_root, "open")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(file_root.resolve()), result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_an_explicit_empty_base_instead_of_a_hollow_ok(
        self,
    ) -> None:
        """CR-07: `--base ""` must not read as "no base" and disable every Git guard.

        Same tampered-artifact fixture as
        `test_check_without_a_base_guards_against_git_head`. Before the fix,
        `if base:` treated `""` as falsy (skipping `guard_changes` entirely)
        while `base is None` was also false (`args.base is not None`), so the
        no-HEAD warning was skipped too — a fully silent hollow
        `ok (1 findings, 0 cards, 1 open)` at exit 0, even though a healthy
        default `--base` on the same tree reports the tampered artifact as an
        immutability ERROR at exit 1.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )

            result = self.run_guard(root, "check", "--base", "")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("--base", result.stderr)
            self.assertNotIn("finding guard: ok", result.stdout)
            self.assertNotIn("guards were skipped", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_a_whitespace_only_base(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check", "--base", "   ")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("--base", result.stderr)
            self.assertNotIn("finding guard: ok", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_also_rejects_an_explicit_empty_base(self) -> None:
        """The validation guards the argument itself, not just `check`'s path.

        `open` never defaults `--base`, but an explicit empty value reaches
        the same `if base:` fold as `check` and deserves the same rejection
        rather than a silently skipped `guard_changes` call.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "open", "--base", "")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("--base", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_the_probed_cr06_payload_and_creates_no_file(
        self,
    ) -> None:
        """CR-06: `--base=--output=<file>` must never reach `git` as a bare
        revision. Probed on the tampered-artifact fixture: before this fix
        the payload made `git diff` write `<file>` via its own `--output`
        option and the guard still printed a hollow
        `ok (1 findings, 0 cards, 1 open)` at exit 0, where a healthy
        `--base HEAD` on the same tree gives the immutability ERROR at exit
        1. The leading-dash rejection now refuses it before `analyze` or any
        `git` call runs at all, so both the exit code and the marker file's
        absence are part of the contract.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )
            marker = Path(directory) / "pwned_by_finding_guard"

            result = self.run_guard(root, "check", f"--base=--output={marker}")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ERROR: --base must not start with '-'", result.stderr)
            self.assertFalse(marker.exists())
            self.assertNotIn("finding guard: ok", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_a_base_starting_with_a_single_dash(self) -> None:
        """The CLASS, not the one probed string: any leading `-` is refused,
        not only the `--output=…` shape CR-06 happened to measure.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check", "--base=-x")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ERROR: --base must not start with '-'", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_a_bare_double_dash_base(self) -> None:
        """The other end of the same class: a leading `--` is refused too."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check", "--base=--")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ERROR: --base must not start with '-'", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_rejects_an_option_shaped_base_too(self) -> None:
        """The validation guards the argument itself, matching the CR-07 shape.

        `open` never defaults `--base`, but an explicit option-shaped value
        reaches the same parse-time check as `check` and deserves the same
        rejection.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "open", "--base=--output=/tmp/x")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ERROR: --base must not start with '-'", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_reports_a_base_that_does_not_resolve_to_a_commit(self) -> None:
        """The single `git rev-parse --verify` resolution in `main` is what
        reports this — not the later, less specific `cannot compare with …`
        message `_changed_paths` used to be the first call site to reach.
        A non-dash ref that is simply wrong (typo, deleted branch) must fail
        just as clearly as an option-shaped one, from the same place.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")

            result = self.run_guard(root, "check", "--base", "nonexistent-ref-xyz")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("does not resolve to a commit", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_accepts_a_relative_ref_as_an_explicit_base(self) -> None:
        """Control: a real ref shaped like `HEAD~3` must still resolve and run.

        The rejection targets the option shape, not revisions in general —
        the DoD requires this alongside the class of refusals above.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")
            self.write(root, "notes.txt", "a\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "two")
            self.write(root, "notes.txt", "b\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "three")

            result = self.run_guard(root, "check", "--base", "HEAD~2")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(result.stdout.startswith("finding guard: ok"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_accepts_a_branch_name_as_an_explicit_base(self) -> None:
        """Control: a real branch name must still resolve and run."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")
            self.git(root, "branch", "feature")

            result = self.run_guard(root, "check", "--base", "feature")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(result.stdout.startswith("finding guard: ok"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_changed_paths_refuses_to_let_an_option_shaped_base_reach_diff_as_an_option(
        self,
    ) -> None:
        """`_changed_paths` must be safe on its own, independent of `main`'s
        parse-time check — it is called directly by other tests in this
        module, and any future caller could do the same.

        Measured against a copy of this module with `--end-of-options`
        removed from this call site: the same `base` wrote the marker file
        via `git diff`'s own `--output` option and returned an empty
        changed set at "success" — the CR-06 shape one level under the CLI.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            marker = Path(directory) / "pwned_diff_direct"

            changed, errors = GUARD._changed_paths(root, f"--output={marker}")

            self.assertFalse(marker.exists())
            self.assertEqual(changed, set())
            self.assertTrue(errors)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_active_at_ref_refuses_to_let_an_option_shaped_base_reach_show_as_an_option(
        self,
    ) -> None:
        """The `_active_at_ref` sibling of the test above.

        `_git(root, "show", f"{base}:{path}")` concatenates `base` and
        `path` into one argument, so a successful exploit here writes to
        `<base-without-its-"--output="-prefix>:<path>`. Measured against a
        copy of this module with `--end-of-options` removed from this call
        site: that combined file was created and the call still returned
        `(False, [])`, the same silent "not active" a caller cannot tell
        apart from a path that was genuinely absent at `base`.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "flat.md", "content\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add flat file")
            marker = Path(directory) / "pwned_show_direct"
            combined = Path(f"{marker}:flat.md")

            active, _errors = GUARD._active_at_ref(
                root, f"--output={marker}", "flat.md"
            )

            self.assertFalse(active)
            self.assertFalse(combined.exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_resolve_base_reports_a_ref_that_does_not_exist(self) -> None:
        """Unit-level cousin of the CLI test above, for `_resolve_base` itself."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")

            resolved, errors = GUARD._resolve_base(root, "nonexistent-ref-xyz")

            self.assertIsNone(resolved)
            self.assertTrue(
                any("does not resolve to a commit" in error for error in errors)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_resolve_base_resolves_a_real_ref_to_its_commit_object(self) -> None:
        """The control half: a real ref resolves to the commit it names."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")
            expected = self.git(root, "rev-parse", "HEAD").stdout.strip()

            resolved, errors = GUARD._resolve_base(root, "HEAD")

            self.assertEqual(errors, [])
            self.assertEqual(resolved, expected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_still_warns_on_an_existing_empty_directory_outside_git(
        self,
    ) -> None:
        """An existing, merely empty directory is not a typo — keep warn+ok(0)."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "empty"
            root.mkdir()

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("guards were skipped", result.stderr)
            self.assertTrue(result.stdout.startswith("finding guard: ok"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_success_line_reports_the_open_count(self) -> None:
        """OP-01: every save runs `check`, so its success line carries the count.

        Open-work visibility must not depend on a human remembering `open` or
        a wrap-up. This fixture also exercises the no-HEAD warning path — the
        success line still carries the count outside a Git work tree.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "finding guard: ok (2 findings, 2 cards, 1 open)", result.stdout
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_success_line_reports_zero_open(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "finding guard: ok (2 findings, 2 cards, 0 open)", result.stdout
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_without_a_base_stays_a_pure_derivation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )

            result = self.run_guard(root, "open")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertIn("open findings: 2 / 2", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_clean_subdirectory_root_passes_and_reaches_every_artifact(self) -> None:
        """`IV-01`/`IV-03`: the state a repository is normally in.

        Nothing is written after the commit — which is the whole point, and the
        gap that let this ship. All three existing subdirectory tests dirty the
        tree first, so `changed` was never empty, the changed half of the reach
        set always carried the artifacts, and the tracked half being emptied by
        a double prefix strip had nowhere to show.

        On a clean tree `changed` *is* empty, so `tracked` is the only input
        left. `git ls-files` under `git -C <root>` already prints
        `--root`-relative paths; passing it through `_under_root` stripped the
        prefix a second time and dropped every path, so a healthy repository
        hard-failed the non-vacuity rule with a false diagnosis and stopped
        `open-threads/SKILL.md`'s per-root `check`.

        The work-tree-root run on byte-identical content is the control: both
        layouts must report the same three counts, which is what makes this an
        assertion about the namespace rather than about the fixture. Every one
        of the three is namespace-independent by construction — `IV-12` split
        the single reach ratio into visited/Git-visible/discovered, and a number
        that differed between the two layouts would break this equality for a
        reason unrelated to the double strip.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            from_the_top = self.run_guard(root, "check", "--base", "HEAD")

        with tempfile.TemporaryDirectory() as directory:
            work_tree = Path(directory)
            root = self.nested_verified_round(work_tree, VERIFIED)

            from_below = self.run_guard(root, "check", "--base", "HEAD")

            prefix, prefix_errors = GUARD._worktree_prefix(root)
            tracked, tracked_errors = GUARD._tracked_artifacts(root)

        self.assertEqual(from_the_top.returncode, 0, from_the_top.stderr)
        self.assertEqual(from_below.returncode, 0, from_below.stderr)
        self.assertIn(
            "3 artifacts in scope, 3 Git-visible, 0 changed since the base",
            from_the_top.stdout,
        )
        self.assertEqual(from_below.stdout, from_the_top.stdout)

        # The mechanism, not just the symptom: the prefix is real and the
        # tracked set is already on the other side of it. Asserting this is what
        # stops the test from passing again if someone "fixes" the reach count
        # by dropping the non-vacuity rule instead of the double strip.
        self.assertEqual((prefix_errors, tracked_errors), ([], []))
        self.assertEqual(prefix, "base/project/")
        self.assertEqual(
            tracked,
            {
                "docs/audits/review.md",
                "docs/impl-guides/guide.md",
                "docs/impl-guides/verify.md",
            },
        )
        self.assertEqual(GUARD._under_root(tracked, prefix), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_subdirectory_root_reports_the_same_downgrade_error(self) -> None:
        """v12 CR-03: the two guards that compared nothing must compare again.

        `git diff` and `git status` print repository-root-relative paths and
        `_discover` prints `--root`-relative ones, so below the work-tree root
        the namespaces never intersected: `current.get(path)` was `None` for
        every changed artifact and the silent-downgrade guard found nothing to
        say. The immutability guard kept firing, which is why the failure was
        partial and survived two audits.

        Measured before the fix: `--root base/project` printed
        `ok (0 findings, 0 cards, 0 open)` and exited 0 on byte-identical
        content that exits 1 from the top. The assertion is the *same string*
        from both layouts, not merely a non-empty error list.
        """
        expected = [
            "docs/impl-guides/reverify.md: downgrades verified "
            + identity("docs/impl-guides/guide.md#IMPL-01")
            + "; reopening a verified card "
            "requires an IV finding row naming it"
        ]

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)

            from_the_top = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))

        with tempfile.TemporaryDirectory() as directory:
            root = self.nested_verified_round(Path(directory), VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)

            from_below = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))

        self.assertEqual(from_the_top, expected)
        self.assertEqual(from_below, expected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_subdirectory_root_still_demands_a_complete_handoff(self) -> None:
        """The second guard the namespace mismatch silenced.

        A changed artifact carrying lifecycle rows and no complete Handoff is
        the shape `CR-05` makes routine, and from a subdirectory root it was
        reported as `ok`.
        """
        loose = SOURCE.split("## Handoff")[0]
        expected = ["docs/audits/loose.md: lifecycle rows require a complete Handoff"]

        with tempfile.TemporaryDirectory() as directory:
            root = self.nested_verified_round(Path(directory), VERIFIED)
            self.write(root, "docs/audits/loose.md", loose)

            errors = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))

        self.assertEqual(errors, expected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_subdirectory_root_still_refuses_a_tampered_committed_artifact(
        self,
    ) -> None:
        """The half that already worked must survive the normalisation.

        `_active_at_ref` reads `git show <base>:<path>`, which resolves
        repository-root-relative — so normalising the changed set into
        `--root`'s namespace has to put the prefix back before that call. Get
        this wrong in the other direction and the *only* guard that used to fire
        from a subdirectory stops firing, trading one silent half for another.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = self.nested_verified_round(Path(directory), VERIFIED)
            self.write(
                root,
                "docs/audits/review.md",
                SOURCE.replace("first", "rewritten after commit"),
            )

            errors = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))

        self.assertEqual(
            errors,
            [
                "docs/audits/review.md: committed lifecycle artifact is "
                "immutable; write a new file"
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_base_comparison_that_reached_no_artifact_is_refused(self) -> None:
        """The class, not the third input: a vacuous comparison cannot print `ok`.

        v10 `CR-20` (a typo'd `--root`) and v11 `CR-07` (an empty `--base`) were
        each closed by refusing one specific value, which is precisely why
        `CR-03` reached the same hollow-`ok` state by a route nobody had
        enumerated. This fixture reaches it by a *fourth* route the namespace
        fix does not touch: artifacts Git ignores. `ls-files` lists none,
        `status` hides them, `diff` sees nothing — so every Git-backed guard
        runs against an empty set while four active artifacts sit on disk.
        Before this rule that state printed `ok` and exited 0.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            (root / ".gitignore").write_text("docs/\n", encoding="utf-8")
            self.git(root, "add", ".gitignore")
            self.git(root, "commit", "-qm", "ignore the docs tree")
            self.complete_fixture(root)

            result = self.run_guard(root, "check", "--base", "HEAD")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("reached none of the 4 lifecycle artifacts", result.stderr)
            self.assertNotIn("finding guard: ok", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_partially_reached_corpus_is_refused_and_names_the_gap(self) -> None:
        """`IV-13`/`IV-15`: `compared 1 of 4` was an observed state nothing failed on.

        Both numbers were already computed and already printed on the `ok`
        line, so an operator reading CI saw green while an artifact in the
        graph sat exempt from the immutability, silent-downgrade and Handoff
        guards. The threshold moves from zero to a shortfall; the mechanism
        does not move at all.

        Three routes, none exotic — a symlinked artifact directory, a filename
        Git normalises differently from the filesystem, and an artifact tree
        Git partially ignores. The third one reached this branch all along and
        the message described it as one of the other two (`IV-14`); it is that
        finding's own reproduction. Each is asserted with the unreached path in
        the message, because the count alone does not say which artifact went
        unchecked.

        The normalisation route is run under both `core.precomposeunicode`
        settings. That option is macOS-only, and the fixture that leaned on it
        exercised nothing at all where it is unset (`IV-03`) — so the cause is
        now constructed and the sweep proves it fires either way rather than
        reasoning that it would.

        The **cause list is asserted against the routes**, both directions:
        every route names the clause the message gives it, and the clauses the
        routes cover must be exactly `PARTIAL_REACH_CAUSES`. A cause added
        without a route fails on the set comparison; a route added without a
        cause fails on the index; and emptying the tuple fails on both.
        """
        causes = GUARD.PARTIAL_REACH_CAUSES
        routes = (
            (
                "symlinked directory",
                self.symlinked_audit_directory,
                "reached only 1 of the 2",
                "docs/audits/review.md",
                causes[0],
            ),
            (
                "NFD filename, precomposing Git",
                lambda root: self.nfd_named_artifact(root, "true"),
                "reached only 2 of the 3",
                unicodedata.normalize("NFD", "docs/audits/przegląd.md"),
                causes[1],
            ),
            (
                "NFD filename, core.precomposeunicode unset",
                lambda root: self.nfd_named_artifact(root, "false"),
                "reached only 2 of the 3",
                unicodedata.normalize("NFD", "docs/audits/przegląd.md"),
                causes[1],
            ),
            (
                "partially ignored tree",
                self.partially_ignored_artifact,
                "reached only 2 of the 3",
                unicodedata.normalize("NFC", "docs/audits/przegląd.md"),
                causes[2],
            ),
        )
        for name, build, reach, unreached, cause in routes:
            with (
                self.subTest(route=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                build(root)

                result = self.run_guard(root, "check", "--base", "HEAD")

                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(reach, result.stderr)
                self.assertIn(unreached, result.stderr)
                self.assertIn(cause, result.stderr)
                self.assertNotIn("finding guard: ok", result.stdout)

        self.assertEqual(
            {cause for *_, cause in routes},
            set(causes),
            "the partial-reach message names a cause no route here reaches, or "
            "a route here reaches a cause the message does not name",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_artifact_this_round_just_wrote_is_reached(self) -> None:
        """The refusal must not fire on every round's own new report.

        A report written during the round is untracked, so `ls-files` misses
        it — but `status --untracked-files=all` reports it, which puts it in
        `changed`, which reaches it. Staged-but-uncommitted is the same. If
        this were not so, the coverage check would refuse the ordinary act of
        writing a report, and the first operator to hit it would relax the rule
        back to nothing.

        The two states differ in exactly one of the three counts `IV-12` split
        apart, and that difference is the point: an untracked report is
        Git-visible only once it is staged, so `git_visible` moves 2 -> 3 while
        `visited` stays 1 and `discovered` stays 3. Reach is full in both, which
        is what keeps the rule silent.
        """
        for name, stage, git_visible in (("untracked", False, 2), ("staged", True, 3)):
            with (
                self.subTest(state=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.init_git(root)
                self.write(root, "docs/audits/review.md", SOURCE)
                self.write(root, "docs/impl-guides/guide.md", GUIDE)
                self.git(root, "add", ".")
                self.git(root, "commit", "-qm", "committed round")
                self.write(root, "docs/impl-guides/verify.md", VERIFIED)
                if stage:
                    self.git(root, "add", "docs/impl-guides/verify.md")

                result = self.run_guard(root, "check", "--base", "HEAD")

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(
                    f"3 artifacts in scope, {git_visible} Git-visible, "
                    "1 changed since the base",
                    result.stdout,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_diff_relative_no_longer_empties_the_changed_set(self) -> None:
        """`IV-09`: the hole the previous round pinned, now closed at its call site.

        `diff.relative=true` is a documented, commonly-set Git config that makes
        `git diff --name-only` print cwd-relative paths — and under
        `git -C <root>` the cwd *is* `--root`, so below the work-tree root
        `_under_root` stripped a prefix that was no longer there, every path
        was dropped, and the changed half emptied. `ls-files` is unaffected, so
        the tracked half held reach at `C == T` and the partial-reach rule saw
        nothing: a committed artifact rewritten between `--base` and `HEAD`
        passed with exit 0.

        This test used to pin that hole and said, in as many words, that it
        should be replaced by the assertion of the fix the day one landed. The
        fix is `--no-relative` on the diff call, which makes the namespace a
        property of the call rather than of the operator's configuration, so
        the assertion is now the *same* outcome from both settings rather than
        a difference between them.

        The fixture is the shape that reaches the diff half at all: a committed
        rewrite measured against an earlier base on a clean tree, so `status`
        contributes nothing. Measured before the fix, the `true` cell returned
        exit 0 and `compared 3 of 3` while every other cell of the 2x2 reported
        the immutability error.
        """
        for relative in ("false", "true"):
            with (
                self.subTest(diff_relative=relative),
                tempfile.TemporaryDirectory() as directory,
            ):
                work_tree = Path(directory)
                root = self.nested_verified_round(work_tree, VERIFIED)
                self.write(
                    root, "docs/audits/review.md", SOURCE.replace("first", "rewritten")
                )
                self.git(work_tree, "add", ".")
                self.git(work_tree, "commit", "-qm", "rewrite a committed artifact")
                self.git(work_tree, "config", "diff.relative", relative)

                result = self.run_guard(root, "check", "--base", "HEAD~1")

                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(
                    "docs/audits/review.md: committed lifecycle artifact is "
                    "immutable; write a new file",
                    result.stderr,
                )
                self.assertNotIn("finding guard: ok", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_repository_with_no_artifacts_compares_zero_and_stays_ok(self) -> None:
        """Zero compared is legitimate when there is nothing to compare.

        The non-vacuity rule reads *reached versus discovered*, not a bare zero,
        so an empty repository is not collateral damage. Without this case the
        rule would be a refusal of the ordinary, and the first operator to hit
        it would relax it back to nothing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            (root / "README.md").write_text("# nothing here\n", encoding="utf-8")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "no artifacts")

            result = self.run_guard(root, "check", "--base", "HEAD")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "0 artifacts in scope, 0 Git-visible, 0 changed since the base",
                result.stdout,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_names_what_the_base_comparison_reached(self) -> None:
        """`ok` is never bare: the run says what it compared.

        A gate that compared nothing and a gate that compared everything and
        found nothing printed the same nine words. They no longer do, and the
        no-base case says so in its own words rather than reporting a zero that
        would read as a finding.

        `IV-12` is why the clause carries three numbers instead of one ratio.
        This fixture is committed and clean, so the comparison loop visits
        nothing — and the retired wording called that `compared 3 of 3 artifacts
        against the base`, a sentence about Git visibility that read as a claim
        about work performed. The assertion below is the whole line rather than
        a substring precisely so a future edit cannot quietly drop the visited
        number back out of it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            compared = self.run_guard(root, "check", "--base", "HEAD")

            self.assertEqual(compared.returncode, 0, compared.stderr)
            self.assertIn(
                "finding guard: ok (2 findings, 2 cards, 0 open); 3 artifacts in "
                "scope, 3 Git-visible, 0 changed since the base",
                compared.stdout,
            )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)

            skipped = self.run_guard(root, "check")

            self.assertEqual(skipped.returncode, 0, skipped.stderr)
            self.assertIn("; base comparison skipped", skipped.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_namespace_mismatch_is_not_reportable_as_success(self) -> None:
        """`IV-12`: the class the reach rule was credited with closing, reopened.

        The card that added `_reach_error` demanded the class be made
        "unrepresentable as success", and it was not. Reintroduce the v12
        `CR-03` mismatch — `_under_root` neutralised to the identity, so the
        changed set keeps the repository-root prefix the rewrite exists to strip
        — with a **tracked, modified** artifact carrying a downgrade of a
        verified card, and the shipped code returned `[]` with `compared` at
        `(3, 3)`. A full-looking count, exit 0, and both the silent-downgrade
        and immutability guards comparing nothing.

        `tracked` is why the reach rule cannot see it: on any healthy tree it is
        full, so `reachable` stays at `C == T` however empty the changed half
        is. Reading the changed half against Git's own repository-root output
        instead is what makes the mismatch a refusal rather than a number.

        The un-neutralised control below is not decoration. Without it this
        passes on a `_namespace_error` that refuses every tree, which is the
        failure mode a guard written against a mutation is most likely to have.
        """

        def run(neutralise: bool) -> tuple[list[str], GUARD.Compared]:
            root = self.nested_verified_round(Path(directory), VERIFIED)
            self.write(root, "docs/impl-guides/verify.md", REVERIFIED)
            analysis = GUARD.analyze(root)
            if neutralise:
                with patch.object(
                    GUARD, "_under_root", lambda paths, prefix: set(paths)
                ):
                    errors = GUARD.guard_changes(root, "HEAD", analysis)
            else:
                errors = GUARD.guard_changes(root, "HEAD", analysis)
            assert analysis.compared is not None
            return errors, analysis.compared

        with tempfile.TemporaryDirectory() as directory:
            mismatched, mismatched_counts = run(True)

        self.assertEqual(len(mismatched), 1, mismatched)
        self.assertIn("not in --root's namespace", mismatched[0])
        self.assertIn("docs/impl-guides/verify.md", mismatched[0])
        self.assertEqual(mismatched_counts.visited, 0)

        with tempfile.TemporaryDirectory() as directory:
            reached, reached_counts = run(False)

        # The control proves the refusal is about the mismatch and not about
        # this tree: the same edit, un-neutralised, reaches the artifact and the
        # guards it was hiding from fire on their own terms.
        self.assertNotIn(
            "not in --root's namespace", " ".join(reached), " ".join(reached)
        )
        self.assertTrue(
            any("immutable; write a new file" in error for error in reached), reached
        )
        self.assertEqual(reached_counts.visited, 1)

        # Git visibility is identical in both, which is exactly why it could
        # never carry this: only the visited half moved.
        self.assertEqual(mismatched_counts.git_visible, reached_counts.git_visible)
        self.assertEqual(
            (mismatched_counts.git_visible, mismatched_counts.discovered), (3, 3)
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_namespace_check_names_both_directions_and_stays_silent_when_it_agrees(
        self,
    ) -> None:
        """The invariant read directly, on the three inputs it is defined over.

        `_namespace_error` compares the artifacts Git reported changed — read out
        of the raw, repository-root-relative output — against the ones the
        comparison visited after `_under_root`. Two ways to disagree and both are
        named: a path that should have been visited and was not (`dropped`,
        the v12 `CR-03` shape) and one visited that Git never reported
        (`invented`, which the real rewrite cannot produce and which is therefore
        unreachable through `guard_changes` — asserting it here is what stops
        that half of the message from being untested prose).

        The empty prefix is a separate case rather than a lucky pass: with no
        prefix `_under_root` is the identity, so the identity this reads is
        vacuous and saying so beats a check that can never fail.
        """
        discovered = {"docs/audits/a.md", "docs/audits/b.md"}
        a_path, b_path = sorted(discovered)
        raw = {f"base/project/{a_path}"}

        self.assertEqual(
            GUARD._namespace_error(discovered, raw, {a_path}, "base/project/"),
            [],
        )
        self.assertEqual(GUARD._namespace_error(discovered, raw, set(), ""), [])

        dropped = GUARD._namespace_error(discovered, raw, set(), "base/project/")
        self.assertEqual(len(dropped), 1, dropped)
        self.assertIn(f"dropped: {a_path}", dropped[0])
        self.assertNotIn("invented", dropped[0])

        invented = GUARD._namespace_error(
            discovered, raw, {a_path, b_path}, "base/project/"
        )
        self.assertEqual(len(invented), 1, invented)
        self.assertIn(f"invented: {b_path}", invented[0])
        self.assertNotIn("dropped", invented[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_when_the_prefix_lookup_times_out(self) -> None:
        """Call site seven honours the `_git` invariant: a timeout is an error.

        The prefix decides which namespace every changed path is compared in.
        Reading a wedged `rev-parse --show-prefix` as "no prefix" would restore
        the exact defect this round fixed, and would do it silently — the run
        would print `ok` from a subdirectory root again.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = self.nested_verified_round(Path(directory), VERIFIED)

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("--show-prefix")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git rev-parse timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_when_the_tracked_listing_times_out(self) -> None:
        """Call site eight, and the reason it cannot fail open.

        `ls-files` is the only input that distinguishes "compared nothing
        because nothing changed" from "compared nothing because nothing was
        reachable". A wedged listing read as an empty one would turn every
        clean-tree run into the vacuity error — loud, and therefore the safe
        direction — but it is still an answer nobody gave, so it is an error.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("ls-files")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git ls-files timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_under_root_drops_a_path_from_the_other_namespace(self) -> None:
        """The rewrite itself, including what it refuses to carry over.

        A repository-root-relative path outside the prefix names no artifact
        `_discover` produced, so keeping it would put a foreign-namespace string
        into a set every downstream guard reads as `--root`-relative — the
        original defect with the sign flipped.
        """
        paths = {
            "base/project/docs/audits/review.md",
            "elsewhere/docs/audits/other.md",
        }

        under_root = next(
            path.removeprefix("base/project/")
            for path in paths
            if path.startswith("base/project/")
        )
        self.assertEqual(GUARD._under_root(paths, "base/project/"), {under_root})
        self.assertEqual(GUARD._under_root(paths, ""), paths)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_reopening_verification_that_emits_no_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(
                errors,
                [
                    (
                        "docs/impl-guides/reverify.md"
                        + ": downgrades verified "
                        + identity("docs/impl-guides/guide.md#IMPL-01")
                        + "; reopening a verified card requires an IV finding row naming it"
                    )
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_treats_blocked_as_a_downgrade_of_a_verified_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("| failed |", "| blocked |"),
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertTrue(
                any("downgrades verified" in error for error in errors), errors
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_treats_partial_as_a_downgrade_of_a_verified_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("| failed |", "| partial |"),
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(
                errors,
                [
                    (
                        "docs/impl-guides/reverify.md"
                        + ": downgrades verified "
                        + identity("docs/impl-guides/guide.md#IMPL-01")
                        + "; reopening a verified card requires an IV finding row naming it"
                    )
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_partial_downgrade_carrying_an_iv_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("| failed |", "| partial |")
                .replace("## Handoff", REGRESSION_ROW)
                .replace("#{IMPL-01,IMPL-02}`", "#{IMPL-01,IMPL-02}`, `IV-01`"),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_treats_not_checked_as_an_abstention_not_a_downgrade(self) -> None:
        """Canonical pre-admission `not checked` contradicts nothing.

        Requiring one would force an honest partial-coverage report to invent a
        regression it did not observe.  The paired `blocked` test above remains
        intentionally red without an IV row: only the pre-admission Card outcome
        is `not checked`; Handoff State being `blocked` must not broaden this
        exception to ordinary semantic failures.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("| failed |", "| not checked |"),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_canonical_pre_admission_report_clears_both_guards_in_one_run(
        self,
    ) -> None:
        """`OP-18`, end to end on the real report body rather than an `Artifact`.

        The design half already admits `not checked` in the outcome vocabulary and
        excludes it from `_silent_downgrades`. What no test ran was the whole
        canonical form — marker, missing coordinate, launch call, empty
        `## Probe results`, canonical samples, `blocked` Handoff — through the
        admission validator and this guard in one run, with the closure a committed
        `verified` round already recorded still standing afterwards. Adding
        `"not checked"` to `_silent_downgrades`' downgrade set reddens this test, not
        only the unit above.
        """
        # IMPL-5 (round-12 package) split these two into the report-reader's own
        # second shard.
        from tests.test_report_content_contract_2 import (
            pre_admission_blocked_report_errors,
            verification_admission_report_errors,
        )

        text = CANONICAL_PRE_ADMISSION_FIXTURE.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "verified round")
            self.assertEqual(GUARD.open_findings(GUARD.analyze(root)), [])

            self.write(root, "docs/impl-guides/reverify.md", text)
            analysis = GUARD.analyze(root)

            self.assertEqual(pre_admission_blocked_report_errors(text), [])
            self.assertEqual(verification_admission_report_errors(text), [])
            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])
            # The abstention closes nothing and reopens nothing: the two findings the
            # committed round verified stay out of the open set.
            self.assertEqual(GUARD.open_findings(analysis), [])

            blocked = text.replace("| not checked |", "| blocked |")
            self.write(root, "docs/impl-guides/reverify.md", blocked)
            downgraded = GUARD.analyze(root)

            self.assertEqual(downgraded.errors, [])
            self.assertEqual(
                GUARD.guard_changes(root, "HEAD", downgraded),
                [
                    f"docs/impl-guides/reverify.md: downgrades verified "
                    f"{identity('docs/impl-guides/guide.md#')}{card}; reopening a verified card "
                    "requires an IV finding row naming it"
                    for card in ("IMPL-01", "IMPL-02")
                ],
            )
            self.assertIn(
                "pre-admission blocked Card verification outcomes are not all "
                "`not checked`",
                pre_admission_blocked_report_errors(blocked),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_new_verification_repairing_a_committed_partial(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, REVERIFIED.replace("| failed |", "| partial |"))
            self.write(root, "docs/impl-guides/reverify.md", VERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_reopening_verification_carrying_an_iv_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("## Handoff", REGRESSION_ROW).replace(
                    "#{IMPL-01,IMPL-02}`", "#{IMPL-01,IMPL-02}`, `IV-01`"
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_downgrade_whose_findings_cover_only_one_card(self) -> None:
        """A finding row for one regression must not license a second one.

        Lifting the guard whenever any finding row existed was narrower than
        the invariant: the uncovered card closed silently under the optimistic
        union. Each downgraded card must be named by the findings section.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", DOUBLE_DOWNGRADE)
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    (
                        "docs/impl-guides/reverify.md"
                        + ": downgrades verified "
                        + identity("docs/impl-guides/guide.md#IMPL-02")
                        + "; reopening a verified card requires an IV finding row naming it"
                    )
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_downgrade_whose_findings_name_every_card(self) -> None:
        """One card as a full `path#IMPL-nn` ref, the other as a bare ID."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                DOUBLE_DOWNGRADE.replace(
                    IV_ROW_FULL_REF, f"{IV_ROW_FULL_REF}\n{IV_ROW_BARE_ID}"
                ).replace("`IV-01`", "`IV-01`, `IV-02`"),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_bare_id_downgrade_spanning_two_guides(self) -> None:
        """CR-32: a bare `IMPL-01` row must not license two guides' cards at once.

        `guideA.md#IMPL-01` and `guideB.md#IMPL-01` are different cards that
        share a card ID unique only within its own guide. A single bare-ID
        finding row cannot name one without silently also covering the
        other's regression — both must be flagged.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.two_guide_verified_round(root)
            self.write(
                root, "docs/impl-guides/reverify.md", CROSS_GUIDE_REVERIFIED_BARE
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    (
                        "docs/impl-guides/reverify.md"
                        + ": downgrades verified "
                        + identity("docs/impl-guides/guideA.md#IMPL-01")
                        + "; reopening a verified card requires an IV finding row naming it by exact ref — a bare ID collides across the guides this report downgrades"
                    ),
                    (
                        "docs/impl-guides/reverify.md"
                        + ": downgrades verified "
                        + identity("docs/impl-guides/guideB.md#IMPL-01")
                        + "; reopening a verified card requires an IV finding row naming it by exact ref — a bare ID collides across the guides this report downgrades"
                    ),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_multi_guide_downgrade_named_by_exact_refs(self) -> None:
        """The same cross-guide downgrade passes once each card has its own exact ref."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.two_guide_verified_round(root)
            self.write(
                root, "docs/impl-guides/reverify.md", CROSS_GUIDE_REVERIFIED_EXACT
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_single_guide_downgrade_via_bare_id_beside_another_guide(
        self,
    ) -> None:
        """A bare ID still covers a downgrade confined to a single guide.

        `guideB.md#IMPL-01` is reaffirmed `verified`, not downgraded, in the
        same report, so the downgraded set stays single-guide and the bare
        `IMPL-01` row keeps working — the new rule keys off which cards are
        actually downgraded, not every guide the report happens to mention.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.two_guide_verified_round(root)
            self.write(
                root, "docs/impl-guides/reverify.md", MIXED_GUIDE_SINGLE_DOWNGRADE
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_counts_a_grouped_findings_ref_for_every_listed_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                DOUBLE_DOWNGRADE.replace(IV_ROW_FULL_REF, IV_ROW_GROUPED),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_ignores_a_card_mention_outside_the_findings_section(self) -> None:
        """Only `## Findings` carries a regression; prose elsewhere does not."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("## Handoff", OUTSIDE_MENTION).replace(
                    "#{IMPL-01,IMPL-02}`", "#{IMPL-01,IMPL-02}`, `IV-01`"
                ),
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    (
                        "docs/impl-guides/reverify.md"
                        + ": downgrades verified "
                        + identity("docs/impl-guides/guide.md#IMPL-01")
                        + "; reopening a verified card requires an IV finding row naming it"
                    )
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_incidental_in_prose_mention_does_not_license_a_downgrade(self) -> None:
        """The probed defect: a row about an unrelated typo closed a regression.

        `| IV-01 | low | README.md:1 | unrelated typo; mentions IMPL-01 only in
        passing |` was the whole licence — collection unioned refs and bare IDs
        over the *whole row*, so any incidental mention anywhere in it counted.
        `check` exited 0 and `open` listed only the typo; the `verified` →
        `failed` regression simply vanished.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            self.assert_downgrade_rejected(
                root, self.reverification_with_rows(IV_ROW_MENTION_IN_PROSE)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_ref_inside_a_sentence_is_not_a_naming_cell(self) -> None:
        """The far side of the boundary this card had to decide.

        An exact ref carries no more authority than a bare ID when it sits
        inside a sentence: the cell has to *be* the name. The near side — the
        same ref alone in a cell with a trailing period — is asserted by
        `test_a_naming_cell_with_a_trailing_period_still_licenses_a_downgrade`.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            self.assert_downgrade_rejected(
                root, self.reverification_with_rows(IV_ROW_REF_INSIDE_A_SENTENCE)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_non_iv_finding_row_does_not_license_a_downgrade(self) -> None:
        """The `IV-` prefix the contract always required and nothing checked.

        Probed with `CR-99` in place of `IV-01`: the downgrade passed exactly as
        before, so the documented "`IV-nn` row" requirement was not enforced at
        all. The row here names the card in its own cell, so only the prefix
        rule can reject it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            self.assert_downgrade_rejected(
                root,
                self.reverification_with_rows(
                    NON_IV_ROW_NAMING_THE_CARD, scope="`CR-99`"
                ),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_naming_cell_with_a_trailing_period_still_licenses_a_downgrade(
        self,
    ) -> None:
        """A cell may end a sentence and still be a name, and must keep working.

        The narrowing has to reject prose without rejecting ordinary
        punctuation, or the next report writes a legitimate `IV-nn` row that
        the guard refuses for a full stop.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                self.reverification_with_rows(IV_ROW_TRAILING_PERIOD),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_naming_cell_holds_the_card_and_nothing_else(self) -> None:
        """The rule itself, one cell at a time.

        A cell names the cards left once every ref and bare ID is removed from
        it and no word character remains — so backticks, bold, a trailing
        period and punctuation between two refs are all still naming, and any
        surviving prose is not. This pins the boundary independently of the
        report-level assertions above, which is where a future widening would
        show up first.

        An HTML comment and a strikethrough span are stripped, marker and
        content together, before the residue is read — so an ID hidden inside
        either contributes nothing, and a cell that pairs a real ref with a
        comment still licenses via the real ref alone.
        """
        naming = {
            "`docs/impl-guides/guide.md#IMPL-01`": {
                identity("docs/impl-guides/guide.md#IMPL-01")
            },
            "docs/impl-guides/guide.md#IMPL-01": {
                identity("docs/impl-guides/guide.md#IMPL-01")
            },
            "`docs/impl-guides/guide.md#IMPL-01`.": {
                identity("docs/impl-guides/guide.md#IMPL-01")
            },
            "**`docs/impl-guides/guide.md#IMPL-01`**": {
                identity("docs/impl-guides/guide.md#IMPL-01")
            },
            "`docs/impl-guides/guide.md#{IMPL-01,IMPL-02}`": {
                identity("docs/impl-guides/guide.md#IMPL-01"),
                identity("docs/impl-guides/guide.md#IMPL-02"),
            },
            "IMPL-01": {"IMPL-01"},
            "`IMPL-01`": {"IMPL-01"},
            "IMPL-01, IMPL-02": {"IMPL-01", "IMPL-02"},
            "IMPL-01 + IMPL-02": {"IMPL-01", "IMPL-02"},
            "IMPL-01 <!-- was IMPL-00 -->": {"IMPL-01"},
        }
        for cell, expected in naming.items():
            with self.subTest(cell=cell):
                self.assertEqual(GUARD._naming_mentions(cell), expected)

        for cell in (
            "unrelated typo; mentions IMPL-01 only in passing",
            "the fix for `docs/impl-guides/guide.md#IMPL-01` did not hold",
            "`docs/impl-guides/guide.md#IMPL-01` regressed",
            "IMPL-01 regressed",
            "see IMPL-01",
            "holistic / IMPL-01",
            "<!-- IMPL-01 -->",
            "~~IMPL-01~~",
        ):
            with self.subTest(cell=cell):
                self.assertEqual(GUARD._naming_mentions(cell), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviated_ref_takes_the_path_before_it_on_its_line(self) -> None:
        """OP-01's own line, and every neighbouring shape, one call at a time.

        The reported card named four findings from one report and repeated the
        path once; three of the four were planned by nothing. Both antecedent
        forms resolve it — a full backticked ref and a grouped one — because
        both already carry a path the reader can see.
        """
        report = "docs/audits/r.md"
        self.assertEqual(
            GUARD._extract_refs(
                "`docs/audits/r.md#OP-07`, `#OP-09`, `#OP-12`, `#OP-13`"
            ),
            [
                identity(f"{report}#OP-07"),
                identity(f"{report}#OP-09"),
                identity(f"{report}#OP-12"),
                identity(f"{report}#OP-13"),
            ],
        )
        self.assertEqual(
            GUARD._extract_refs("`docs/audits/r.md#{OP-01,OP-02}`, `#OP-03`"),
            [
                identity(f"{report}#OP-01"),
                identity(f"{report}#OP-02"),
                identity(f"{report}#OP-03"),
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviation_with_nothing_to_repeat_stays_a_bare_id(self) -> None:
        """Zero antecedents resolves nothing, which is the load-bearing branch.

        A `#ID` alone, and one written before any path on its line, each stay
        exactly what they were before this form existed — a bare ID — so every
        named refusal that already catches one still catches it. Resolving
        either would invent a subject out of position rather than out of text.
        """
        for text in ("`#OP-09`", "`#OP-03`, `docs/audits/a.md#OP-01`"):
            with self.subTest(text=text):
                self.assertNotIn(
                    identity("docs/audits/a.md#OP-03"), GUARD._extract_refs(text)
                )
        self.assertEqual(GUARD._extract_refs("`#OP-09`"), [])
        self.assertEqual(GUARD._bare_ids("`#OP-09`"), {"OP-09"})
        self.assertEqual(
            GUARD._extract_refs("`#OP-03`, `docs/audits/a.md#OP-01`"),
            [identity("docs/audits/a.md#OP-01")],
        )
        self.assertEqual(
            GUARD._bare_ids("`#OP-03`, `docs/audits/a.md#OP-01`"), {"OP-03"}
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_unbackticked_ref_cannot_be_an_antecedent(self) -> None:
        """The safety argument is that backticks keep prose out; honour it.

        A `PLAIN_REF` is still a ref, but admitting one as the path source
        would let unbackticked text mint a second ref — accepting exactly what
        the argument for reading `#ID` as identity says must be refused.
        """
        self.assertEqual(
            GUARD._extract_refs("docs/audits/a.md#OP-01, `#OP-02`"),
            [identity("docs/audits/a.md#OP-01")],
        )
        self.assertEqual(GUARD._bare_ids("docs/audits/a.md#OP-01, `#OP-02`"), {"OP-02"})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviation_after_two_paths_is_refused_by_name(self) -> None:
        """Two antecedents is a refusal, never a guess at the nearer one.

        The refusal surfaces once, at the card, prefixed with the card ID, and
        the ref stays unresolved — so the row parsers do not double-report the
        same cell and nothing is planned on the strength of a coin flip.
        """
        line = "`docs/audits/a.md#OP-01`, `docs/audits/b.md#OP-02`, `#OP-03`"
        problems: list[str] = []

        refs = GUARD._extract_refs(line, problems)

        self.assertEqual(
            refs,
            [identity("docs/audits/a.md#OP-01"), identity("docs/audits/b.md#OP-02")],
        )
        self.assertEqual(len(problems), 1)
        self.assertIn("`#OP-03` abbreviates a ref", problems[0])
        self.assertIn(
            (identity("docs/audits/a.md") + ", " + identity("docs/audits/b.md")),
            problems[0],
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", AMBIGUOUS_SOURCE_GUIDE)
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/impl-guides/guide.md"
                    + ": IMPL-01: `#CR-02` abbreviates a ref, but 2 different report paths precede it on that line ("
                    + identity("docs/audits/other.md")
                    + ", "
                    + identity("docs/audits/review.md")
                    + "); name the exact `path#ID` ref"
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviation_resolves_across_a_wrapped_source_line(self) -> None:
        """The measured trap: the line worth abbreviating is the line that wraps.

        A two-full-ref `**Source:**` line broken across two physical lines is the
        prime candidate for the abbreviation and the exact shape a physical-line
        scope drops in silence. The fixture is that shape, written here, with its
        second ref abbreviated.
        """
        report = "docs/audits/latest-changes-review-20260815-1511.md"
        wrapped = f"**Source:** `{report}#LCR-01`,\n`{report}#LCR-02`\n"

        self.assertEqual(
            GUARD._extract_refs(wrapped),
            [identity(f"{report}#LCR-01"), identity(f"{report}#LCR-02")],
        )

        abbreviated = wrapped.replace(f"`{report}#LCR-02`", "`#LCR-02`")

        self.assertEqual(
            GUARD._extract_refs(abbreviated),
            [identity(f"{report}#LCR-01"), identity(f"{report}#LCR-02")],
        )
        self.assertEqual(GUARD._bare_ids(abbreviated), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_masking_one_abbreviation_leaves_the_same_token_bare_elsewhere(
        self,
    ) -> None:
        """Span-indexed masking, against the global replace that preceded it.

        `str.replace` has no span: masking the resolvable `` `#OP-02` `` on the
        `**Source:**` line also erased a genuinely bare `` `#OP-02` `` further
        down, and `_bare_ids` returned `{'IMPL-1'}` where the document holds
        two bare IDs. The loss is silent, which is what makes it the defect.
        """
        text = (
            "**Source:** `docs/audits/report.md#OP-01`, `#OP-02`\n"
            "\n"
            "Still open elsewhere: `#OP-02`, IMPL-1\n"
        )

        self.assertEqual(
            GUARD._extract_refs(text),
            [
                identity("docs/audits/report.md#OP-01"),
                identity("docs/audits/report.md#OP-02"),
            ],
        )
        self.assertEqual(GUARD._bare_ids(text), {"OP-02", "IMPL-1"})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviated_card_source_plans_every_finding_it_names(self) -> None:
        """OP-01 end to end: the guide the consuming repository could not repair.

        One card, one full ref, one abbreviation. Both findings are planned,
        Handoff Scope — written correctly, and abbreviated the same way —
        matches, and the artifact carries no error. Before the parser learned
        the form the guide failed `_validate_scope`, and because both CLI paths
        fail closed, `open` printed no open set for the entire repository.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", ABBREVIATED_SOURCE_GUIDE)
            analysis = GUARD.analyze(root)

            guide = next(
                artifact
                for artifact in analysis.artifacts
                if artifact.path == "docs/impl-guides/guide.md"
            )

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                list(guide.cards[0].sources),
                [
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-02"),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused(self) -> None:
        """The abbreviation inherits the bare ID's refusal, never escapes it.

        `_silent_downgrades` refuses a bare card ID once a report's downgrades
        span more than one guide, because a card ID is unique only inside its
        own guide. An abbreviation in a naming cell carries no path either, so
        it reads as that same shorthand rather than resolving into an exact ref
        that would license the regression it does not in fact name.

        Guide A carries two cards deliberately. With one card per guide the two
        readings cannot differ — the abbreviation would only ever repeat the
        ref beside it — and a probe reverting the rule reddens nothing, which
        is how the first version of this test passed while asserting nothing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guideA.md", TWO_CARD_GUIDE_A)
            self.write(root, "docs/impl-guides/guideB.md", GUIDE_B)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED_THREE_CARDS)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "verified round across two guides")
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                CROSS_GUIDE_REVERIFIED_ABBREVIATED,
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    (
                        "docs/impl-guides/reverify.md"
                        + ": downgrades verified "
                        + identity("docs/impl-guides/guideA.md#IMPL-02")
                        + "; reopening a verified card requires an IV finding row naming it by exact ref — a bare ID collides across the guides this report downgrades"
                    )
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_outcome_row_naming_two_cards_records_neither(self) -> None:
        """The loss channel the fix itself would otherwise open.

        `_parse_decisions` and `_parse_effects` have always refused a row
        naming more than one subject. `_parse_outcomes` kept `refs[0]` and
        discarded the rest, which nobody could write before an abbreviation
        made two refs in one cell easy — so the form that closes OP-01 would
        have shipped a new way to lose a card's outcome silently.
        """
        for heading, document in (
            ("## Card results", IMPLEMENTATION),
            ("## Card verification", VERIFIED),
        ):
            with self.subTest(heading=heading), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                self.complete_fixture(root)
                self.write(
                    root,
                    "docs/impl-guides/paired.md",
                    document.replace(
                        "| `docs/impl-guides/guide.md#IMPL-01` |",
                        "| `docs/impl-guides/guide.md#IMPL-01`, `#IMPL-02` |",
                        1,
                    ),
                )
                analysis = GUARD.analyze(root)

                self.assertIn(
                    f"docs/impl-guides/paired.md: {heading}: one card per row, "
                    "each with its own outcome and evidence; row names "
                    f"{identity('docs/impl-guides/guide.md#IMPL-01')}, "
                    f"{identity('docs/impl-guides/guide.md#IMPL-02')}",
                    analysis.errors,
                )
                paired = next(
                    artifact
                    for artifact in analysis.artifacts
                    if artifact.path == "docs/impl-guides/paired.md"
                )

                self.assertNotIn(
                    identity("docs/impl-guides/guide.md#IMPL-01"),
                    {**paired.results, **paired.verifications},
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_downgrade_named_only_outside_finding_rows(self) -> None:
        """Prose and malformed rows create no identity, so they carry nothing.

        Under row-blind collection this document passed `check` with zero
        `IV-nn` rows and `open` derived the regression as closed, while the
        pre-fix guard rejected it. Only a row whose first cell is a valid
        finding ID may cover a downgrade.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("## Handoff", ROWLESS_FINDINGS),
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    (
                        "docs/impl-guides/reverify.md"
                        + ": downgrades verified "
                        + identity("docs/impl-guides/guide.md#IMPL-01")
                        + "; reopening a verified card requires an IV finding row naming it"
                    )
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_new_verification_repairing_a_committed_failure(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, REVERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", VERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_stays_silent_when_both_verifications_are_uncommitted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "fixture\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "initial")
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_keeps_an_optimistic_union_closing_a_downgraded_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.open_findings(analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reads_status_records_without_desynchronizing_on_a_rename(self) -> None:
        record = (
            "R  docs/audits/new.md\0docs/audits/old.md\0?? docs/audits/my review.md\0"
        )

        self.assertEqual(
            GUARD._status_paths(record),
            {"docs/audits/new.md", "docs/audits/old.md", "docs/audits/my review.md"},
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_names_a_file_with_invalid_utf8_in_check_output(self) -> None:
        """A non-UTF-8 artifact must name the path and reason, not crash.

        This proves the fix for CR-25: decode errors are caught and routed
        through the normal error channel.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Write a file with invalid UTF-8 bytes
            path = root / "docs/audits/invalid.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"# Review\n\xff\xfe\n")

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("docs/audits/invalid.md", result.stderr)
            self.assertIn("not valid UTF-8", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_names_a_file_with_invalid_utf8_in_open_output(self) -> None:
        """The `open` command also surfaces decode errors."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/audits/invalid.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"# Review\n\xff\xfe\n")

            result = self.run_guard(root, "open")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("docs/audits/invalid.md", result.stderr)
            self.assertIn("not valid UTF-8", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reports_an_unreadable_file_error(self) -> None:
        """An OSError (e.g., permission denied) is caught and named."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/audits/restricted.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Review\n")
            # Remove read permissions
            import os

            os.chmod(str(path), 0o000)
            try:
                result = self.run_guard(root, "check")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("docs/audits/restricted.md", result.stderr)
                self.assertIn("unreadable", result.stderr)
            finally:
                # Restore permissions for cleanup
                os.chmod(str(path), 0o644)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_handles_git_subprocess_timeout(self) -> None:
        """A timed-out git subprocess is caught and reported through the error channel.

        This proves the fix for CR-26: timeout errors are caught and routed
        through the normal error channel, not left to freeze a CI job.

        The assertion names the *subcommand*, which is the entire reason the
        timeout travels as a string instead of being raised — a bare
        `"timed out"` match stayed green while the message lost the one detail
        that tells an operator which call wedged.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")

            with patch.object(
                GUARD.subprocess, "run", side_effect=self.wedged_git("diff")
            ):
                analysis = GUARD.analyze(root)
                errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertTrue(
                any("git diff timed out" in error for error in errors), errors
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_with_an_explicit_base_fails_when_diff_times_out(self) -> None:
        """The same wedge, one level up: the exit code is part of the contract.

        `guard_changes` returning an error proves the message; only the CLI
        proves that the message reaches an operator as a failure.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("diff")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git diff timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_with_an_explicit_base_fails_when_status_times_out(self) -> None:
        """The sixth `_git` call site — `status` inside `_changed_paths` — wedged.

        `rev-parse`, `diff` and `show` each already had a wedge test; `status`
        did not, so a regression narrowing its `isinstance` check back to a
        silent skip had nothing to catch it. Same shape as the `diff` wedge
        one level up: the exit code, not just the message, is the contract.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("status")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git status timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_when_git_is_not_found(self) -> None:
        """An unresolvable git binary is caught and reported through the error channel.

        This proves the fix for CR-09: when git is not found on the system (e.g.,
        on a minimal container), the guard catches the OSError and routes it through
        the normal error channel instead of raising a traceback.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.missing_git()
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git not found", stderr)
            # Ensure no Python traceback is present
            self.assertNotIn("Traceback", stderr)
            self.assertNotIn("FileNotFoundError", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_when_the_immutability_lookup_times_out(self) -> None:
        """A wedged `git show` must fail the run, not answer "not committed".

        Measured before the fix on this exact tree: with a tampered committed
        artifact, a healthy git exits 1 with the immutability ERROR and a wedged
        `git show` exits 0, prints `ok`, and leaves stderr empty — every
        committed artifact silently editable. It is the failure `_default_base`
        already had fixed, in the one call site that fix did not route.

        In-process on purpose: `run_guard` launches a real subprocess, so a
        `patch.object` made here would never reach it and the exit code could
        not be asserted at all.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "tampered")
            )

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("show")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git show timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_active_at_ref_separates_an_absent_path_from_a_wedged_git(self) -> None:
        """The distinction the fix exists for, at the unit the CLI rests on.

        Three outcomes hid behind one `return False`. A path absent at the base
        is the only safe "no"; a git that never answered is an error. Keeping
        them apart is the whole fix, so both halves are asserted here — an
        absent path must stay quiet, or the guard would fail every legitimately
        new artifact.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            self.assertEqual(
                GUARD._active_at_ref(root, "HEAD", "docs/audits/review.md"),
                (True, []),
            )
            self.assertEqual(
                GUARD._active_at_ref(root, "HEAD", "docs/audits/absent.md"),
                (False, []),
            )

            with patch.object(
                GUARD.subprocess, "run", side_effect=self.wedged_git("show")
            ):
                active, errors = GUARD._active_at_ref(
                    root, "HEAD", "docs/audits/review.md"
                )

            self.assertFalse(active)
            self.assertEqual(errors, ["git show timed out (60s)"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_git_call_site_is_isinstance_checked(self) -> None:
        """Site six, and any site after it: derived from source, not a list.

        Three rounds have each found one unrouted `_git` call site at a time
        (the timeout itself, then two call sites, then a third), and the
        report meant to end the cycle asserted a count without naming any
        site a reader could check. `git_call_sites` walks the module's OWN
        source via `ast` instead — the AST is the artifact, so a call site
        added later is swept in automatically and a discarded result fails
        this test rather than shipping silently a fourth time.

        `assertGreaterEqual(..., 5)` is the guard against the vacuous-sweep
        shape CLAUDE.md's Gotchas records: if the AST walk ever stopped
        finding call sites — a rename, a parser change — the loop below would
        iterate zero times and pass with nothing checked. The five sites this
        repository has already found and fixed (`_default_base` ×2,
        `_changed_paths` ×2, `_active_at_ref` ×1) can never legitimately
        disappear, so a count under five is itself a failure.
        """
        source = (ROOT / "references" / "finding_guard.py").read_text(encoding="utf-8")
        sites = git_call_sites(source)

        self.assertGreaterEqual(
            len(sites), 5, "the AST walk must find at least the five known sites"
        )
        unrouted = [site.lineno for site in sites if not site.routed]
        self.assertEqual(
            unrouted, [], f"unrouted _git call site(s) at line(s): {unrouted}"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_confirmed_rejection_closes_exactly_one_finding(self) -> None:
        """Two rows drop the open count by two and touch nothing else.

        The finding inventory is unchanged — a rejection closes a finding, it
        does not delete it — so the derivation still reports three findings.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            before = GUARD.open_findings(GUARD.analyze(root))
            self.write(root, "docs/audits/decisions.md", TWO_DECISIONS)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(len(before), 3)
            self.assertEqual(
                GUARD.open_findings(analysis),
                [("unplanned", identity("docs/audits/review.md#CR-01"), "no guide")],
            )
            self.assertEqual(len(analysis.findings), 3)
            result = self.run_guard(root, "open")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("open findings: 1 / 3", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_confirmed_rejection_closes_one_unplanned_eff_but_not_a_live_one(
        self,
    ) -> None:
        """OP-03: a proposal is inert; only one confirmed row closes one free EFF.

        The same decision duplicated is invalid, and changing its subject to the
        planned EFF is refused. This pins both boundaries without teaching the
        guard to infer whether prose sounds like operator confirmation.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/outcome.md", LEGACY_EFF_SOURCE)
            self.write(root, "docs/impl-guides/eff-guide.md", LEGACY_EFF_GUIDE)
            before = GUARD.analyze(root)

            self.assertEqual(before.errors, [])
            self.assertEqual(
                self.open_refs(before),
                [
                    identity("docs/audits/outcome.md#EFF-01"),
                    identity("docs/audits/outcome.md#EFF-02"),
                ],
            )

            self.write(
                root,
                "docs/audits/eff-decisions.md",
                LEGACY_EFF_DECISION.format(row=LEGACY_EFF_DECISION_ROW),
            )
            confirmed = GUARD.analyze(root)

            self.assertEqual(confirmed.errors, [])
            self.assertEqual(
                confirmed.decided, {identity("docs/audits/outcome.md#EFF-01")}
            )
            self.assertEqual(
                self.open_refs(confirmed), [identity("docs/audits/outcome.md#EFF-02")]
            )

            self.write(
                root,
                "docs/audits/eff-decisions.md",
                LEGACY_EFF_DECISION.format(
                    row=f"{LEGACY_EFF_DECISION_ROW}\n{LEGACY_EFF_DECISION_ROW}"
                ),
            )
            duplicate = GUARD.analyze(root)
            self.assertIn(
                (
                    "docs/audits/eff-decisions.md"
                    + ": duplicate decision rows: "
                    + identity("docs/audits/outcome.md#EFF-01")
                ),
                duplicate.errors,
            )

            planned_row = LEGACY_EFF_DECISION_ROW.replace("EFF-01", "EFF-02")
            planned_report = LEGACY_EFF_DECISION.format(row=planned_row).replace(
                "Scope: `docs/audits/outcome.md#EFF-01`",
                "Scope: `docs/audits/outcome.md#EFF-02`",
            )
            self.write(root, "docs/audits/eff-decisions.md", planned_report)
            planned = GUARD.analyze(root)
            self.assertIn(
                (
                    "docs/audits/eff-decisions.md"
                    + ": decision on "
                    + identity("docs/audits/outcome.md#EFF-02")
                    + " conflicts with "
                    + identity("docs/impl-guides/eff-guide.md#IMPL-01")
                    + "; a rejection closes only work no active guide plans, or cards "
                    "nobody started: Confirmed by must quote the operator's words "
                    "and their date"
                ),
                planned.errors,
            )
            result = self.run_guard(root, "open")
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("open findings", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_bare_id_in_a_decision_row(self) -> None:
        """A bare ID names a row in every report that emitted one.

        The second assertion is the half that matters: the refused row closes
        nothing, so a silent no-op cannot read as a closure to its author.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace("`docs/audits/review.md#CR-02`", "CR-02")
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "bare ID collides across reports" in error and "CR-02" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_reads_severity_from_each_tables_own_header(self) -> None:
        """A positional read returns a finding type as a severity.

        Both column positions are exercised, because the two shapes really occur:
        an `OP-nn` table heads `Sev` at index 1 and an `IV-nn` table heads
        `Severity` at index 2. A guard pinning one index would pass on the corpus
        that happens to use it and mislabel the other.
        """
        early = SOURCE.replace(
            "| ID | Severity | Problem |\n|---|---|---|",
            "| ID | Sev | Problem |\n|---|---|---|",
        )
        late = SOURCE.replace(
            "| ID | Severity | Problem |\n|---|---|---|\n"
            "| CR-01 | critical | first |\n| CR-02 | medium | second |",
            "| ID | Type | Severity |\n|---|---|---|\n"
            "| CR-01 | Bug | critical |\n| CR-02 | Bug | medium |",
        )
        for name, body in (("severity at 1", early), ("severity at 2", late)):
            with (
                self.subTest(shape=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", body)
                analysis = GUARD.analyze(root)

                self.assertEqual(
                    GUARD.finding_severity(
                        analysis, identity("docs/audits/review.md#CR-01")
                    ),
                    "critical",
                )
                self.assertEqual(
                    GUARD.finding_severity(
                        analysis, identity("docs/audits/review.md#CR-02")
                    ),
                    "medium",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_reports_an_unreadable_severity_and_date_rather_than_inventing_one(
        self,
    ) -> None:
        """A table with no severity column, and a path with no minute stamp."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                SOURCE.replace(
                    "| ID | Severity | Problem |\n|---|---|---|",
                    "| ID | Area | Problem |\n|---|---|---|",
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(
                GUARD.finding_severity(analysis, "docs/audits/review.md#CR-01"), "—"
            )
            self.assertEqual(GUARD.finding_dated("docs/audits/review.md#CR-01"), "—")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_dates_a_finding_from_its_own_reports_minute_stamp(self) -> None:
        """No clock, no mtime, no Git call — so the same tree prints the same table
        on any day, and a fresh checkout does not rewrite the column."""
        self.assertEqual(
            GUARD.finding_dated(
                "docs/impl-guides/guide-verify-report-20260806-2325.md#IV-04"
            ),
            "2026-08-06",
        )
        self.assertEqual(
            GUARD.finding_dated("docs/audits/operator-findings-20260805-2354.md#OP-07"),
            "2026-08-05",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_an_abbreviated_card_ref_in_an_outcome_row(self) -> None:
        """An abbreviated ref used to record no outcome and say nothing about it.

        Both identity-bearing outcome tables are covered, because `_parse_outcomes`
        serves `## Card results` and `## Card verification` alike. The second
        assertion is the half that matters: before this refusal the row was a
        silent no-op, the card read as never attempted against an immutable
        report, and the only error a reader saw named the Handoff — the block that
        was written correctly.
        """
        cases = {
            "## Card results": (
                "docs/impl-guides/impl.md",
                IMPLEMENTATION,
            ),
            "## Card verification": (
                "docs/impl-guides/verify.md",
                VERIFICATION,
            ),
        }
        for heading, (path, body) in cases.items():
            with (
                self.subTest(heading=heading),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", SOURCE)
                self.write(root, "docs/impl-guides/guide.md", GUIDE)
                if heading == "## Card verification":
                    self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
                self.write(
                    root,
                    path,
                    body.replace(
                        "`docs/impl-guides/guide.md#IMPL-01`", "`guide.md#IMPL-01`", 1
                    ),
                )
                analysis = GUARD.analyze(root)

                self.assertTrue(
                    any(
                        "an abbreviated card ref records no outcome" in error
                        and "IMPL-01" in error
                        and heading in error
                        for error in analysis.errors
                    ),
                    analysis.errors,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_bare_card_id_in_an_outcome_row_is_refused_too(self) -> None:
        """The bare form is the same defect without the path, and stays open."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(
                root,
                "docs/impl-guides/impl.md",
                IMPLEMENTATION.replace(
                    "`docs/impl-guides/guide.md#IMPL-01`", "IMPL-01", 1
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "an abbreviated card ref records no outcome" in error
                    and "IMPL-01" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-01"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_outcome_row_naming_no_card_id_still_creates_nothing(self) -> None:
        """The refusal must not fire on a header, a separator, or prose.

        Without this, the guard would reject every table it parses: the header row
        and the `|---|` separator both reach `_parse_outcomes` as cells.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            analysis = GUARD.analyze(root)

            self.assertFalse(
                [
                    error
                    for error in analysis.errors
                    if "an abbreviated card ref records no outcome" in error
                ],
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_decision_row_missing_an_attributed_field(self) -> None:
        """Confirmed by, reason, and revisit when are each mandatory."""
        cases = {
            "confirmed by": "operator, session 2026-08-03",
            "reason": "no third party runs this workflow",
            "revisit when": "a third-party action enters the workflow",
        }
        for name, value in cases.items():
            with (
                self.subTest(field=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
                self.write(
                    root,
                    "docs/audits/decisions.md",
                    ONE_DECISION.format(row=DECISION_ROW.replace(f" {value} ", "  ")),
                )
                analysis = GUARD.analyze(root)

                self.assertTrue(
                    any(
                        f"empty {name} field" in error
                        and identity("docs/audits/review.md#CR-02") in error
                        for error in analysis.errors
                    ),
                    analysis.errors,
                )
                self.assertIn(
                    identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_decision_row_with_fewer_than_five_cells(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row="| `docs/audits/review.md#CR-02` | rejected | operator |"
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any("needs five cells" in error for error in analysis.errors),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_rejection_is_only_valid_for_work_no_guide_plans(self) -> None:
        """Both halves of the planned/unplanned rule, in one tree.

        `GUIDE` plans CR-01 and CR-02, leaving CR-03 unplanned. Rejecting CR-03
        is clean; rejecting CR-02 is refused, because a rejection overriding a
        live card would be a silent way to drop planned work.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW).replace("CR-02", "CR-03"),
            )
            unplanned = GUARD.analyze(root)

            self.assertEqual(unplanned.errors, [])
            self.assertEqual(
                self.open_refs(unplanned),
                [
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-02"),
                ],
            )

            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW),
            )
            planned = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/decisions.md"
                    + ": decision on "
                    + identity("docs/audits/review.md#CR-02")
                    + " conflicts with "
                    + identity("docs/impl-guides/guide.md#IMPL-02")
                    + "; a rejection closes only work no active guide plans, or cards "
                    "nobody started: Confirmed by must quote the operator's words "
                    "and their date"
                ),
                planned.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_decision_naming_a_finding_no_report_emits(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW).replace("CR-02", "CR-99"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/decisions.md"
                    + ": missing decided finding "
                    + identity("docs/audits/review.md#CR-99")
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_duplicate_decision_rows_for_one_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=f"{DECISION_ROW}\n{DECISION_ROW}"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/decisions.md"
                    + ": duplicate decision rows: "
                    + identity("docs/audits/review.md#CR-02")
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_decision_word_outside_the_one_word_vocabulary(self) -> None:
        """`deferred` closes nothing; each new word needs its own measured failure."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace("| rejected |", "| deferred |")
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    (
                        "invalid decision 'deferred' for "
                        + identity("docs/audits/review.md#CR-02")
                    )
                    in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_two_findings_sharing_one_decision_row(self) -> None:
        """A grouped ref would spread one reason and trigger over two findings."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(
                        "`docs/audits/review.md#CR-02`",
                        "`docs/audits/review.md#{CR-02,CR-03}`",
                    )
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any("one decision per row" in error for error in analysis.errors),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-03"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_inline_hidden_decision_closes_nothing_but_a_visible_ref_beside_it_does(
        self,
    ) -> None:
        """An HTML comment cannot carry rejection identity into the graph."""
        hidden_ref = "`docs/audits/review.md#CR-02`"
        visible_ref = "`docs/audits/review.md#CR-03`"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(hidden_ref, f"<!-- {hidden_ref} -->")
                ).replace(f"Scope: {hidden_ref}", "Scope: `hidden decision fixture`"),
            )

            hidden = GUARD.analyze(root)

            self.assertEqual(hidden.errors, [])
            self.assertEqual(hidden.decided, set())
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(hidden)
            )

            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(
                        hidden_ref, f"<!-- {hidden_ref} --> {visible_ref}"
                    )
                ).replace(f"Scope: {hidden_ref}", f"Scope: {visible_ref}"),
            )
            control = GUARD.analyze(root)

            self.assertEqual(control.errors, [])
            self.assertEqual(control.decided, {identity("docs/audits/review.md#CR-03")})
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(control)
            )
            self.assertNotIn(
                identity("docs/audits/review.md#CR-03"), self.open_refs(control)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_struck_decision_ref_closes_nothing_but_a_visible_ref_beside_it_does(
        self,
    ) -> None:
        """Crossed-out identity is negated; adjacent visible identity stays live."""
        struck_ref = "`docs/audits/review.md#CR-02`"
        visible_ref = "`docs/audits/review.md#CR-03`"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(struck_ref, f"~~{struck_ref}~~")
                ).replace(f"Scope: {struck_ref}", "Scope: `struck decision fixture`"),
            )

            struck = GUARD.analyze(root)

            self.assertEqual(struck.errors, [])
            self.assertEqual(struck.decided, set())
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(struck)
            )

            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(
                        struck_ref, f"~~{struck_ref}~~ {visible_ref}"
                    )
                ).replace(f"Scope: {struck_ref}", f"Scope: {visible_ref}"),
            )
            control = GUARD.analyze(root)

            self.assertEqual(control.errors, [])
            self.assertEqual(control.decided, {identity("docs/audits/review.md#CR-03")})
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(control)
            )
            self.assertNotIn(
                identity("docs/audits/review.md#CR-03"), self.open_refs(control)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_decision_row_closes_nothing(self) -> None:
        """The fence rule holds for this section too: quoted rows create no state."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(root, "docs/audits/quoted.md", QUOTED_DECISION)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.decided, set())
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_decision_section_under_docs_audits_closes_its_finding(self) -> None:
        """The accepted half of the location rule, on the fixture the refusal reuses.

        The two tests below write this same `ONE_DECISION.format(row=DECISION_ROW)`
        text to `docs/impl-guides/`, so the trio is the measurement: the path is
        the only difference between a closure and a refusal.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root, "docs/audits/decisions.md", ONE_DECISION.format(row=DECISION_ROW)
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                analysis.decided, {identity("docs/audits/review.md#CR-02")}
            )
            self.assertNotIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )
            result = self.run_guard(root, "check")
            self.assertEqual(result.returncode, 0, result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_decision_section_outside_docs_audits_is_refused_by_path(self) -> None:
        """The refusal half: the identical table one directory over is an error.

        A rejection is the one closure that never passes through an independent
        `verified` outcome, and the separate decision report is what keeps it
        attributable to someone other than the author planning around it. Before
        this check the misplaced copy closed `CR-02` and `check` exited 0 —
        byte-for-byte what the accepted copy does — so the rule read as
        mandatory while being convention. The message names the offending path
        because "somewhere in the tree" is not a repair.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/impl-guides/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/impl-guides/decisions.md"
                    + ": ## Finding decisions: an operator decision report lives under "
                    + identity("docs/audits")
                    + "/; "
                    + "docs/impl-guides/decisions.md"
                    + " does not, so this section closes nothing — move it to a "
                    + identity("docs/audits/operator-decisions-")
                    + "*.md report"
                ),
                analysis.errors,
            )
            result = self.run_guard(root, "check")
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("docs/impl-guides/decisions.md", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_refused_decision_section_leaves_its_finding_open(self) -> None:
        """The half that proves the refusal is not a no-op that still closes.

        An error the derivation contradicts would be the worst of both: the
        author reads a refusal, `open` reads a closure. This is the same second
        assertion every other refused decision row carries.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/impl-guides/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.decided, set())
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_decision_section_outside_docs_audits_is_not_refused(self) -> None:
        """The location check reads the fence-stripped lines, like every other rule.

        A guide quoting the contract's own worked example carries the heading
        text and must stay clean; a check written against the raw file would
        turn every such quotation into an error, which is the failure mode that
        would push authors to stop quoting the contract at all.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(root, "docs/impl-guides/quoted.md", QUOTED_DECISION)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.decided, set())
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_new_decision_rows_without_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "fixture\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "initial")
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW).split("## Handoff")[0],
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertIn(
                "docs/audits/decisions.md: lifecycle rows require a complete Handoff",
                errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_decision_report_scope_lists_every_decided_ref(self) -> None:
        """The named role is what Scope is compared against, not the empty set.

        The role named in the message is the assertion: an unparsed decision
        table also produces a Scope error, but one naming no role's rows at all
        (every candidate set is empty), so this pins that the artifact's role
        is genuinely read as `## Finding decisions`, not merely that some scope
        error fired, and that the omitted ref — CR-03 — is named rather than
        buried in a second full list.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                TWO_DECISIONS.replace("#{CR-02,CR-03}", "#CR-02"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/decisions.md"
                    + ": Handoff Scope exact refs differ: ## Finding decisions rows name "
                    + identity("docs/audits/review.md#CR-03")
                    + ", which Scope omits"
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_scope_ref_mismatch_names_the_role_and_the_owning_card(self) -> None:
        """OP-02's own incident: the shorter list was the correctly-written one.

        Scope wrongly claims CR-03, which no card's `**Source:**` line names
        at all, and wrongly omits CR-02, which IMPL-02's own `**Source:**`
        line does name. The old message printed two full sorted lists and left
        a reader to work out which side was wrong by eye; the new one names
        the stray ref, the role that does or does not back each side, and the
        exact card ID for the ref a card actually planned.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(root, "docs/impl-guides/guide.md", SCOPE_MISMATCH_GUIDE)
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/impl-guides/guide.md"
                    + ": Handoff Scope exact refs differ: Scope names "
                    + identity("docs/audits/review.md#CR-03")
                    + ", which no card **Source:** line does; card **Source:** lines name "
                    + identity("docs/audits/review.md#CR-02")
                    + " (IMPL-02), which Scope omits"
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_scope_only_finding_marked_open_is_context_not_planned_work(self) -> None:
        """A guide may carry an explicitly open finding for its successor.

        The source-only ref is not a card source and therefore must remain in
        the open set; the reader only relaxes the Scope mismatch when the
        guide's own prose marks that exact finding as staying open.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(
                root,
                "docs/impl-guides/guide.md",
                CONSCIOUSLY_OPEN_SCOPE_GUIDE,
            )
            self.write(root, "docs/impl-guides/verify.md", VERIFIED_ONE_CARD)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                [ref for _state, ref, _evidence in GUARD.open_findings(analysis)],
                [identity("docs/audits/review.md#CR-02")],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_zero_card_cycle_plan_may_scope_source_findings(self) -> None:
        """A cardless cycle plan's Scope is planning context, not closure."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(
                root,
                "docs/impl-guides/review-cycle-delivery-20260827-1810.md",
                ZERO_CARD_CYCLE_PLAN,
            )

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.cards, {})
            self.assertEqual(
                [ref for _state, ref, _evidence in GUARD.open_findings(analysis)],
                [
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-02"),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_cardless_non_cycle_scope_still_reports_a_mismatch(self) -> None:
        """The cycle-plan relaxation must not make arbitrary Scope refs legal."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", ZERO_CARD_NON_PLAN)

            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/impl-guides/guide.md"
                    + ": Handoff Scope exact refs differ: Scope names "
                    + identity("docs/audits/review.md#CR-01")
                    + ", which no ## Finding decisions row does"
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharged_row_closes_a_finding_whose_residue_cannot_converge(
        self,
    ) -> None:
        """The measured deadlock, closed: landed work plus a card that cannot converge.

        `IMPL-01` is independently `verified`, `IMPL-02` cannot legally reach
        `verified` because its DoD names text in a committed artifact, and the
        no-override rule alone leaves the finding open forever. The row closes
        exactly that finding and nothing else: CR-01 and CR-03 stay open and the
        finding count is unchanged, because a decision closes rather than deletes.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                self.open_refs(analysis),
                [
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-03"),
                ],
            )
            self.assertEqual(len(analysis.findings), 3)
            result = self.run_guard(root, "open")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("open findings: 2 / 3", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_without_the_cited_verified_outcome_is_refused(self) -> None:
        """Same row, same cards, no landed work — the evidence half is load-bearing.

        With `IMPL-01` at `partial` the finding's planned work has not landed, so
        the row claims a state the graph does not carry. The finding stays open:
        a refused row records no decision.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root, first="partial")
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/decisions.md"
                    + ": discharged decision on "
                    + identity("docs/audits/review.md#CR-02")
                    + ": convergence evidence must name one `verified` card carrying the finding's substance and every card that cannot converge; 0 of the 2 are verified"
                ),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_naming_no_card_that_could_still_converge_is_refused(
        self,
    ) -> None:
        """Two verified cards name no residue, so there is nothing to discharge."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root, second="verified")
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/decisions.md"
                    + ": discharged decision on "
                    + identity("docs/audits/review.md#CR-02")
                    + ": convergence evidence must name one `verified` card carrying the finding's substance and every card that cannot converge; 2 of the 2 are verified"
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_rejection_of_planned_work_is_still_refused_on_the_same_tree(
        self,
    ) -> None:
        """The no-override rule is untouched: the declared word buys the exemption.

        Both halves, on the exact tree the discharge closes. A `rejected` row
        carrying the same convergence evidence is refused just as hard as one
        carrying none, so the evidence cell alone never overrides a live card —
        only the operator's declared `discharged` does, and only after the
        preconditions are re-derived.

        The exit code is the second assertion because the conflict is raised in
        `analyze`, after the row has already parsed: `check` and `open` both
        print the error and return 1 before either prints anything derived, so
        the round stops here. That predates this word and is left as it is.
        """
        cases = {
            "carrying the evidence cell": DISCHARGE_ROW.replace(
                "| discharged |", "| rejected |"
            ),
            "carrying none": DISCHARGE_ROW.replace("| discharged |", "| rejected |")
            .rsplit("|", 2)[0]
            .strip()
            + " |",
        }
        for name, row in cases.items():
            with (
                self.subTest(row=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.discharge_tree(root, row=row)
                analysis = GUARD.analyze(root)

                self.assertIn(
                    (
                        "docs/audits/decisions.md"
                        + ": decision on "
                        + identity("docs/audits/review.md#CR-02")
                        + " conflicts with "
                        + identity("docs/impl-guides/discharge-guide.md#IMPL-01")
                        + ", "
                        + identity("docs/impl-guides/discharge-guide.md#IMPL-02")
                        + "; a rejection closes only work no active guide plans, or cards "
                        "nobody started: Confirmed by must quote the operator's words "
                        "and their date"
                    ),
                    analysis.errors,
                )
                result = self.run_guard(root, "open")
                self.assertEqual(result.returncode, 1)
                self.assertNotIn("open findings", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharged_row_without_its_sixth_cell_is_refused(self) -> None:
        """The evidence cell is mandatory for the word that claims it."""
        cases = {
            "absent": DISCHARGE_ROW.rsplit("|", 2)[0].strip() + " |",
            "empty": DISCHARGE_ROW.rsplit("|", 2)[0].strip() + " |  |",
        }
        for name, row in cases.items():
            with (
                self.subTest(cell=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.discharge_tree(root, row=row)
                analysis = GUARD.analyze(root)

                self.assertIn(
                    (
                        "## Finding decisions: "
                        + identity("docs/audits/review.md#CR-02")
                        + " row is discharged and needs a sixth convergence evidence cell naming the verified card that carried the finding and every card that cannot converge"
                    ),
                    [error.split(": ", 1)[1] for error in analysis.errors],
                )
                self.assertIn(
                    identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_naming_no_card_ref_is_refused(self) -> None:
        """A filled evidence cell that names no card ref carries no role at all.

        The count no longer caps at two: the roles are read from the graph — the
        one `verified` card and each card that stopped short — so what the parser
        still settles is that the cell names at least one exact card ref.
        """
        row = DISCHARGE_ROW.replace(
            "`docs/impl-guides/discharge-guide.md#IMPL-01` verified; "
            "`docs/impl-guides/discharge-guide.md#IMPL-02` cannot converge",
            "see the verification report",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root, row=row)
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "## Finding decisions: "
                    + identity("docs/audits/review.md#CR-02")
                    + " row needs exact card refs in convergence evidence — the verified card and every card that cannot converge — or one, for a finding a single card plans; row names 0"
                ),
                [error.split(": ", 1)[1] for error in analysis.errors],
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    def foreclosed_tree(
        self, root: Path, outcomes: dict[int, str], cited: tuple[int, ...]
    ) -> None:
        """CR-02 planned by every card in ``outcomes``; the row cites ``cited``.

        The shape one operator decision leaves behind: the finding's substance
        landed through a `verified` card while the decision forecloses several
        others, each `failed` or `partial`.
        """
        guide = "docs/impl-guides/foreclosed-guide.md"
        cards = sorted(outcomes)
        self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
        self.write(
            root,
            guide,
            "# Guide planning one finding many times\n\n"
            + "".join(
                f"### IMPL-{n:02d}: Card {n}\n**Source:** `docs/audits/review.md#CR-02`\n\n"
                for n in cards
            )
            + "## Handoff\n- Source: `docs/audits/review.md`\n"
            "- Scope: `docs/audits/review.md#CR-02`\n- State: `planned`\n"
            "- Evidence: `uncommitted`\n- Next: `none`\n",
        )
        self.write(
            root,
            "docs/impl-guides/foreclosed-verify.md",
            "# Verification of the foreclosed guide\n\n## Card verification\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{guide}#IMPL-{n:02d}` | {outcomes[n]} | read |\n" for n in cards
            )
            + f"\n## Handoff\n- Source: `{guide}`\n- Scope: "
            + ", ".join(f"`{guide}#IMPL-{n:02d}`" for n in cards)
            + "\n- State: `partial`\n- Evidence: `test:suite`\n- Next: `none`\n",
        )
        row = (
            "| `docs/audits/review.md#CR-02` | discharged | operator | one decision "
            "forecloses the remaining cards | that decision is reversed | "
            + "; ".join(f"`{guide}#IMPL-{n:02d}` {outcomes[n]}" for n in cited)
            + " |"
        )
        self.write(root, "docs/audits/decisions.md", ONE_DISCHARGE.format(row=row))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_names_every_card_one_decision_forecloses(self) -> None:
        """One `verified` card beside every card that stopped short closes the finding.

        Measured: a 12-card finding with ten cards `verified`, while one operator
        decision (the config file is not split) left one card `failed` and one
        `partial`. Neither two-ref row was admissible and three refs were refused
        by count, so the cycle had no legal closure. The 3-card form is the
        smallest instance of that shape.
        """
        twelve = dict.fromkeys(range(1, 11), "verified") | {11: "failed", 12: "partial"}
        cases = {
            "three cards": ({1: "verified", 2: "failed", 3: "partial"}, (1, 2, 3)),
            "twelve cards": (twelve, (8, 11, 12)),
        }
        for name, (outcomes, cited) in cases.items():
            with (
                self.subTest(shape=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.foreclosed_tree(root, outcomes, cited)
                analysis = GUARD.analyze(root)

                self.assertEqual(analysis.errors, [])
                self.assertEqual(
                    self.open_refs(analysis),
                    [
                        identity("docs/audits/review.md#CR-01"),
                        identity("docs/audits/review.md#CR-03"),
                    ],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_omitting_a_foreclosed_card_or_naming_live_work_is_refused(
        self,
    ) -> None:
        """Every unverified planning card is named, and each named one stopped short.

        An unnamed `partial` card is planned work the row leaves open; a named
        `blocked` or `not checked` card is one that may still converge. Both keep
        the finding open: a refused row records no decision.
        """
        guide = "docs/impl-guides/foreclosed-guide.md"
        guide_ref = identity(f"{guide}#IMPL-03")
        cases = (
            (
                {1: "verified", 2: "failed", 3: "partial"},
                (1, 2),
                f"{guide_ref} is neither `verified` nor the named card that "
                "cannot converge, so the finding's planned work has not landed; "
                "that is ordinary open work",
            ),
            (
                {1: "verified", 2: "failed", 3: "blocked"},
                (1, 2, 3),
                f"{guide_ref} is blocked, not `partial` or `failed`, so it is "
                "not a card that ran and stopped short; that is ordinary open work",
            ),
            (
                {1: "verified", 2: "failed", 3: "not checked"},
                (1, 2, 3),
                f"{guide_ref} is not checked, not `partial` or `failed`, so it "
                "is not a card that ran and stopped short; that is ordinary open work",
            ),
        )
        for outcomes, cited, reason in cases:
            with (
                self.subTest(outcomes=outcomes, cited=cited),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.foreclosed_tree(root, outcomes, cited)
                analysis = GUARD.analyze(root)

                self.assertIn(
                    f"docs/audits/decisions.md: discharged decision on "
                    f"{identity('docs/audits/review.md#CR-02')}: {reason}",
                    analysis.errors,
                )
                self.assertIn(
                    identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_sole_planning_card_discharge_names_one_ref(self) -> None:
        """`OP-13`: the measured shape no decision word could reach.

        `…-2115.md#OP-01` is planned by exactly one card whose first DoD point
        pinned `codex_grants: 2`; rounds 2–5 legitimately moved the reading to 4,
        so the card can never reach `verified` and only a revert of committed work
        would make it. `rejected` is refused because an active guide plans it,
        `landed` because a card planned it, and `discharged` wanted a second card
        that does not exist. One ref closes it — and both preconditions are
        re-derived from the graph, so the row cannot assert its own admission.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.sole_card_tree(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DISCHARGE.format(row=SOLE_CARD_ROW),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                self.open_refs(analysis),
                [
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-03"),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_ref_discharge_is_refused_where_a_second_card_plans_the_finding(
        self,
    ) -> None:
        """The count comes from the graph, so a second card refuses the row by name.

        The two-card tree is the one the two-ref rule was measured on; a one-ref
        row over it names only half the planned work, and the refusal prints both
        cards rather than the one the row chose to mention.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(
                root,
                row=DISCHARGE_ROW.replace(
                    "`docs/impl-guides/discharge-guide.md#IMPL-02` cannot converge",
                    "done",
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "discharged decision on "
                    + identity("docs/audits/review.md#CR-02")
                    + ": one ref in convergence evidence is admissible only where the graph shows a sole planning card; this finding is planned by "
                    + identity("docs/impl-guides/discharge-guide.md#IMPL-01")
                    + ", "
                    + identity("docs/impl-guides/discharge-guide.md#IMPL-02")
                ),
                [error.split(": ", 1)[1] for error in analysis.errors],
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_ref_discharge_is_refused_unless_the_sole_card_is_partial(
        self,
    ) -> None:
        """`partial` is the whole admissible set, and each other word is ordinary work.

        `failed` and `blocked` are cards that have not converged at all; `not
        checked` is the abstention `_silent_downgrades` already treats as settling
        nothing. A card that reached none of `partial` is open work, not a card
        that has gone as far as it can.
        """
        for outcome in ("failed", "blocked", "not checked"):
            with (
                self.subTest(outcome=outcome),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.sole_card_tree(root, outcome=outcome)
                self.write(
                    root,
                    "docs/audits/decisions.md",
                    ONE_DISCHARGE.format(row=SOLE_CARD_ROW),
                )
                analysis = GUARD.analyze(root)

                self.assertIn(
                    f"discharged decision on {identity('docs/audits/review.md#CR-02')}: the sole "
                    f"planning card {identity('docs/impl-guides/sole-card-guide.md#IMPL-01')} is "
                    f"{outcome}, not `partial`, so it is not a card that has "
                    "converged as far as it can; that is ordinary open work",
                    [error.split(": ", 1)[1] for error in analysis.errors],
                )
                self.assertIn(
                    identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_ref_discharge_naming_no_defined_card_is_refused(self) -> None:
        """A ref no guide defines names nothing the graph can re-derive."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.sole_card_tree(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DISCHARGE.format(row=SOLE_CARD_ROW.replace("IMPL-01", "IMPL-09")),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "discharged decision on "
                    + identity("docs/audits/review.md#CR-02")
                    + ": convergence evidence names "
                    + identity("docs/impl-guides/sole-card-guide.md#IMPL-09")
                    + ", which no active guide defines"
                ),
                [error.split(": ", 1)[1] for error in analysis.errors],
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_ref_discharge_of_work_no_guide_plans_is_refused(self) -> None:
        """The one-ref route inherits the rule the two-ref route already states.

        `rejected` already closes a finding no guide plans, so admitting it here
        would make the strong word the default closure through its narrower door.
        The card named exists; what it does not do is plan this finding, so the
        sole-planning-card count is zero rather than one.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.sole_card_tree(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DISCHARGE.format(row=SOLE_CARD_ROW).replace("#CR-02", "#CR-03"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "discharged decision on "
                    + identity("docs/audits/review.md#CR-03")
                    + ": one ref in convergence evidence is admissible only where the graph shows a sole planning card; this finding is planned by no active guide"
                ),
                [error.split(": ", 1)[1] for error in analysis.errors],
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-03"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_of_work_no_guide_plans_is_refused(self) -> None:
        """The plain rejection path already closes an unplanned finding.

        Letting the strong word cover that case too would make it the default
        closure and quietly retire the rule the row exists to except.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root, row=DISCHARGE_ROW.replace("#CR-02", "#CR-03", 1))
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DISCHARGE.format(
                    row=DISCHARGE_ROW.replace("#CR-02", "#CR-03", 1)
                ).replace(
                    "Scope: `docs/audits/review.md#CR-02`",
                    "Scope: `docs/audits/review.md#CR-03`",
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/decisions.md"
                    + ": discharged decision on "
                    + identity("docs/audits/review.md#CR-03")
                    + ": no active guide plans it, so there is no landed work to rest on; an unplanned finding is closed by `rejected`"
                ),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-03"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_leaving_a_convergent_card_unresolved_is_refused(self) -> None:
        """A card that could still converge is ordinary open work, not a deadlock.

        This is the boundary that keeps the carve-out from becoming a general
        escape hatch: a third card the row does not name, and does not carry a
        `verified` outcome, means the finding's planned work has not landed.
        """
        third_card = (
            "### IMPL-03: A card nobody has re-verified yet\n"
            "**Source:** `docs/audits/review.md#CR-02`\n\n## Handoff"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root)
            self.write(
                root,
                "docs/impl-guides/discharge-guide.md",
                DISCHARGE_GUIDE.replace("## Handoff", third_card),
            )
            self.write(
                root,
                "docs/impl-guides/discharge-verify.md",
                DISCHARGE_VERIFICATION.format(first="verified", second="partial")
                .replace(
                    "\n\n## Handoff",
                    "\n| `docs/impl-guides/discharge-guide.md#IMPL-03` | not checked "
                    "| out of scope this round |\n\n## Handoff",
                )
                .replace("#{IMPL-01,IMPL-02}", "#{IMPL-01,IMPL-02,IMPL-03}"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/decisions.md"
                    + ": discharged decision on "
                    + identity("docs/audits/review.md#CR-02")
                    + ": "
                    + identity("docs/impl-guides/discharge-guide.md#IMPL-03")
                    + " is neither `verified` nor the named card that cannot converge, so the finding's planned work has not landed; that is ordinary open work"
                ),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_citing_a_card_the_graph_does_not_carry_is_refused(
        self,
    ) -> None:
        """A cited ref must resolve, and must plan the finding it closes.

        Both halves are what make the closure re-derivable: a reader follows the
        two refs into the graph rather than trusting the row's prose.
        """
        cases = {
            "which no active guide defines": DISCHARGE_ROW.replace(
                "discharge-guide.md#IMPL-01", "discharge-guide.md#IMPL-09"
            ),
            "which does not plan this finding": DISCHARGE_ROW.replace(
                "`docs/impl-guides/discharge-guide.md#IMPL-01` verified",
                "`docs/impl-guides/guide.md#IMPL-01` verified",
            ),
        }
        for reason, row in cases.items():
            with (
                self.subTest(reason=reason),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.discharge_tree(root, row=row)
                self.write(root, "docs/impl-guides/guide.md", GUIDE)
                analysis = GUARD.analyze(root)

                self.assertTrue(
                    any(
                        (
                            "discharged decision on "
                            + identity("docs/audits/review.md#CR-02")
                            + ": convergence evidence names"
                        )
                        in error
                        and reason in error
                        for error in analysis.errors
                    ),
                    analysis.errors,
                )
                self.assertIn(
                    identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_landed_row_closes_a_finding_no_card_ever_planned(self) -> None:
        """The measured gap: work fixed by a direct commit had no legal closure.

        `rejected` would state the operator decided against work that was done;
        `discharged` needs two card refs a cardless repair does not have. The
        assertion is that the finding actually leaves the open set — not merely
        that no error printed.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            commit = self.landed_root(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_LANDED.format(row=LANDED_ROW.format(commit=commit)),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(
                [error for error in analysis.errors if "landed" in error], []
            )
            self.assertNotIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_landed_row_naming_a_commit_shaped_non_commit_closes_nothing(
        self,
    ) -> None:
        """`defaced` is seven hex characters.

        Shape alone would let every tail cell be typed from memory, which is the
        backdoor this closure has to refuse. The commit is resolved — the argument
        coordinate only, never a command read out of the report.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.landed_root(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_LANDED.format(row=LANDED_ROW.format(commit="defaced")),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "is not a commit in this repository" in error and "defaced" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_landed_row_missing_a_tail_cell_closes_nothing(self) -> None:
        """Each of the three tail cells is separately mandatory, and empty counts."""
        commit_cell = "`{commit}` | `grep -c conflated a.py` | 0, exit 1 (was 1) |"
        cases = {
            "no tail cells at all": "|",
            "empty read how": "`{commit}` |  | 0, exit 1 (was 1) |",
            "empty value at decision": "`{commit}` | `grep -c conflated a.py` |  |",
            "two commits": (
                "`{commit}` and `abc1234` | `grep -c conflated a.py` | 0 |"
            ),
            "no commit": "recorded in the report | `grep -c conflated a.py` | 0 |",
        }
        for name, tail in cases.items():
            with (
                self.subTest(case=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                commit = self.landed_root(root)
                row = LANDED_ROW.format(commit=commit).replace(
                    commit_cell.format(commit=commit), tail.format(commit=commit)
                )
                self.write(root, "docs/audits/decisions.md", ONE_LANDED.format(row=row))
                analysis = GUARD.analyze(root)

                self.assertTrue(analysis.errors, name)
                self.assertIn(
                    identity("docs/audits/review.md#CR-02"),
                    self.open_refs(analysis),
                    name,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_landed_row_cannot_close_work_an_active_guide_plans(self) -> None:
        """The anti-backdoor case: `landed` inherits the planned-work refusal.

        It is written to `artifact.decisions` and never to `artifact.discharges`,
        so the existing conflict check binds it with no branch of its own — and
        the refused row now records no decision, so the refusal cannot double as
        the closure it refuses.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            commit = self.landed_root(root, extra=GUIDE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_LANDED.format(row=LANDED_ROW.format(commit=commit)),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "a rejection closes only work no active guide plans" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

    def inline_tree(self, root: Path, finding: str = "OP-01") -> str:
        """`landed_root` plus a committed report whose `finding` names `pkg/mod.py`."""
        self.landed_root(root)
        self.write(root, "docs/audits/inline.md", INLINE_SOURCE.format(finding=finding))
        self.write(root, "pkg/mod.py", inline_module())
        self.write(root, "pkg/other.py", "OTHER = 0\n")
        self.write(root, "tests/test_mod.py", INLINE_TEST)
        self.write(root, "pyproject.toml", "[project]\nname = 'fixture'\n")
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", "inline source")
        return identity(f"docs/audits/inline.md#{finding}")

    def inline_commit(self, root: Path, *trailers: str) -> str:
        """Commit the working tree, one `Inline-repair:` trailer per ref given."""
        self.git(root, "add", "-A")
        named = [f"--trailer=Inline-repair: {ref}" for ref in trailers]
        self.git(root, "commit", "-qm", "fix: in place", *named)
        return self.git(root, "rev-parse", "HEAD").stdout.strip()

    def inline_decision(self, root: Path, ref: str, commit: str) -> GUARD.Analysis:
        """The ordinary eight-cell `landed` row closing `ref` at `commit`, analysed."""
        self.write(
            root,
            "docs/audits/decisions.md",
            ONE_LANDED.format(row=LANDED_ROW.format(commit=commit)).replace(
                "docs/audits/review.md#CR-02", ref
            ),
        )
        return GUARD.analyze(root)

    def assert_inline_refused(
        self, analysis: GUARD.Analysis, ref: str, reason: str
    ) -> None:
        """The row is an error naming `reason`, and records no decision."""
        refused = [error for error in analysis.errors if INLINE_REFUSED in error]
        self.assertEqual(len(refused), 1, analysis.errors)
        self.assertIn(reason, refused[0])
        self.assertIn(ref, self.open_refs(analysis))
        decided = [
            artifact.decisions
            for artifact in analysis.artifacts
            if artifact.path == "docs/audits/decisions.md"
        ]
        self.assertEqual(decided, [[]])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_inline_landed_row_closes_a_one_line_fix_or_one_added_test(
        self,
    ) -> None:
        """Both in-bound shapes close, for an `OP-nn`, an `IV-nn` and an `EFF-nn` (A-02)."""
        edits = {
            "line-fix": ("pkg/mod.py", inline_module(range(1, 2))),
            "missing-test": ("tests/test_mod.py", INLINE_ADDED_TEST),
            "test-edit": (
                "tests/test_mod.py",
                INLINE_TEST.replace("value = 0", "value = 1"),
            ),
        }
        for finding in ("OP-01", "IV-01", "EFF-01"):
            for arm, (path, content) in edits.items():
                with (
                    self.subTest(finding=finding, arm=arm),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    ref = self.inline_tree(root, finding)
                    self.write(root, path, content)
                    analysis = self.inline_decision(
                        root, ref, self.inline_commit(root, ref)
                    )

                    self.assertEqual(analysis.errors, [])
                    self.assertNotIn(ref, self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_inline_landed_row_outside_the_bound_is_refused_and_stripped(
        self,
    ) -> None:
        """Each refusal names its reason and leaves the finding open (A-02 included).

        At the guide base every one of these rows closed its finding: the reader
        resolved the delivery commit and read neither its diff nor its trailer.
        """
        cases = {
            "twenty-one lines": (
                "pkg/mod.py",
                inline_module(range(1, 22)),
                "its primary files exceed 20 added or removed lines",
            ),
            "a file the finding does not name": (
                "pkg/other.py",
                "OTHER = 1\n",
                "it changes primary files which the finding's own rows do not name",
            ),
            "a test that removes twenty-one lines": (
                "tests/test_mod.py",
                "def test_value_1():\n    pass\n",
                "removes more than 3 test lines",
            ),
            "a lifecycle artifact": (
                "docs/audits/review.md",
                DECIDABLE_SOURCE.replace("| third |", "| third, edited |"),
                "it changes docs/audits/review.md, a lifecycle artifact or "
                "dependency manifest",
            ),
            "a dependency manifest": (
                "pyproject.toml",
                "[project]\nname = 'renamed'\n",
                "it changes pyproject.toml, a lifecycle artifact or dependency manifest",
            ),
        }
        for finding in ("OP-01", "IV-01", "EFF-01"):
            for name, (path, content, reason) in cases.items():
                if finding != "OP-01" and name != "twenty-one lines":
                    continue
                with (
                    self.subTest(finding=finding, case=name),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    ref = self.inline_tree(root, finding)
                    self.write(root, path, content)
                    analysis = self.inline_decision(
                        root, ref, self.inline_commit(root, ref)
                    )

                    self.assert_inline_refused(analysis, ref, reason)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_later_inline_attempt_closes_the_finding_inside_the_same_bound(
        self,
    ) -> None:
        for name, second, admitted in (
            ("the second attempt moves the reading", range(1, 3), True),
            ("the second attempt leaves the bound", range(1, 23), False),
        ):
            with (
                self.subTest(case=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                ref = self.inline_tree(root)
                for changed in (range(2, 3), second):
                    self.write(root, "pkg/mod.py", inline_module(changed))
                    commit = self.inline_commit(root, ref)
                analysis = self.inline_decision(root, ref, commit)
                self.assertEqual(admitted, not analysis.errors, analysis.errors)
                self.assertEqual(admitted, ref not in self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_trailer_naming_another_finding_is_refused(
        self,
    ) -> None:
        """The trailer names the finding its row closes, and that finding alone."""
        other = identity("docs/audits/inline.md#OP-09")
        cases = {
            "another finding": (
                (inline_module(range(1, 2)),),
                ("other",),
                f"its trailer names {other}",
            ),
            "two findings": (
                (inline_module(range(1, 2)),),
                ("ref+other",),
                f"its trailer names {identity('docs/audits/inline.md#OP-01')}, {other}",
            ),
        }
        for name, (contents, trailers, reason) in cases.items():
            with (
                self.subTest(case=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                ref = self.inline_tree(root)
                named = {"ref": (ref,), "other": (other,), "ref+other": (ref, other)}
                for content, trailer in zip(contents, trailers, strict=True):
                    self.write(root, "pkg/mod.py", content)
                    commit = self.inline_commit(root, *named[trailer])
                analysis = self.inline_decision(root, ref, commit)

                self.assert_inline_refused(analysis, ref, reason)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_untrailered_eight_line_landed_row_still_closes(self) -> None:
        """The operator arm: no trailer, no bound — judged exactly as at the base."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ref = self.inline_tree(root)
            self.write(root, "pkg/mod.py", inline_module(range(1, 9)))
            analysis = self.inline_decision(root, ref, self.inline_commit(root))

            self.assertEqual(analysis.errors, [])
            self.assertNotIn(ref, self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_inline_bound_reads_numstat_rows(self) -> None:
        """The bound's one definition, over `(added, removed, path)` rows."""
        named = "| OP-01 | low | `VALUE_1` in `pkg/mod.py` is wrong |"
        cases = {
            "a named one-line fix": ([("1", "1", "pkg/mod.py")], None),
            "two primary paths at the limit plus a test": (
                [
                    ("11", "2", "pkg/mod.py"),
                    ("9", "18", "pkg/other.py"),
                    ("100", "3", "tests/test_mod.py"),
                ],
                None,
            ),
            "eight lines": ([("8", "8", "pkg/mod.py")], None),
            "a supplementary test that loses four lines": (
                [("1", "1", "pkg/mod.py"), ("9", "4", "tests/test_mod.py")],
                "removes more than 3 test lines",
            ),
            "twenty-one additions across primary files": (
                [("11", "2", "pkg/mod.py"), ("10", "18", "pkg/other.py")],
                "primary files exceed 20",
            ),
            "twenty-one removals across primary files": (
                [("11", "3", "pkg/mod.py"), ("9", "18", "pkg/other.py")],
                "primary files exceed 20",
            ),
            "a foreign file": ([("1", "1", "pkg/other.py")], "do not name"),
            "a name only ending the same": ([("1", "1", "mod.py")], "do not name"),
            "one added test alone": ([("3", "0", "tests/test_mod.py")], None),
            "a test removing a line": (
                [("3", "1", "tests/test_mod.py")],
                None,
            ),
            "a fix and one added test": (
                [("1", "1", "pkg/mod.py"), ("9", "0", "tests/test_mod.py")],
                None,
            ),
            "two added tests": (
                [("1", "0", "tests/test_a.py"), ("1", "0", "tests/test_b.py")],
                "more than one test file",
            ),
            "a binary path": ([("-", "-", "pkg/mod.py")], "without a numeric diff"),
            "a lifecycle artifact": ([("1", "0", "docs/audits/x.md")], "lifecycle"),
            "a manifest": ([("1", "1", "package-lock.json")], "dependency manifest"),
            "nothing": ([], "changes nothing"),
        }
        for name, (rows, reason) in cases.items():
            with self.subTest(case=name):
                refusal = GUARD.inline_repair_bound(rows, named)
                if reason is None:
                    self.assertIsNone(refusal)
                else:
                    self.assertIn(reason, refusal or "")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_capitalised_test_file_is_a_test_and_a_product_name_is_not(self) -> None:
        named = "Sources/Core/A.swift"
        fix = [("1", "1", named), ("1", "1", "Sources/Core/B.swift")]
        for path, test in (
            ("Tests/CoreTests/ATests.swift", True),
            ("Apps/App/AppUITests/Flow.swift", True),
            ("app/src/androidTest/java/Flow.kt", True),
            ("core/src/ScannerTest.java", True),
            ("Core.Tests/Scanner.cs", True),
            ("Core/ScannerTests.cs", True),
            ("Sources/Core/Latest.java", False),
            ("Sources/ABTests/Variant.swift", False),
            ("Sources/Core/ABTest.kt", False),
            ("Sources/Core/SpeedTest.swift", False),
        ):
            with self.subTest(path=path):
                refusal = GUARD.inline_repair_bound([*fix, ("40", "0", path)], named)
                self.assertEqual(test, refusal is None, refusal)
                if refusal:  # it says which files it counted as the product
                    self.assertIn(f"primary: {named}, Sources/Core/B.swift", refusal)
                    self.assertIn(path, refusal.partition("; test: ")[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_repair_the_lower_case_reading_admitted_stays_admitted(self) -> None:
        # Until 16.17.0 this test file was the second primary file, with its budget.
        rows = [("2", "2", "Sources/A.swift"), ("6", "9", "Tests/ATests.swift")]
        self.assertIsNone(GUARD.inline_repair_bound(rows, "Sources/A.swift"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_named_primary_test_and_supplementary_test_close_the_finding(
        self,
    ) -> None:
        for primary_path, primary_content in (
            ("tests/test_primary.py", "def test_primary():\n    assert True\n"),
            ("tests/test_mod.py", INLINE_TEST.replace("value = 0", "value = 1")),
        ):
            with (
                self.subTest(primary_path=primary_path),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                ref = self.inline_tree(root)
                self.write(
                    root,
                    "docs/audits/inline.md",
                    INLINE_SOURCE.format(finding="OP-01").replace(
                        "pkg/mod.py", primary_path
                    ),
                )
                self.git(root, "add", "--", "docs/audits/inline.md")
                self.git(root, "commit", "-qm", "name the primary test")
                self.write(root, primary_path, primary_content)
                self.write(
                    root,
                    "tests/test_extra.py",
                    "def test_extra():\n    assert True\n\n\n",
                )
                self.git(root, "add", "--", primary_path, "tests/test_extra.py")
                self.assertIsNone(
                    GUARD.inline_repair_refusal(
                        root, GUARD.analyze(root).artifacts, ref
                    )
                )
                commit = self.inline_commit(root, ref)
                analysis = self.inline_decision(root, ref, commit)
                self.assertEqual(analysis.errors, [])
                self.assertNotIn(ref, self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_test_pair_requires_a_named_primary_within_its_own_bound(self) -> None:
        primary = ("20", "20", "tests/test_primary.py")
        supplementary = ("25", "3", "tests/test_supplementary.py")
        for rows in ([primary, supplementary], [supplementary, primary]):
            with self.subTest(rows=rows):
                self.assertIsNone(GUARD.inline_repair_bound(rows, primary[2]))
                self.assertIsNotNone(GUARD.inline_repair_bound(rows, ""))
        # One named test alone has the primary budget; of two, the larger loss takes it.
        self.assertIsNone(GUARD.inline_repair_bound([primary], primary[2]))
        self.assertIsNotNone(GUARD.inline_repair_bound([primary], ""))
        both = [("5", "2", "tests/test_other.py"), primary]
        for rows in (both, both[::-1]):
            self.assertIsNone(
                GUARD.inline_repair_bound(rows, f"{both[0][2]} {primary[2]}")
            )
        for rows in (
            [("21", "20", primary[2]), supplementary],
            [("20", "21", primary[2]), supplementary],
            [primary, ("25", "4", supplementary[2])],
            [primary, supplementary, ("1", "0", "tests/test_third.py")],
        ):
            with self.subTest(rows=rows):
                self.assertIsNotNone(GUARD.inline_repair_bound(rows, primary[2]))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_refuses_an_out_of_bound_inline_row_and_omits_an_in_bound_one(
        self,
    ) -> None:
        """The CLI half: `open` refuses an out-of-bound row and lists no closed one."""
        for lines, closes in (
            (range(1, 22), False),
            (range(1, 21), True),
            (range(1, 2), True),
        ):
            with (
                self.subTest(lines=len(lines)),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                ref = self.inline_tree(root)
                self.write(root, "pkg/mod.py", inline_module(lines))
                self.inline_decision(root, ref, self.inline_commit(root, ref))
                result = self.run_guard(root, "open")

                self.assertEqual(result.returncode, 0 if closes else 1, result.stderr)
                self.assertEqual(INLINE_REFUSED in result.stderr, not closes)
                self.assertNotIn(ref, result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_contract_states_the_landed_closure_and_its_reading(self) -> None:
        """The rule half. Deleting any of it leaves the parser green and the
        contract silent, which is CLAUDE.md's sixth vacuous-guard shape."""
        lifecycle = " ".join(
            (ROOT / "references" / "review-lifecycle.md")
            .read_text(encoding="utf-8")
            .split()
        )
        for required in (
            "`rejected`, `discharged`, `landed` and `narrowed` are the whole vocabulary",
            "Its decision words do not grant ordinary outcome reports closure authority",
            "the work went in as a direct commit and the defect is measured gone",
            "`Delivery commit`, exactly one commit the checker resolves in this "
            "repository",
            "a reading a third party re-runs and `outcome-review` re-reads",
            "The checker resolves the commit and never runs the command: a report "
            "is data",
            "It is no exception to the planned-work rule above; `discharged` remains "
            "the only one",
            "eight for `landed`",
            "a row it refuses records no decision",
        ):
            with self.subTest(required=required):
                self.assertIn(required, lifecycle)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_inline_repair_rule_states_its_bound_windows_and_g64_boundary(
        self,
    ) -> None:
        """OP-01's check 3, read as an instruction: the rule's text is its subject."""
        rule, lifecycle = (
            " ".join((ROOT / "references" / name).read_text(encoding="utf-8").split())
            for name in ("inline-repair.md", "review-lifecycle.md")
        )
        for required in (
            "up to two primary files, with at most 20 added and 20 removed lines",
            "One supplementary test file may have unlimited additions and at most 3 removed lines.",
            "In a test-only repair a named test may take the primary budget instead.",
            "Lifecycle artifacts and dependency manifests are excluded.",
            "their number has no limit",
            "Never between a protected verifier's or outcome owner's start and its "
            "report commit, between a wave's prepare and its close, or during "
            "`close-round`.",
            "Both sides of the G-64 cut-off, and after it only what G-64 already "
            "admits.",
        ):
            with self.subTest(required=required):
                self.assertIn(required, rule)
        self.assertIn(
            "When a delivery commit carries `Inline-repair:`, it must also meet the "
            "bound of `references/inline-repair.md`, or the row is refused and "
            "stripped.",
            lifecycle,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_contract_states_the_naming_cell_rule(self) -> None:
        """The contract half of the narrowed downgrade rule, pinned.

        `in any column`, full stop, is the wording that licensed a regression
        to vanish behind an incidental prose mention — the parser was narrowed
        to match, and a shared reference's sentence deletes with the suite
        green unless something names it. The parser half is pinned by the
        downgrade tests above; this is the text half.
        """
        lifecycle = " ".join(
            (ROOT / "references" / "review-lifecycle.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn(
            "in a cell that *is* that ref or ID by itself — any column, never "
            "a sentence containing it, and never a row whose own ID is not "
            "`IV-nn`.",
            lifecycle,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_contract_decides_what_a_naming_cell_may_hold(self) -> None:
        """The `holistic / IMPL-4` decision, pinned in the contract text.

        The parser rejects that shape today (pinned above by the negative
        half of `test_a_naming_cell_holds_the_card_and_nothing_else`); this
        asserts the decision is recorded, not merely true by accident of the
        regex, and states the alternative that was declined.
        """
        lifecycle = " ".join(
            (ROOT / "references" / "review-lifecycle.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn(
            "may hold refs, IDs, and the punctuation joining them only; no "
            "descriptive word.",
            lifecycle,
        )
        self.assertIn("`holistic / IMPL-4` is prose, not a naming cell", lifecycle)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_expected_effect_id_is_a_finding_identity(self) -> None:
        """`EFF-nn` is an emitted finding, so an outcome delta is addressable.

        A skill that reports "delivered, effect absent" has to say it in a row
        the derivation can carry; a prefix the token does not know would create
        no identity at all and the delta would live only in prose.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/outcome.md", OUTCOME_FINDINGS)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                analysis.findings, {identity("docs/audits/outcome.md#EFF-01")}
            )
            self.assertEqual(
                self.open_refs(analysis), [identity("docs/audits/outcome.md#EFF-01")]
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_report_pairing_every_finding_with_an_effect_row_passes(self) -> None:
        """The clean shape, and the proof the fixture's rows reach the parser."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root, "docs/audits/review.md", EFFECT_SOURCE.format(rows=EFFECT_ROWS)
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                [
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-02"),
                ],
            )
            result = self.run_guard(root, "check")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("2 findings", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_report_with_findings_and_no_effects_section_passes(self) -> None:
        """The gate is opt-in, which is what keeps the committed corpus legal.

        Every report under `docs/audits/` predates this obligation and the
        immutability guard forbids editing them, so an unconditional
        requirement would deadlock with no legal repair. `SOURCE` is the plain
        two-finding report every other test in this module builds on: it must
        stay clean and register nothing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(self.effects(root, "docs/audits/review.md"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_guide_carrying_cards_and_no_findings_is_unaffected(self) -> None:
        """Cards are not findings, so a guide owes no expected effect."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(self.effects(root, "docs/impl-guides/guide.md"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_finding_with_no_expected_effect_row(self) -> None:
        """A half-filled table is the failure this check exists for."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(rows=EFFECT_ROW_ONE),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/review.md"
                    + ": ## Expected effects: every emitted finding needs one row; missing: "
                    + identity("docs/audits/review.md#CR-02")
                ),
                analysis.errors,
            )
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                [identity("docs/audits/review.md#CR-01")],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_bare_id_in_an_expected_effect_row(self) -> None:
        """A bare ID names a row in every report that ever emitted one.

        The second assertion is the half that matters: the refused row records
        no effect, so the completeness check still reports CR-01 as uncovered
        rather than letting a silent no-op read as coverage.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(
                    rows=EFFECT_ROWS.replace("`docs/audits/review.md#CR-01`", "CR-01")
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "## Expected effects: a bare ID collides across reports" in error
                    and "CR-01" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn(
                ("missing: " + identity("docs/audits/review.md#CR-01")),
                " ".join(analysis.errors),
            )
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                [identity("docs/audits/review.md#CR-02")],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_an_expected_effect_for_another_reports_finding(self) -> None:
        """An effect for a finding this report does not emit is a dangling claim.

        `other.md` really does emit `CR-01`, so the ref resolves in the graph
        and only the ownership rule can reject it — a fixture pointing at a
        finding nobody emits would be caught by a different check and would
        prove nothing about this one.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/other.md", SOURCE)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(
                    rows=EFFECT_ROWS.replace(
                        "`docs/audits/review.md#CR-01`", "`docs/audits/other.md#CR-01`"
                    )
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/review.md"
                    + ": ## Expected effects: an expected effect belongs to the report that emits the finding; "
                    + identity("docs/audits/other.md#CR-01")
                    + " is emitted elsewhere"
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_an_expected_effect_row_missing_a_field(self) -> None:
        """Observable, read how, and value at emission are each mandatory.

        An effect with no observable, no procedure, or no baseline is the
        ritual this obligation is at risk of decaying into.
        """
        cases = {
            "observable": "`design-prototype/SKILL.md` invocation bytes",
            "read how": "`python3 tools/skill_payload_budget.py`",
            "value at emission": "39,579 B",
        }
        for name, value in cases.items():
            with (
                self.subTest(field=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(
                    root,
                    "docs/audits/review.md",
                    EFFECT_SOURCE.format(rows=EFFECT_ROWS.replace(f" {value} ", "  ")),
                )
                analysis = GUARD.analyze(root)

                self.assertIn(
                    f"docs/audits/review.md: ## Expected effects: "
                    f"{identity('docs/audits/review.md#CR-01')} row has an empty {name} field",
                    analysis.errors,
                )
                self.assertEqual(
                    self.effects(root, "docs/audits/review.md"),
                    [identity("docs/audits/review.md#CR-02")],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_an_expected_effect_row_with_fewer_than_four_cells(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(
                    rows=f"| `docs/audits/review.md#CR-01` | bytes |\n{EFFECT_ROW_TWO}"
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/review.md"
                    + ": ## Expected effects: "
                    + identity("docs/audits/review.md#CR-01")
                    + " row needs four cells (finding, observable, read how, value at emission)"
                ),
                analysis.errors,
            )
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                [identity("docs/audits/review.md#CR-02")],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_refuses_an_expected_effect_row_the_reader_does_not_split_into_four(
        self,
    ) -> None:
        """`OP-11`: a literal bar splits the row and the guard said nothing.

        The published `Value at emission` of the measured row is
        `prior to)[^.]{0,80}(launch` — a fragment of its own regex — because four
        raw bars turned four columns into eight. The old reader refused fewer than
        four cells and empty cells only, so the eight-cell row passed and
        `outcome-review` compared a later tree against that fragment.

        The count is the **reader's**, never a character search: a bar inside a
        code span is still a column separator to CommonMark, which is why the row
        below keeps its backticks and is still refused.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            errors = self.effect_cell_count_tree(
                root, EFFECT_ROW_WITH_LITERAL_BARS, commit=False
            )

            self.assertEqual(
                errors,
                [
                    (
                        "docs/audits/review.md"
                        + ": ## Expected effects: "
                        + identity("docs/audits/review.md#CR-01")
                        + " row splits into 8 cells, not four; a literal bar inside a cell separates columns, so the published value at emission is a fragment nobody can re-read — write the alternation without a bar"
                    )
                ],
            )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            self.assertEqual(
                self.effect_cell_count_tree(root, EFFECT_ROW_ONE, commit=False), []
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_committed_row_with_extra_cells_is_read_exactly_as_it_stands(
        self,
    ) -> None:
        """The refusal is prospective, because the corpus it would refuse is immutable.

        63 committed reports carry such a row and `references/committed-artifact-repair.md`
        is the only route to any of them, so an unconditional refusal would leave
        `check` red with no legal repair. The row still registers its subject —
        dropping it would trade one silent defect for a completeness error on the
        same immutable file.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            errors = self.effect_cell_count_tree(
                root, EFFECT_ROW_WITH_LITERAL_BARS, commit=True
            )

            self.assertEqual(errors, [])
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                [
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-02"),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_scope_is_absence_from_head_and_not_the_callers_base(self) -> None:
        """A base older than the report must not put an immutable file back in scope.

        Measured on this repository while the rule was scoped to `changed`:
        `check --base 1f99533^` refused
        `…-0418-boundary-package.md#OP-07` — committed, immutable, six cells —
        while `--base HEAD` passed the same tree. `changed` answers "does this
        differ from the caller's coordinate?", which is not the question; the
        question is whether the author can still fix the row, and only being
        active at HEAD — committed with a complete Handoff, which the immutability
        guard protects — answers that for every base.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            self.assertEqual(
                self.effect_cell_count_tree(
                    root,
                    EFFECT_ROW_WITH_LITERAL_BARS,
                    commit=True,
                    base="HEAD~1",
                ),
                [],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_duplicate_expected_effect_rows_for_one_finding(self) -> None:
        """Exactly one row per finding: two observables for one finding pick none."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(rows=f"{EFFECT_ROWS}\n{EFFECT_ROW_ONE}"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                (
                    "docs/audits/review.md"
                    + ": ## Expected effects: duplicate rows: "
                    + identity("docs/audits/review.md#CR-01")
                ),
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_grouped_ref_in_an_expected_effect_row(self) -> None:
        """One subject per row, or the completeness count lies.

        A group would spread a single observable and baseline over two findings
        while satisfying the per-finding count for both.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(
                    rows=EFFECT_ROW_ONE.replace(
                        "`docs/audits/review.md#CR-01`",
                        "`docs/audits/review.md#{CR-01,CR-02}`",
                    )
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "## Expected effects: one expected effect per row" in error
                    and identity("docs/audits/review.md#CR-01") in error
                    and identity("docs/audits/review.md#CR-02") in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertEqual(self.effects(root, "docs/audits/review.md"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_expected_effects_table_registers_nothing(self) -> None:
        """The fence rule holds here too, and the control proves the rows could.

        `references/review-lifecycle.md` quotes a worked example of this table.
        The second half of this test unfences the identical bytes: they then
        register as foreign rows, so the first half is measuring the fence and
        not an inert fixture.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            quoted = QUOTED_EFFECTS.format(rows=EFFECT_ROWS)
            self.write(root, "docs/audits/quoted.md", quoted)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(self.effects(root, "docs/audits/quoted.md"), [])

            unfenced = quoted.replace("```markdown\n", "").replace("```\n", "")
            self.write(root, "docs/audits/quoted.md", unfenced)

            self.assertEqual(
                self.effects(root, "docs/audits/quoted.md"),
                [
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-02"),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_new_expected_effect_rows_without_handoff(self) -> None:
        """An expected-effect table is a lifecycle row like any other."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "fixture\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "initial")
            self.write(
                root,
                "docs/audits/effects.md",
                "# Effects only\n\n## Expected effects\n"
                "| Finding | Observable | Read how | Value at emission |\n"
                "|---|---|---|---|\n"
                f"{EFFECT_ROW_ONE}\n",
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertIn(
                "docs/audits/effects.md: lifecycle rows require a complete Handoff",
                errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_states_carry_the_optimistic_union_and_its_raw_readings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)
            analysis = GUARD.analyze(root)

            rows = {row[0]: row for row in GUARD.card_states(analysis)}

            self.assertEqual(sorted(rows), sorted(analysis.cards))
            # IMPL-01 reads `verified` in one report and `failed` in a later one.
            # The union is optimistic, and both readings stay visible beside it
            # rather than the worse one disappearing into the collapsed state.
            self.assertEqual(
                rows[identity("docs/impl-guides/guide.md#IMPL-01")][1], "verified"
            )
            self.assertEqual(
                rows[identity("docs/impl-guides/guide.md#IMPL-01")][3],
                "failed, verified",
            )
            self.assertEqual(
                rows[identity("docs/impl-guides/guide.md#IMPL-01")][2], "implemented"
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_states_separate_unattempted_from_unverified(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            analysis = GUARD.analyze(root)

            # Attempted, never measured — the state `open_findings` calls
            # `not verified`, kept under the same word here.
            attempted = {row[0]: row for row in GUARD.card_states(analysis)}
            self.assertEqual(
                [row[1] for row in attempted.values()],
                ["not verified", "not verified"],
            )
            self.assertEqual(
                attempted[identity("docs/impl-guides/guide.md#IMPL-01")][2],
                "implemented",
            )
            self.assertEqual(
                attempted[identity("docs/impl-guides/guide.md#IMPL-01")][3],
                GUARD.UNKNOWN_CELL,
            )

            self.write(root, "docs/impl-guides/verify.md", VERIFICATION)
            analysis = GUARD.analyze(root)

            rows = {row[0]: row for row in GUARD.card_states(analysis)}

            self.assertEqual(
                rows[identity("docs/impl-guides/guide.md#IMPL-02")][1],
                "verification open",
            )
            self.assertEqual(
                rows[identity("docs/impl-guides/guide.md#IMPL-02")][3], "partial"
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_states_report_a_planned_but_untouched_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            analysis = GUARD.analyze(root)

            rows = GUARD.card_states(analysis)

            self.assertEqual(
                rows,
                [
                    (
                        identity("docs/impl-guides/guide.md#IMPL-01"),
                        "not attempted",
                        GUARD.UNKNOWN_CELL,
                        GUARD.UNKNOWN_CELL,
                    ),
                    (
                        identity("docs/impl-guides/guide.md#IMPL-02"),
                        "not attempted",
                        GUARD.UNKNOWN_CELL,
                        GUARD.UNKNOWN_CELL,
                    ),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cards_command_prints_one_row_per_card(self) -> None:
        """In-process, so what the entry point RETURNS and PRINTS is measured.

        A CLI exercised only through a real subprocess scores as dead code while
        being fully tested, which is how `tools/*` breached its floor once already.
        The subprocess assertion below keeps the shipped entry point covered too.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            self.write(root, "docs/impl-guides/verify.md", VERIFICATION)
            stdout = io.StringIO()
            argv = ["finding_guard.py", "cards", "--root", str(root)]
            with (
                patch.object(sys, "argv", argv),
                redirect_stdout(stdout),
                redirect_stderr(io.StringIO()),
            ):
                code = GUARD.main()
            printed = stdout.getvalue()

            self.assertEqual(code, 0, printed)
            self.assertIn("cards: 2 / 1 verified", printed)
            self.assertIn("| Card | Outcome | Attempted | Verified |", printed)
            self.assertIn(
                (
                    "| `"
                    + identity("docs/impl-guides/guide.md#IMPL-01")
                    + "` | verified | implemented | verified |"
                ),
                printed,
            )
            self.assertIn(
                (
                    "| `"
                    + identity("docs/impl-guides/guide.md#IMPL-02")
                    + "` | verification open | implemented | partial |"
                ),
                printed,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cards_command_needs_no_base_and_ships_as_an_entry_point(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)

            result = self.run_guard(root, "cards")

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("cards: 2 / 0 verified", result.stdout)
            self.assertNotIn("no Git HEAD to compare with", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cards_command_fails_closed_on_an_analysis_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/audits/invalid.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"# Review\n\xff\xfe\n")

            result = self.run_guard(root, "cards")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("not valid UTF-8", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_listings_read_one_card_evidence_derivation(self) -> None:
        """Non-vacuity for the shared derivation: break `card_evidence` and BOTH
        listings must change. If `open_findings` kept a private copy, only `cards`
        would move here and this assertion would pass while the duplication stayed."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(GUARD.open_findings(analysis), [])
            self.assertTrue(
                all(row[1] == "verified" for row in GUARD.card_states(analysis))
            )

            blinded = GUARD.CardEvidence({}, {}, {}, {}, {})
            with patch.object(GUARD, "card_evidence", return_value=blinded):
                self.assertEqual(
                    [row[1] for row in GUARD.card_states(analysis)],
                    ["not attempted", "not attempted"],
                )
                self.assertEqual(
                    [state for state, _, _ in GUARD.open_findings(analysis)],
                    ["unplanned", "unplanned"],
                )


# --- IMPL-8: a finding every guide abandoned ---------------------------------
#
# Stamped names throughout, because supersession is derived from a guide's own
# minute stamp and an unstamped guide is deliberately outside the rule.

ABANDONED_SOURCE = """# Review holding one abandoned finding

## Findings
| ID | Severity | Problem |
|---|---|---|
| OP-01 | medium | carded four rounds, never verified |
| OP-02 | low | planned by an unrelated later guide |

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/abandoned-20260101-0900.md`
"""

ABANDONED_GUIDE = """# Guide {stamp}

### IMPL-01: Do the thing
**Source:** `docs/audits/abandoned-20260101-0900.md#{finding}`

## Handoff
- Source: `docs/audits/abandoned-20260101-0900.md`
- Scope: `docs/audits/abandoned-20260101-0900.md#{finding}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/abandoned-impl-guide-{stamp}.md`
"""

ABANDONED_VERIFICATION = """# Verification of {stamp}

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/abandoned-impl-guide-{stamp}.md#IMPL-01` | {outcome} | test:x |

## Handoff
- Source: `docs/impl-guides/abandoned-impl-guide-{stamp}.md`
- Scope: `docs/impl-guides/abandoned-impl-guide-{stamp}.md#IMPL-01`
- State: `{outcome}`
- Evidence: `test:suite`
- Next: `none`
"""

ABANDONED_DECISION = """# Operator decision

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/abandoned-20260101-0900.md#OP-01` | rejected | operator, session 2026-09-08 | four rounds carded it and none ever verified; the work should not be done | a third party needs the capability |

## Handoff
- Source: `docs/audits/abandoned-20260101-0900.md`
- Scope: `docs/audits/abandoned-20260101-0900.md#OP-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

CONFLICT_ERROR = "a rejection closes only work no active guide plans"


@test_level(E2E_LEVEL)
class AbandonedPlanningTests(_FindingGuardSupport, unittest.TestCase):
    """IMPL-8: an operator decision can retire a finding every guide left terminal.

    Measured as `…-1150-unclosable-finding.md#OP-01`. Each test writes the same
    shape as that case — an earlier guide with no verification at all, a later
    guide that recorded a non-`verified` outcome — and changes exactly one thing.
    """

    SOURCE_PATH = "docs/audits/abandoned-20260101-0900.md"
    FINDING = f"{SOURCE_PATH}#OP-01"

    def plan(self, root: Path, stamp: str, finding: str = "OP-01") -> None:
        self.write(
            root,
            f"docs/impl-guides/abandoned-impl-guide-{stamp}.md",
            ABANDONED_GUIDE.format(stamp=stamp, finding=finding),
        )

    def verify(self, root: Path, stamp: str, outcome: str) -> None:
        self.write(
            root,
            f"docs/impl-guides/abandoned-verify-report-{stamp}.md",
            ABANDONED_VERIFICATION.format(stamp=stamp, outcome=outcome),
        )

    def abandoned_corpus(self, root: Path) -> None:
        """Four superseded plans with no verification, and a fifth that failed."""
        self.write(root, self.SOURCE_PATH, ABANDONED_SOURCE)
        for stamp in ("20260101-1151", "20260101-1244", "20260101-1818"):
            self.plan(root, stamp)
        self.plan(root, "20260101-1905")
        self.plan(root, "20260106-2147")
        self.verify(root, "20260106-2147", "failed")
        self.write(
            root, "docs/audits/operator-decisions-20260103-1000.md", ABANDONED_DECISION
        )

    def conflicts(self, analysis: object) -> list[str]:
        return [error for error in analysis.errors if CONFLICT_ERROR in error]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_finding_every_guide_left_terminal_is_retired_by_a_decision_row(
        self,
    ) -> None:
        """The measured case: five planning cards, none ever `verified`.

        Four of the five guides recorded no outcome at all, exactly as
        `…-1151.md` and `…-1905.md` did; they are exempt because a later guide
        planning the same finding took the work over. The one guide nothing
        supersedes recorded `failed`, which is the terminal, non-verified state
        the rule is about.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.abandoned_corpus(root)

            analysis = GUARD.analyze(root)

            self.assertEqual(self.conflicts(analysis), [])
            self.assertEqual(analysis.errors, [])
            self.assertIn(identity(self.FINDING), analysis.decided)
            self.assertNotIn(
                identity(self.FINDING),
                [ref for _state, ref, _detail in GUARD.open_findings(analysis)],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_in_a_guide_nothing_supersedes_and_nothing_verified_keeps_it_open(
        self,
    ) -> None:
        """One card still in flight is enough, and it is the newest guide's card.

        The corpus is the closing one plus a later plan with no verification.
        That plan supersedes every other, carries no recorded outcome, and is
        therefore live work — so the decision row is refused exactly as before.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.abandoned_corpus(root)
            self.plan(root, "20260201-1000")

            analysis = GUARD.analyze(root)

            self.assertEqual(len(self.conflicts(analysis)), 1, analysis.errors)
            self.assertIn(
                identity(
                    "docs/impl-guides/abandoned-impl-guide-20260201-1000.md#IMPL-01"
                ),
                self.conflicts(analysis)[0],
            )
            self.assertNotIn(identity(self.FINDING), analysis.decided)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_verified_card_anywhere_refuses_the_route(self) -> None:
        """`verified` disqualifies outright — including on a superseded guide.

        The outcome is recorded against `…-1818`, which four later guides
        supersede, so this is the direction that would be easiest to lose: the
        check runs before supersession is considered, never after it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.abandoned_corpus(root)
            self.verify(root, "20260101-1818", "verified")

            analysis = GUARD.analyze(root)

            self.assertEqual(len(self.conflicts(analysis)), 1, analysis.errors)
            self.assertNotIn(self.FINDING, analysis.decided)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_supersession_is_the_finding_s_own_planning_chain_and_not_age(
        self,
    ) -> None:
        """A newer guide that plans something else takes part in nothing.

        The corpus is the closing one plus a guide two months later that plans
        `OP-02` and never touches `OP-01`. Reading supersession off corpus age
        would make that unrelated guide the yardstick, leave no `OP-01` card at
        or past it, and refuse a decision the finding's own planning chain
        admits.

        Measured while walking this card: an age-based derivation was green
        against the first version of this test, because that version asserted a
        *refusal* and over-refusing is what age-reading does. Asserting the
        admission is what discriminates the two readings.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.abandoned_corpus(root)
            self.plan(root, "20260301-1000", finding="OP-02")

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertIn(identity(self.FINDING), analysis.decided)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_only_not_checked_is_an_abstention_and_keeps_the_finding_open(
        self,
    ) -> None:
        """`not checked` settles nothing, the reading every other route already takes."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, self.SOURCE_PATH, ABANDONED_SOURCE)
            self.plan(root, "20260101-1151")
            self.verify(root, "20260101-1151", "not checked")
            self.write(
                root,
                "docs/audits/operator-decisions-20260103-1000.md",
                ABANDONED_DECISION,
            )

            analysis = GUARD.analyze(root)

            self.assertEqual(len(self.conflicts(analysis)), 1, analysis.errors)
            self.assertNotIn(self.FINDING, analysis.decided)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_route_closes_nothing_no_decision_row_names(self) -> None:
        """The mechanism admits; it never closes on its own.

        The same abandoned corpus without the decision report leaves the finding
        open, which is what separates "retirable" from "retired".
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.abandoned_corpus(root)
            (root / "docs/audits/operator-decisions-20260103-1000.md").unlink()

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.decided, set())
            self.assertIn(
                identity(self.FINDING),
                [ref for _state, ref, _detail in GUARD.open_findings(analysis)],
            )


# The mixed regression the phase contract admits only as a whole: a committed
# report verified IMPL-01, and this one re-measures it `partial` (its IV row names
# it) beside a still-`partial` IMPL-02. The cumulative routing set is `{IMPL-02}`;
# admission (`required_implementation_cards`) is `{IMPL-01, IMPL-02}`.
REPAIR_REVERIFICATION = """# Re-verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | {first} | re-measured: regression in test:first |
| `docs/impl-guides/guide.md#IMPL-02` | {second} | edge case still missing |

## Findings
| ID | Severity | Card | Problem |
|---|---|---|---|
| IV-01 | critical | `docs/impl-guides/guide.md#IMPL-01` | regressed |

## Recommendation

{recommendation}

## Handoff
- Source: `docs/impl-guides/guide.md`, `docs/impl-guides/verify.md`
- Scope: `docs/impl-guides/guide.md#{{IMPL-01,IMPL-02}}`, `IV-01`
- State: `partial`
- Evidence: `test:suite`
- Next: {next}
"""
REPAIR_REPORT = "docs/impl-guides/reverify.md"
ROUTING_ONLY = f"`/start-impl docs/impl-guides/guide.md IMPL-02 {REPAIR_REPORT}`"
ADMITTED = f"`/start-impl docs/impl-guides/guide.md IMPL-01,IMPL-02 {REPAIR_REPORT}`"
MISSING_IMPL_01 = (
    f"{REPAIR_REPORT}: `/start-impl` repair in Handoff Next names {{IMPL-02}}, "
    "but the admitted same-guide repair is exactly this report's "
    "partial/failed/blocked rows {IMPL-01, IMPL-02} (phase contract "
    "required_implementation_cards); missing IMPL-01"
)
ONLY_DOWNGRADE = f"`/start-impl docs/impl-guides/guide.md IMPL-01 {REPAIR_REPORT}`"
REPLAN_DUE = (
    f"{REPAIR_REPORT}: `/start-impl` repair in Handoff Next names {{IMPL-01}}, but "
    "`/start-impl` is not admissible: every partial/failed/blocked row of this "
    "report {IMPL-01} is a card a committed report verified, so no card is dirty "
    f"and the open target IVs require `/impl-guide {REPAIR_REPORT} <floor>` first"
)


@test_level(E2E_LEVEL)
class RepairInvocationGuardTests(_FindingGuardSupport, unittest.TestCase):
    """A verification report's `/start-impl` repair must equal contract admission.

    Measured on Asystent's 1146 head: its routing set `{IMPL-122,126,127}` omits
    IMPL-129, a card an earlier committed report verified and 1146 re-measured
    `partial`, while `begin_implementation_attempt` admits only
    `{IMPL-122,126,127,129}`. Report 1146 named the admitted set; the terminal
    ledger replayed the routing set as `repair_cards`, and nothing would have
    stopped a report from publishing that set as its command.
    """

    def reverify(
        self,
        root: Path,
        next_value: str,
        *,
        recommendation: str = "Repair the measured rows.",
        first: str = "partial",
        second: str = "partial",
    ) -> None:
        self.write(
            root,
            REPAIR_REPORT,
            REPAIR_REVERIFICATION.format(
                first=first,
                second=second,
                recommendation=recommendation,
                next=next_value,
            ),
        )

    def guard(self, root: Path, base: str = "HEAD") -> list[str]:
        analysis = GUARD.analyze(root)
        self.assertEqual(analysis.errors, [])
        return GUARD.guard_changes(root, base, analysis)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cumulative_routing_set_is_refused_naming_the_downgraded_card(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFICATION)
            self.reverify(root, ROUTING_ONLY)

            self.assertEqual(self.guard(root), [MISSING_IMPL_01])
            result = self.run_guard(root, "check", "--base", "HEAD")
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertEqual(result.stderr.splitlines(), [f"ERROR: {MISSING_IMPL_01}"])

            self.reverify(root, ADMITTED)
            self.assertEqual(self.guard(root), [])
            # The carry is untouched: the downgrade's IV row stays open work,
            # and the union still closes nothing it did not close before.
            self.assertEqual(
                [
                    (state, ref)
                    for state, ref, _detail in GUARD.open_findings(GUARD.analyze(root))
                ],
                [
                    ("verification open", identity("docs/audits/review.md#CR-02")),
                    ("unplanned", identity(f"{REPAIR_REPORT}#IV-01")),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_committed_history_is_never_refused_for_its_recommendation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFICATION)
            self.reverify(root, ROUTING_ONLY)
            self.assertEqual(self.guard(root), [MISSING_IMPL_01])
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "wrong recommendation committed")

            # A base before the commit puts the report back in `changed`; it is
            # active at HEAD, so the prospective rule leaves it alone.
            self.assertEqual(self.guard(root, "HEAD~1"), [])
            self.assertEqual(self.guard(root), [])

    def planned_then_verified(
        self, work_tree: Path, verification: str | None = VERIFICATION, *, nested=False
    ) -> Path:
        """Source and guide in one commit, `verification` in the next.

        So `HEAD~1` predates the verifying report. `verification=None` commits
        a non-lifecycle note instead, so `HEAD~1` still resolves, and `nested`
        puts `--root` two directories below the work tree, where `ls-tree`
        answers relative to it.
        """
        self.init_git(work_tree)
        root = work_tree / "base" / "project" if nested else work_tree
        root.mkdir(parents=True, exist_ok=True)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.git(work_tree, "add", ".")
        self.git(work_tree, "commit", "-qm", "source and guide")
        if verification is None:
            self.write(root, "notes.txt", "no verification yet\n")
        else:
            self.write(root, "docs/impl-guides/verify.md", verification)
        self.git(work_tree, "add", ".")
        self.git(work_tree, "commit", "-qm", "second commit")
        return root

    def preflight(self, root: Path) -> list[str]:
        """Draft preflight's reading of the same report bytes."""
        from tools import report_preflight

        artifact, _ = report_preflight._guard()._artifact_from_text(
            REPAIR_REPORT, (root / REPAIR_REPORT).read_text(encoding="utf-8")
        )
        return report_preflight.repair_invocation_errors(artifact, REPAIR_REPORT, root)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_verdict_is_the_same_at_every_base(self) -> None:
        """`latest-changes-review-20260928-1654.md#LCR-01`, through the public CLI.

        A base older than the verifying report put it in `changed`, which
        dropped it from history: the only-downgrade repair passed `check --base
        HEAD~1` and failed `--base HEAD` and preflight. History is now what HEAD
        holds, so the base only chooses which reports are checked.
        """
        cases = (
            (
                "only downgrade, same-guide repair",
                "verified",
                ONLY_DOWNGRADE,
                [REPLAN_DUE],
            ),
            (
                "only downgrade, IV replan",
                "verified",
                f"`/impl-guide {REPAIR_REPORT} medium`",
                [],
            ),
            ("mixed, routing set", "partial", ROUTING_ONLY, [MISSING_IMPL_01]),
            ("mixed, admission set", "partial", ADMITTED, []),
        )
        for nested in (False, True):
            for name, second, next_value, expected in cases:
                with (
                    self.subTest(nested=nested, case=name),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = self.planned_then_verified(Path(directory), nested=nested)
                    self.reverify(root, next_value, second=second)
                    self.assertEqual(self.preflight(root), expected)
                    for base in ("HEAD", "HEAD~1"):
                        result = self.run_guard(root, "check", "--base", base)
                        self.assertEqual(
                            (base, int(bool(expected)), result.stderr.splitlines()),
                            (
                                base,
                                result.returncode,
                                [f"ERROR: {error}" for error in expected],
                            ),
                            result.stdout,
                        )
                        self.assertEqual(self.guard(root, base), expected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_history_is_the_reports_active_at_head(self) -> None:
        """Only a committed, active report verifies; the report under check never does."""
        edited = VERIFICATION.replace(
            "| verified | test:first |", "| partial | test:first |"
        )
        stub = VERIFICATION.split("\n## Handoff\n", 1)[0] + "\n"
        immutable = (
            "docs/impl-guides/verify.md: committed lifecycle artifact is "
            "immutable; write a new file"
        )
        unfinished = (
            "docs/impl-guides/verify.md: lifecycle rows require a complete Handoff"
        )
        # (case, committed verification, working-tree verification,
        #  preflight's refusals, the guard's full errors per base)
        for name, verification, untracked, refused, expected in (
            # A working-tree edit of a committed report cannot rewrite history:
            # the repair is refused at both bases, beside HEAD's immutability error.
            (
                "edited committed report",
                VERIFICATION,
                edited,
                [REPLAN_DUE],
                {"HEAD": [REPLAN_DUE, immutable], "HEAD~1": [REPLAN_DUE]},
            ),
            # A Handoff-less stub committed first is not history, whatever it lists.
            ("committed stub", stub, None, [], {"HEAD": [], "HEAD~1": [unfinished]}),
            # Nor is a report that was never committed.
            ("untracked report", None, VERIFICATION, [], {"HEAD": [], "HEAD~1": []}),
        ):
            with (
                self.subTest(name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = self.planned_then_verified(Path(directory), verification)
                if untracked is not None:
                    self.write(root, "docs/impl-guides/verify.md", untracked)
                self.reverify(root, ONLY_DOWNGRADE, second="verified")
                self.assertEqual(self.preflight(root), refused)
                for base, errors in expected.items():
                    self.assertEqual((base, self.guard(root, base)), (base, errors))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_crlf_checkout_reads_its_history_without_git(self) -> None:
        # An `autocrlf` checkout writes CRLF over LF blobs, so no file hashes
        # to its blob as it stands; once CRLF becomes LF it is the blob, and
        # the history is read from those bytes without one `cat-file`.
        with tempfile.TemporaryDirectory() as directory:
            root = self.planned_then_verified(Path(directory))
            self.git(root, "config", "core.autocrlf", "true")
            (root / "docs/impl-guides/verify.md").unlink()
            self.git(root, "checkout", "--", "docs/impl-guides/verify.md")
            self.assertEqual(
                (root / "docs/impl-guides/verify.md").read_bytes(),
                VERIFICATION.replace("\n", "\r\n").encode(),
            )
            self.reverify(root, ONLY_DOWNGRADE, second="verified")
            reads: list[list[str]] = []
            run = GUARD.subprocess.run

            def recorded(*args, **kwargs):
                if "cat-file" in args[0]:
                    reads.append(args[0])
                return run(*args, **kwargs)

            with patch.object(GUARD.subprocess, "run", side_effect=recorded):
                verdicts = {base: self.guard(root, base) for base in ("HEAD", "HEAD~1")}
            self.assertEqual(
                (verdicts, reads),
                ({"HEAD": [REPLAN_DUE], "HEAD~1": [REPLAN_DUE]}, []),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_unreadable_history_fails_closed_at_every_base(self) -> None:
        # A git that never answers is an error, never an empty history that
        # would let the only-downgrade repair through again.
        immutable = (
            "ERROR: docs/impl-guides/verify.md: committed lifecycle artifact is "
            "immutable; write a new file"
        )
        edited = VERIFICATION.replace(
            "| verified | test:first |", "| partial | test:first |"
        )
        for wedged, working_tree, expected in (
            # Only an edited committed report sends its history to `cat-file`.
            (
                "cat-file",
                edited,
                {
                    "HEAD": [immutable, "ERROR: git cat-file timed out (60s)"],
                    "HEAD~1": ["ERROR: git cat-file timed out (60s)"],
                },
            ),
            (
                "ls-tree",
                None,
                {
                    "HEAD": ["ERROR: git ls-tree timed out (60s)"],
                    "HEAD~1": ["ERROR: git ls-tree timed out (60s)"],
                },
            ),
        ):
            with (
                self.subTest(wedged),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = self.planned_then_verified(Path(directory))
                if working_tree is not None:
                    self.write(root, "docs/impl-guides/verify.md", working_tree)
                self.reverify(root, ONLY_DOWNGRADE, second="verified")
                for base, lines in expected.items():
                    code, stderr = self.run_guard_in_process(
                        root, "check", "--base", base, wedge=self.wedged_git(wedged)
                    )
                    self.assertEqual(
                        (base, code, stderr.splitlines()), (base, 1, lines)
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_only_downgrade_routes_to_the_target_iv_replan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFICATION)
            self.reverify(
                root,
                f"`/start-impl docs/impl-guides/guide.md IMPL-01 {REPAIR_REPORT}`",
                second="verified",
            )

            self.assertEqual(
                self.guard(root),
                [
                    f"{REPAIR_REPORT}: `/start-impl` repair in Handoff Next names "
                    "{IMPL-01}, but `/start-impl` is not admissible: every "
                    "partial/failed/blocked row of this report {IMPL-01} is a card "
                    "a committed report verified, so no card is dirty and the open "
                    f"target IVs require `/impl-guide {REPAIR_REPORT} <floor>` first"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_repair_named_where_nothing_is_repairable_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFICATION)
            self.reverify(
                root,
                "`/start-impl docs/impl-guides/guide.md IMPL-02`",
                first="not checked",
                second="verified",
            )

            self.assertEqual(
                self.guard(root),
                [
                    f"{REPAIR_REPORT}: `/start-impl` repair in Handoff Next names "
                    "{IMPL-02}, but no card of this report is partial, failed or "
                    "blocked, so no same-guide repair is admissible"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_prose_around_the_span_and_the_other_strict_forms_are_still_read(
        self,
    ) -> None:
        for next_value in (
            f"`BOUND` operator gate — with a new budget, {ROUTING_ONLY}",
            "`/start-impl docs/impl-guides/guide.md IMPL-02`",
            "`/start-impl docs/plumbrule/impl-guides/guide.md IMPL-02 "
            "docs/plumbrule/impl-guides/reverify.md`",
        ):
            with (
                self.subTest(next_value=next_value),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.verified_round(root, VERIFICATION)
                self.reverify(root, next_value)
                self.assertEqual(self.guard(root), [MISSING_IMPL_01])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_span_of_any_other_shape_is_ignored_not_guessed_about(self) -> None:
        for next_value in (
            f"`/start-impl docs/impl-guides/other.md IMPL-02 {REPAIR_REPORT}`",
            "`/start-impl docs/impl-guides/guide.md IMPL-02 "
            "docs/impl-guides/verify.md`",
            f"`/start-impl docs/impl-guides/guide.md IMPL-01, IMPL-02 {REPAIR_REPORT}`",
            "`/start-impl docs/impl-guides/guide.md`",
            "/start-impl docs/impl-guides/guide.md IMPL-02 (no code span)",
            f"<!-- {ROUTING_ONLY} --> `none`",
        ):
            with (
                self.subTest(next_value=next_value),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.verified_round(root, VERIFICATION)
                self.reverify(root, next_value)
                self.assertEqual(self.guard(root), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_recommendation_section_span_is_checked_too(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFICATION)
            self.reverify(
                root,
                "`none`",
                recommendation=f"Repair with {ROUTING_ONLY} once funded.",
            )

            self.assertEqual(
                self.guard(root),
                [MISSING_IMPL_01.replace("in Handoff Next", "in ## Recommendation")],
            )
            self.reverify(
                root,
                "`none`",
                recommendation=f"```text\n{ROUTING_ONLY}\n```",
            )
            self.assertEqual(self.guard(root), [])
