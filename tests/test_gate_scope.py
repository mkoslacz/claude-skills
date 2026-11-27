"""Unit tests for `tests/gate_scope.py`, the shared declared-class gate mechanism.

The mechanism is what six sibling reader modules are about to consume, so a wrong
seam here silently narrows six gates at once — a gate that looks alive and checks
nothing, which is the failure `OP-01`
(`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`) exists to
end. Every refusal is exercised here, on the shared module itself, rather than
being discovered six modules later.

This module is not a gate reader: it is deliberately absent from
`tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS`, so reddening it blocks no
staged role.
"""

from __future__ import annotations

import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.gate_scope import (
    CORPUS_SWEEP_SCOPE,
    E2E_LEVEL,
    GATE_SCOPE_ATTRIBUTE,
    GATE_SCOPE_ENVIRONMENT,
    GATE_SCOPES,
    GATE_SELECTORS,
    INTEGRATION_LEVEL,
    SCOPE_GATES,
    STAGED_ARTIFACT_SCOPE,
    STAGED_SUBJECT_ENVIRONMENT,
    TEST_LEVEL_ATTRIBUTE,
    TEST_LEVELS,
    UNDECLARED_TEST_LEVEL,
    UNIT_LEVEL,
    WHOLE_TREE_SCOPE,
    artifact_minute_stamp,
    declared_gate_scopes,
    declared_test_level,
    flatten_suite,
    gate_document_subjects,
    gate_scope,
    gate_scope_load_tests,
    is_fixture_document,
    gate_scopes_running,
    level_census,
    module_test_cases,
    narrow_to_staged_subject,
    newest_document,
    staged_subject_paths,
    sweeping_the_whole_corpus,
    test_level,
)

ROOT = Path(__file__).resolve().parents[1]


class Undeclared(unittest.TestCase):
    """A test declaring nothing. It must run in BOTH gates, never neither."""

    def test_nothing(self) -> None:
        pass


@gate_scope(STAGED_ARTIFACT_SCOPE)
class StagedOnly(unittest.TestCase):
    def test_nothing(self) -> None:
        pass


@gate_scope(WHOLE_TREE_SCOPE)
class WholeTreeOnly(unittest.TestCase):
    def test_nothing(self) -> None:
        pass


@gate_scope(CORPUS_SWEEP_SCOPE)
class Sweep(unittest.TestCase):
    def test_nothing(self) -> None:
        pass


@gate_scope(WHOLE_TREE_SCOPE)
class Mixed(unittest.TestCase):
    """A class declaration a method may override — the method wins."""

    def test_inherited(self) -> None:
        pass

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_own(self) -> None:
        pass


class LevelUndeclared(unittest.TestCase):
    """A test declaring no architecture level. It must read as `integration`."""

    def test_nothing(self) -> None:
        pass


@test_level(UNIT_LEVEL)
class LevelUnit(unittest.TestCase):
    def test_nothing(self) -> None:
        pass


@test_level(E2E_LEVEL)
class LevelMixed(unittest.TestCase):
    """A class declaration a method may override — the method wins."""

    def test_inherited(self) -> None:
        pass

    @test_level(UNIT_LEVEL)
    def test_own(self) -> None:
        pass


def _cases(case: type[unittest.TestCase]) -> dict[str, unittest.TestCase]:
    loader = unittest.TestLoader()
    return {
        test._testMethodName: test
        for test in flatten_suite(loader.loadTestsFromTestCase(case))
    }


class VocabularyTests(unittest.TestCase):
    def test_corpus_sweep_is_a_declarable_class_and_not_a_gate(self) -> None:
        # The distinction the whole mechanism rests on: a sweep is ONE check with a
        # restrictable subject, so it is declarable; it is not a gate a selector may
        # name, because there is no third gate to run it in.
        self.assertIn(CORPUS_SWEEP_SCOPE, GATE_SCOPES)
        self.assertNotIn(CORPUS_SWEEP_SCOPE, GATE_SELECTORS)
        self.assertEqual(
            GATE_SELECTORS, frozenset({STAGED_ARTIFACT_SCOPE, WHOLE_TREE_SCOPE})
        )
        self.assertEqual(set(SCOPE_GATES), set(GATE_SCOPES))
        self.assertEqual(SCOPE_GATES[CORPUS_SWEEP_SCOPE], GATE_SELECTORS)

    def test_the_three_class_names_are_distinct(self) -> None:
        self.assertEqual(
            len({STAGED_ARTIFACT_SCOPE, WHOLE_TREE_SCOPE, CORPUS_SWEEP_SCOPE}), 3
        )
        self.assertEqual(len(GATE_SCOPES), 3)


class DeclarationTests(unittest.TestCase):
    def test_an_unknown_scope_name_is_refused_at_declaration(self) -> None:
        with self.assertRaisesRegex(ValueError, "unknown gate scope"):
            gate_scope("per-artifact")

    def test_a_gate_that_is_not_a_class_cannot_be_declared(self) -> None:
        # `corpus-sweep` IS declarable; a selector-only name that is not a class
        # would not be. The refusal message names the three declarable classes so
        # the author is told what to write instead.
        with self.assertRaises(ValueError) as raised:
            gate_scope("staged-artifacts")
        self.assertIn(CORPUS_SWEEP_SCOPE, str(raised.exception))
        self.assertIn(STAGED_ARTIFACT_SCOPE, str(raised.exception))
        self.assertIn(WHOLE_TREE_SCOPE, str(raised.exception))

    def test_one_unknown_name_beside_a_known_one_is_still_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "unknown gate scope"):
            gate_scope(STAGED_ARTIFACT_SCOPE, "nonsense")

    def test_a_declaration_lands_on_the_subject_it_decorates(self) -> None:
        self.assertEqual(
            getattr(StagedOnly, GATE_SCOPE_ATTRIBUTE), (STAGED_ARTIFACT_SCOPE,)
        )
        self.assertIsNone(getattr(Undeclared, GATE_SCOPE_ATTRIBUTE, None))

    def test_a_methods_own_declaration_wins_over_its_class(self) -> None:
        cases = _cases(Mixed)
        self.assertEqual(
            declared_gate_scopes(cases["test_inherited"]), (WHOLE_TREE_SCOPE,)
        )
        self.assertEqual(
            declared_gate_scopes(cases["test_own"]), (STAGED_ARTIFACT_SCOPE,)
        )

    def test_an_undeclared_test_declares_nothing_rather_than_a_default(self) -> None:
        # `()` is what makes an undeclared test *visible* as a census defect. A
        # decorator that silently defaulted to a class would hide it.
        self.assertEqual(declared_gate_scopes(_cases(Undeclared)["test_nothing"]), ())


class GatesRunningTests(unittest.TestCase):
    def test_an_undeclared_test_runs_in_both_gates_never_neither(self) -> None:
        running = gate_scopes_running(_cases(Undeclared)["test_nothing"])
        self.assertEqual(running, GATE_SELECTORS)
        self.assertEqual(len(running), 2)

    def test_a_corpus_sweep_runs_in_both_gates_over_two_subjects(self) -> None:
        # Both gates, one check. The staged gate narrows its subject rather than
        # running a second, different check — `staged_subject_paths` is the seam
        # that hands it the narrower subject.
        self.assertEqual(
            gate_scopes_running(_cases(Sweep)["test_nothing"]), GATE_SELECTORS
        )

    def test_each_single_class_declaration_runs_in_exactly_one_gate(self) -> None:
        for case, expected in (
            (StagedOnly, STAGED_ARTIFACT_SCOPE),
            (WholeTreeOnly, WHOLE_TREE_SCOPE),
        ):
            with self.subTest(scope=expected):
                running = gate_scopes_running(_cases(case)["test_nothing"])
                self.assertEqual(running, frozenset({expected}))
                self.assertEqual(len(running), 1)


class TestLevelDeclarationTests(unittest.TestCase):
    """`CR-02`'s second axis: architecture level, orthogonal to `gate_scope`."""

    def test_an_unknown_level_is_refused_at_declaration(self) -> None:
        with self.assertRaisesRegex(ValueError, "unknown test level"):
            test_level("smoke")

    def test_the_three_level_names_are_distinct(self) -> None:
        self.assertEqual(len({UNIT_LEVEL, INTEGRATION_LEVEL, E2E_LEVEL}), 3)
        self.assertEqual(len(TEST_LEVELS), 3)

    def test_a_declaration_lands_on_the_subject_it_decorates(self) -> None:
        self.assertEqual(getattr(LevelUnit, TEST_LEVEL_ATTRIBUTE), UNIT_LEVEL)
        self.assertIsNone(getattr(LevelUndeclared, TEST_LEVEL_ATTRIBUTE, None))

    def test_a_methods_own_declaration_wins_over_its_class(self) -> None:
        cases = _cases(LevelMixed)
        self.assertEqual(declared_test_level(cases["test_inherited"]), E2E_LEVEL)
        self.assertEqual(declared_test_level(cases["test_own"]), UNIT_LEVEL)

    def test_an_undeclared_test_reads_as_integration_never_unit(self) -> None:
        # The safe default: a test nobody classified yet must not be able to hide
        # inside the "fast, in-memory" bucket by omission.
        level = declared_test_level(_cases(LevelUndeclared)["test_nothing"])
        self.assertEqual(level, UNDECLARED_TEST_LEVEL)
        self.assertEqual(level, INTEGRATION_LEVEL)
        self.assertNotEqual(level, UNIT_LEVEL)


class LevelCensusTests(unittest.TestCase):
    def test_every_level_is_a_key_even_at_zero(self) -> None:
        census = level_census(list(_cases(LevelUnit).values()))
        self.assertEqual(census, {"unit": 1, "integration": 0, "e2e": 0})

    def test_a_mixed_case_counts_each_test_under_its_own_declaration(self) -> None:
        census = level_census(list(_cases(LevelMixed).values()))
        self.assertEqual(census, {"unit": 1, "integration": 0, "e2e": 1})

    def test_an_undeclared_case_counts_as_integration(self) -> None:
        census = level_census(list(_cases(LevelUndeclared).values()))
        self.assertEqual(census, {"unit": 0, "integration": 1, "e2e": 0})

    def test_an_empty_case_list_still_names_every_level_at_zero(self) -> None:
        self.assertEqual(level_census([]), {"unit": 0, "integration": 0, "e2e": 0})


class LoadTestsSelectionTests(unittest.TestCase):
    """Both directions of the selector, over one suite holding every class."""

    def suite(self) -> unittest.TestSuite:
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        for case in (Undeclared, StagedOnly, WholeTreeOnly, Sweep, Mixed):
            suite.addTests(loader.loadTestsFromTestCase(case))
        return suite

    def selected(self, scope: str | None) -> set[str]:
        environment = dict(os.environ)
        environment.pop(GATE_SCOPE_ENVIRONMENT, None)
        if scope is not None:
            environment[GATE_SCOPE_ENVIRONMENT] = scope
        load_tests = gate_scope_load_tests()
        with patch.dict(os.environ, environment, clear=True):
            return {
                test.id().rsplit(".", 2)[-2] + "." + test._testMethodName
                for test in flatten_suite(
                    load_tests(unittest.TestLoader(), self.suite(), None)
                )
            }

    def test_an_unset_selector_returns_the_standard_suite_untouched(self) -> None:
        # `tools/concurrent_test_run.py` sets nothing, so the whole-tree gate keeps
        # running every module whole and no check leaves the tree.
        load_tests = gate_scope_load_tests()
        environment = dict(os.environ)
        environment.pop(GATE_SCOPE_ENVIRONMENT, None)
        standard = self.suite()
        with patch.dict(os.environ, environment, clear=True):
            self.assertIs(load_tests(unittest.TestLoader(), standard, None), standard)

    def test_a_blank_selector_is_treated_as_unset(self) -> None:
        load_tests = gate_scope_load_tests()
        standard = self.suite()
        with patch.dict(os.environ, {GATE_SCOPE_ENVIRONMENT: "   "}):
            self.assertIs(load_tests(unittest.TestLoader(), standard, None), standard)

    def test_the_staged_selector_takes_staged_sweeps_undeclared_and_no_others(
        self,
    ) -> None:
        self.assertEqual(
            self.selected(STAGED_ARTIFACT_SCOPE),
            {
                "Undeclared.test_nothing",
                "StagedOnly.test_nothing",
                "Sweep.test_nothing",
                "Mixed.test_own",
            },
        )

    def test_the_whole_tree_selector_takes_whole_tree_sweeps_and_undeclared(
        self,
    ) -> None:
        self.assertEqual(
            self.selected(WHOLE_TREE_SCOPE),
            {
                "Undeclared.test_nothing",
                "WholeTreeOnly.test_nothing",
                "Sweep.test_nothing",
                "Mixed.test_inherited",
            },
        )

    def test_the_two_selections_lose_nothing_between_them(self) -> None:
        # The union covers the whole suite: no declaration can send a test to
        # neither gate, which is the property that makes a partial split safe.
        both = self.selected(STAGED_ARTIFACT_SCOPE) | self.selected(WHOLE_TREE_SCOPE)
        self.assertEqual(both, self.selected(None))

    def test_a_selector_naming_the_sweep_class_is_refused(self) -> None:
        # A class is declarable, a gate is not: there is no third gate to run a
        # sweep in, so asking for one is a launch defect and not a narrower run.
        with (
            patch.dict(os.environ, {GATE_SCOPE_ENVIRONMENT: CORPUS_SWEEP_SCOPE}),
            self.assertRaisesRegex(RuntimeError, "names no declared gate class"),
        ):
            gate_scope_load_tests()(unittest.TestLoader(), self.suite(), None)

    def test_a_selector_naming_nothing_at_all_is_refused_by_name(self) -> None:
        with (
            patch.dict(os.environ, {GATE_SCOPE_ENVIRONMENT: "per-artifact"}),
            self.assertRaises(RuntimeError) as raised,
        ):
            gate_scope_load_tests()(unittest.TestLoader(), self.suite(), None)
        self.assertIn("per-artifact", str(raised.exception))
        self.assertIn(GATE_SCOPE_ENVIRONMENT, str(raised.exception))


class StagedSubjectRefusalTests(unittest.TestCase):
    """Every way `LIFECYCLE_GATE_STAGED_PATHS` can be something else."""

    def unset(self) -> dict[str, str]:
        environment = dict(os.environ)
        environment.pop(STAGED_SUBJECT_ENVIRONMENT, None)
        return environment

    def test_an_unset_environment_binds_no_subject_and_is_not_an_empty_set(
        self,
    ) -> None:
        # `None` and `frozenset()` are different states and only the first may
        # leave a sweep reading the whole corpus.
        with patch.dict(os.environ, self.unset(), clear=True):
            self.assertIsNone(staged_subject_paths())
            self.assertTrue(sweeping_the_whole_corpus())

    def test_a_blank_environment_binds_no_subject(self) -> None:
        with patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: "  "}):
            self.assertIsNone(staged_subject_paths())
            self.assertTrue(sweeping_the_whole_corpus())

    def test_the_shape_the_dispatcher_writes_is_parsed(self) -> None:
        written = json.dumps(
            ["docs/audits/a.md", "docs/impl-guides/b.md"], separators=(",", ":")
        )
        with patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: written}):
            self.assertEqual(
                staged_subject_paths(),
                frozenset({"docs/audits/a.md", "docs/impl-guides/b.md"}),
            )
            self.assertFalse(sweeping_the_whole_corpus())

    def test_malformed_json_raises_rather_than_narrowing(self) -> None:
        for raw in ("[", "not json", "{'a': 1}"):
            with (
                self.subTest(raw=raw),
                patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: raw}),
                self.assertRaises(RuntimeError) as raised,
            ):
                staged_subject_paths()
            self.assertIn(STAGED_SUBJECT_ENVIRONMENT, str(raised.exception))
            self.assertIsInstance(raised.exception.__cause__, json.JSONDecodeError)

    def test_a_shape_that_is_not_a_non_empty_array_of_strings_is_refused(self) -> None:
        # Each carries the offending value, so a hand-written environment says what
        # it actually was rather than only that it was wrong.
        for raw, offending in (
            ('"docs/audits/a.md"', "'docs/audits/a.md'"),
            ("[]", "[]"),
            ("{}", "{}"),
            ("null", "None"),
            ("[1]", "[1]"),
            ('["docs/audits/a.md", null]', "None"),
        ):
            with (
                self.subTest(raw=raw),
                patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: raw}),
                self.assertRaises(RuntimeError) as raised,
            ):
                staged_subject_paths()
            message = str(raised.exception)
            self.assertIn("non-empty JSON array", message)
            self.assertIn(offending, message)

    def test_an_unsafe_path_is_refused_and_named(self) -> None:
        for path in (
            "/etc/passwd",
            "../outside.md",
            "docs/../../outside.md",
            "docs\\a.md",
            " docs/a.md",
            "docs/a.md ",
            "",
        ):
            with (
                self.subTest(path=path),
                patch.dict(
                    os.environ, {STAGED_SUBJECT_ENVIRONMENT: json.dumps([path])}
                ),
                self.assertRaises(RuntimeError) as raised,
            ):
                staged_subject_paths()
            message = str(raised.exception)
            self.assertIn("unsafe subject", message)
            self.assertIn(repr(path), message)

    def test_one_unsafe_path_refuses_the_whole_subject(self) -> None:
        # Dropping it would narrow every sweep onto LESS than was staged — a
        # shortened subject is a silent false green, so the run ends instead.
        raw = json.dumps(["docs/audits/a.md", "../outside.md"])
        with (
            patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: raw}),
            self.assertRaisesRegex(RuntimeError, "unsafe subject"),
        ):
            staged_subject_paths()


class NarrowingTests(unittest.TestCase):
    def test_no_bound_subject_keeps_every_subject(self) -> None:
        subjects = [("docs/audits/a.md", 1), ("docs/audits/b.md", 2)]
        self.assertEqual(narrow_to_staged_subject(subjects, None), subjects)

    def test_narrowing_is_membership_by_exact_record_never_by_prefix(self) -> None:
        subjects = [
            ("docs/audits/a.md", 1),
            ("docs/audits/a.md.bak", 2),
            ("docs/audits/b.md", 3),
        ]
        self.assertEqual(
            narrow_to_staged_subject(subjects, frozenset({"docs/audits/a.md"})),
            [("docs/audits/a.md", 1)],
        )

    def test_two_staged_paths_bind_both_in_the_original_order(self) -> None:
        subjects = [
            ("docs/audits/b.md", 1),
            ("docs/audits/a.md", 2),
            ("docs/audits/c.md", 3),
        ]
        self.assertEqual(
            narrow_to_staged_subject(
                subjects, frozenset({"docs/audits/a.md", "docs/audits/b.md"})
            ),
            [("docs/audits/b.md", 1), ("docs/audits/a.md", 2)],
        )

    def test_a_staged_path_no_subject_carries_narrows_to_nothing(self) -> None:
        subjects = [("docs/audits/a.md", 1)]
        self.assertEqual(
            narrow_to_staged_subject(subjects, frozenset({"docs/audits/z.md"})), []
        )


GUIDE = "docs/impl-guides/a-impl-guide-20260101-0900"
OLD_REPORT = f"{GUIDE}-impl-report-20260101-1000.md"
NEW_REPORT = f"{GUIDE}-impl-report-20260102-0800.md"
# Its predecessor's stamp is later than its own: only the last stamp orders it.
LATE_PREFIX_REPORT = (
    "docs/impl-guides/z-impl-guide-20991231-2359-impl-report-20260101-1100.md"
)


class ArtifactMinuteStampTests(unittest.TestCase):
    def test_the_artifacts_own_stamp_is_the_last_one_in_its_file_name(self) -> None:
        self.assertEqual(artifact_minute_stamp(NEW_REPORT), "202601020800")
        self.assertEqual(artifact_minute_stamp(LATE_PREFIX_REPORT), "202601011100")

    def test_a_directory_component_never_supplies_a_stamp(self) -> None:
        self.assertIsNone(artifact_minute_stamp("docs/20260101-0900/report-v3.md"))

    def test_a_longer_digit_run_is_not_a_stamp(self) -> None:
        self.assertIsNone(artifact_minute_stamp("docs/audits/x-120260101-09001.md"))


class NewestDocumentTests(unittest.TestCase):
    def test_the_greatest_own_stamp_wins_whatever_the_input_order(self) -> None:
        subjects = [(LATE_PREFIX_REPORT, 3), (NEW_REPORT, 2), (OLD_REPORT, 1)]
        self.assertEqual(newest_document(subjects), (NEW_REPORT, 2))
        self.assertEqual(newest_document(list(reversed(subjects))), (NEW_REPORT, 2))

    def test_equal_stamps_resolve_by_path_deterministically(self) -> None:
        left = "docs/audits/a-20260101-0900.md"
        right = "docs/audits/b-20260101-0900.md"
        self.assertEqual(newest_document([(right, 2), (left, 1)]), (right, 2))
        self.assertEqual(newest_document([(left, 1), (right, 2)]), (right, 2))

    def test_a_fixture_directory_is_never_the_newest_document(self) -> None:
        fixture = "docs/impl-guides/d2-fixtures/role-valid-impl-report-20990101-0000.md"
        self.assertTrue(is_fixture_document(fixture))
        self.assertTrue(is_fixture_document("docs/fixtures/a-20990101-0000.md"))
        self.assertFalse(is_fixture_document("docs/audits/fixtures-20990101-0000.md"))
        self.assertEqual(
            newest_document([(fixture, 1), (OLD_REPORT, 2)]), (OLD_REPORT, 2)
        )

    def test_an_unstamped_path_is_never_chosen(self) -> None:
        self.assertEqual(
            newest_document([("docs/audits/report-v9.md", 1), (OLD_REPORT, 2)]),
            (OLD_REPORT, 2),
        )
        self.assertIsNone(newest_document([("docs/audits/report-v9.md", 1)]))
        self.assertIsNone(newest_document([]))


class GateDocumentSubjectsTests(unittest.TestCase):
    SUBJECTS = [(OLD_REPORT, "old"), (NEW_REPORT, "new")]

    def test_the_whole_tree_gate_reads_exactly_the_newest_document(self) -> None:
        self.assertEqual(
            gate_document_subjects(
                self.SUBJECTS, role="implementation report", staged=None
            ),
            [(NEW_REPORT, "new")],
        )

    def test_a_newest_document_older_than_the_rule_skips_and_never_falls_back(
        self,
    ) -> None:
        with self.assertRaises(unittest.SkipTest) as raised:
            gate_document_subjects(
                self.SUBJECTS,
                role="implementation report",
                staged=None,
                predates=frozenset({NEW_REPORT}),
                boundary="rule commit abc1234",
            )
        self.assertEqual(
            str(raised.exception),
            f"the newest implementation report, {NEW_REPORT}, predates rule commit "
            "abc1234; the check reads only the newest document and never falls back "
            "to an older one",
        )

    def test_a_role_without_a_stamped_document_skips_by_name(self) -> None:
        with self.assertRaises(unittest.SkipTest) as raised:
            gate_document_subjects([], role="guide", staged=None)
        self.assertEqual(
            str(raised.exception), "no stamped guide is tracked; nothing to read"
        )

    def test_a_bound_staged_subject_reads_only_what_it_names(self) -> None:
        self.assertEqual(
            gate_document_subjects(
                self.SUBJECTS, role="report", staged=frozenset({OLD_REPORT})
            ),
            [(OLD_REPORT, "old")],
        )

    def test_a_staged_subject_naming_no_admissible_document_skips(self) -> None:
        for staged, predates in (
            (frozenset({"docs/audits/other.md"}), None),
            (frozenset({OLD_REPORT}), frozenset({OLD_REPORT})),
        ):
            with (
                self.subTest(staged=sorted(staged)),
                self.assertRaises(unittest.SkipTest),
            ):
                gate_document_subjects(
                    self.SUBJECTS, role="report", staged=staged, predates=predates
                )


class ModuleCensusTests(unittest.TestCase):
    def test_module_test_cases_reads_the_modules_own_classes(self) -> None:
        found = {test.id().rsplit(".", 2)[-2] for test in module_test_cases(__name__)}
        self.assertIn("Undeclared", found)
        self.assertIn("Sweep", found)
        self.assertIn("ModuleCensusTests", found)

    def test_module_test_cases_bypasses_the_running_selection(self) -> None:
        # The census must count what the module HAS, not what the gate selected,
        # or a module can never see the undeclared test the selector already
        # dropped. Measured by asking under a selector that drops most of them.
        with patch.dict(os.environ, {GATE_SCOPE_ENVIRONMENT: STAGED_ARTIFACT_SCOPE}):
            under_selector = len(module_test_cases(__name__))
        environment = dict(os.environ)
        environment.pop(GATE_SCOPE_ENVIRONMENT, None)
        with patch.dict(os.environ, environment, clear=True):
            unselected = len(module_test_cases(__name__))
        self.assertEqual(under_selector, unselected)
        self.assertGreater(unselected, 0)


class DiscoveryTests(unittest.TestCase):
    def test_the_shared_helper_is_not_collected_by_the_published_runner(self) -> None:
        # Run the runner's own discovery rather than asserting the filename
        # pattern: a helper named `test*.py` would be collected, produce no
        # coverage shard, and be refused by name as a lost worker.
        #
        # The helper's module name is DERIVED from the module actually imported
        # above, never spelled here: spelling it would leave this test green after
        # a rename that starts the very collection it is guarding against.
        from tests import gate_scope as helper
        from tools.concurrent_test_run import discover_modules

        helper_module = f"tests.{Path(helper.__file__ or '').stem}"
        modules = set(discover_modules(ROOT))
        self.assertNotIn(helper_module, modules)
        self.assertIn("tests.test_gate_scope", modules)

    def test_this_module_is_not_a_gate_reader(self) -> None:
        # Absent from the dispatcher's table, so reddening it blocks no staged
        # role and the round repairing it can commit its own evidence.
        from tools import lifecycle_gate_dispatch as dispatch

        launched = {
            str(command.argv[-1]) for command in dispatch.GATE_COMMANDS.values()
        }
        self.assertNotIn("tests.test_gate_scope", launched)
        self.assertNotIn("tests.gate_scope", launched)


if __name__ == "__main__":
    unittest.main()
