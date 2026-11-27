"""Third shard of tests/test_report_content_contract.py, split off `_2` by whole TestCase.

`docs/audits/pragmatic-review-report-v73.md#CR-01`: `_2` ran 1,135 s at `4becae3` and was
killed at the 1,800 s module bound in all three throttled runs at `740408f`. Its two
heaviest classes cannot share a process and stay under the bound's margin:
`DirectProtectedAdmissionInVerificationReportsTests` (456 s alone) stays in `_2`, because
its tests patch `_2`'s own `globals()`; `BoundDispatchReportTests` (295 s alone) and the
classes below move here unchanged. `BoundDispatchReportTests` reaches its fixture class
through `base`, never by importing a TestCase by name, so nothing is collected twice.
`_2` re-exports every moved name by attribute, so a committed reading that names it on
`_2`, or on the first module through `_2`, still resolves.
"""

from __future__ import annotations

import os
import tempfile
import unittest

from collections.abc import (
    Mapping,
    Sequence,
)
from pathlib import Path
from tests.contract_support import ROOT
from tests.gate_scope import gate_scope_load_tests
from tests.test_report_content_contract import (
    GUARD,
    IMPLEMENTATION_REPORT_ROLE,
    _init_test_git_repository,
    _test_git,
    detached_table_row_cells,
    exact_h2_section_bounds,
    git_output,
    indexed_report_inventory,
    mandated_report_columns,
    markdown_table_cells,
    markdown_table_match,
    partition_report_corpus,
    paths_added_before,
    reader_visible_markdown,
    report_section_table,
    staged_subject_paths,
    sweeping_the_whole_corpus,
    tracked_report_corpus,
)
from typing import Any
from unittest.mock import patch

from tests import test_report_content_contract as shard_1
from tests import test_report_content_contract_2 as shard_2
from tests.test_report_content_contract_2 import (
    CORPUS_SWEEP_SCOPE,
    DELIBERATE_OMISSION_LEAD,
    DETACHED_TABLE_BARRIER_FIXTURES,
    GUIDE_DOCUMENT_ROLE,
    GUIDE_FINDING_COVERAGE_BOUNDARY_GUIDE,
    GUIDE_FINDING_COVERAGE_RULE_COMMIT,
    IMPLEMENTATION_SECTION_BOUNDARY_WITNESS,
    INSTALLATION_FIELD,
    INSTALLATION_RULE_COMMIT,
    LIFECYCLE_ARTIFACT_ROLE,
    PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR,
    PRE_RULE_INSTALLATION_REPORT_FLOOR,
    PRE_RULE_INSTALLATION_VIOLATION_FLOOR,
    PRE_RULE_PROBE_COVERAGE_REPORT_FLOOR,
    PRE_RULE_PROBE_COVERAGE_VIOLATION_FLOOR,
    PRE_RULE_REPORTED_ARTIFACT_REPORT_FLOOR,
    PRE_RULE_REPORTED_ARTIFACT_VIOLATION_FLOOR,
    PROBE_COVERAGE_RULE_COMMIT,
    PRODUCED_SECTION_CONTRACTS,
    RENDER_BLANK_CELL_FIXTURES,
    REPORTED_ARTIFACT_RULE_COMMIT,
    STAGED_ARTIFACT_SCOPE,
    TABLE_BARRIER_FIXTURES,
    WHOLE_TREE_SCOPE,
    _has_direct_protected_admission_json,
    bound_dispatch_report_corpus,
    bound_dispatch_report_errors,
    canonical_pre_admission_report,
    direct_protected_admission_corpus_errors,
    dod_figure_errors,
    gate_scope,
    guide_floor_coverage_errors,
    guide_prose_closure_errors,
    implementation_authorship_subjects,
    installation_field_errors,
    pre_admission_blocked_report_errors,
    probe_coverage_errors,
    produced_section_violates,
    reported_artifact_errors,
    required_report_artifacts,
    tracked_guide_texts,
)


# The staged gate's selector, from the one shared implementation (`tests/gate_scope.py`).
load_tests = gate_scope_load_tests()


class ImplementationAuthorshipBindingTests(unittest.TestCase):
    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_new_implementation_reports_require_a_final_signer(self) -> None:
        from tools import implementation_authorship as authorship

        target = Path(os.environ.get("LIFECYCLE_GATE_TARGET_ROOT", str(ROOT))).resolve()
        staged = staged_subject_paths()
        subjects = implementation_authorship_subjects(root=target, only=staged)
        if staged is not None:
            subjects = [(path, text) for path, text in subjects if path in staged]
            if not subjects:
                self.skipTest(
                    "staged paths contain no prospective implementation report"
                )
        for record, text in subjects:
            with self.subTest(report=record):
                self.assertEqual(
                    authorship.errors(
                        text,
                        recheck_native=staged is not None,
                        root=target,
                        artifact_path=record,
                    ),
                    [],
                )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_a_binary_document_under_docs_does_not_break_the_authorship_sweep(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            BoundDispatchReportTests.report_fixture(root)
            document = root / "docs" / "invoice.pdf"
            document.parent.mkdir(parents=True)
            document.write_bytes(b"%PDF\xff\xfebinary invoice")
            _test_git(root, "add", "docs/invoice.pdf")
            _test_git(root, "commit", "-qm", "binary document")

            self.assertEqual(implementation_authorship_subjects(root=root), [])


class BoundDispatchReportTests(unittest.TestCase):
    @staticmethod
    def report_fixture(root: Path) -> tuple[str, str, dict[str, Any]]:
        from tools import context_packet

        _init_test_git_repository(root)
        source = root / "source.md"
        source.write_text("# Exact source\n", encoding="utf-8")
        _test_git(root, "add", "source.md")
        _test_git(root, "commit", "-qm", "source")
        head = _test_git(root, "rev-parse", "HEAD").strip()
        _, binding = context_packet.protected_payload(
            {
                "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                "root": str(root),
                "toolkit_root": str(ROOT),
                "expected_base": head,
                "source_paths": ["source.md"],
                "envelope": {"fixture": "synthetic report-reader control"},
                "instruction": "Synthetic control; no native dispatch or admission.",
            }
        )
        fixture = shard_2.DirectProtectedAdmissionInVerificationReportsTests()
        record = fixture.record(head)
        record["schema"] = "direct-protected-admission-v2"
        record["dispatch_payload_binding"] = binding
        text = fixture.report(head=head, record=record).replace(
            "## Handoff",
            "## Card verification\n\n| Card | Outcome | Evidence |\n"
            "| --- | --- | --- |\n| IMPL-1 | verified | fixture |\n\n## Handoff",
        )
        return head, text, binding

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_new_verification_reports_bind_the_actual_dispatch(self) -> None:
        target = Path(os.environ.get("LIFECYCLE_GATE_TARGET_ROOT", str(ROOT))).resolve()
        staged = staged_subject_paths()
        post, _ = bound_dispatch_report_corpus(root=target, only=staged)
        if staged is not None:
            post = [(record, text) for record, text in post if record in staged]
            if not post:
                self.skipTest("staged paths contain no prospective direct report")
        self.enterContext(patch("tools.worker_terminal_record._READ_MEMO", {}))
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    bound_dispatch_report_errors(record, text, root=target), []
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_canonical_source_tuple_binds_under_docs_plumbrule(self) -> None:
        # asystent-2 on 16.8.1: the binding names `docs/impl-guides/…` while the
        # repository commits it under `docs/plumbrule/`, so the bound report read
        # "unavailable at expected base".
        from tools import context_packet

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _init_test_git_repository(root)
            physical = root / "docs/plumbrule/impl-guides/guide.md"
            physical.parent.mkdir(parents=True)
            physical.write_text("# Exact guide\n", encoding="utf-8")
            _test_git(root, "add", "docs")
            _test_git(root, "commit", "-qm", "guide")
            head = _test_git(root, "rev-parse", "HEAD").strip()
            _, binding = context_packet.protected_payload(
                {
                    "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                    "root": str(root),
                    "toolkit_root": str(ROOT),
                    "expected_base": head,
                    "source_paths": ["docs/impl-guides/guide.md"],
                    "envelope": {"fixture": "synthetic report-reader control"},
                    "instruction": "Synthetic control; no native dispatch or admission.",
                }
            )
            fixture = shard_2.DirectProtectedAdmissionInVerificationReportsTests()
            record = fixture.record(head)
            record["schema"] = "direct-protected-admission-v2"
            record["dispatch_payload_binding"] = binding
            text = fixture.report(head=head, record=record).replace(
                "## Handoff",
                "## Card verification\n\n| Card | Outcome | Evidence |\n"
                "| --- | --- | --- |\n| IMPL-1 | verified | fixture |\n\n## Handoff",
            )
            self.assertEqual(
                bound_dispatch_report_errors(
                    "docs/plumbrule/impl-guides/verification.md", text, root=root
                ),
                [],
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_stage_bytes_and_committed_sources_bind_both_artifact_roots(self) -> None:
        for directory in ("docs/audits", "docs/impl-guides"):
            with (
                self.subTest(directory=directory),
                tempfile.TemporaryDirectory() as temporary,
            ):
                root = Path(temporary)
                head, text, binding = self.report_fixture(root)
                record = f"{directory}/verification.md"
                path = root / record
                path.parent.mkdir(parents=True)
                path.write_text(text, encoding="utf-8")
                _test_git(root, "add", record)
                post, pre = bound_dispatch_report_corpus(root=root, boundary=head)
                self.assertEqual((post, pre), ([(record, text)], []))
                self.assertEqual(
                    bound_dispatch_report_errors(record, text, root=root), []
                )
                digest = binding["source_tuple"][0]["sha256"]
                stale = text.replace(digest, "0" * 64)
                path.write_text(stale, encoding="utf-8")
                _test_git(root, "add", record)
                path.write_text(text, encoding="utf-8")
                post, _ = bound_dispatch_report_corpus(root=root, boundary=head)
                self.assertEqual(post, [(record, stale)])
                self.assertTrue(
                    any(
                        "digest is stale" in error
                        for error in bound_dispatch_report_errors(
                            record, post[0][1], root=root
                        )
                    )
                )
                _test_git(root, "add", record)
                _test_git(root, "commit", "-qm", "report")
                post, _ = bound_dispatch_report_corpus(root=root, boundary=head)
                self.assertEqual(post, [(record, text)])
                self.assertEqual(
                    bound_dispatch_report_errors(record, text, root=root), []
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_binary_document_under_docs_does_not_break_the_corpus_sweep(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            boundary, _, _ = self.report_fixture(root)
            document = root / "docs" / "invoice.pdf"
            document.parent.mkdir(parents=True)
            document.write_bytes(b"%PDF\xff\xfebinary invoice")
            _test_git(root, "add", "docs/invoice.pdf")
            _test_git(root, "commit", "-qm", "binary document")

            self.assertEqual(
                bound_dispatch_report_corpus(root=root, boundary=boundary),
                ([], []),
            )

            markdown = root / "docs" / "audits" / "binary.md"
            markdown.parent.mkdir(parents=True)
            markdown.write_bytes(b"\xff\xfe")
            _test_git(root, "add", "docs/audits/binary.md")
            with self.assertRaisesRegex(AssertionError, "staged report is not UTF-8"):
                indexed_report_inventory(
                    prefix="docs/", role=None, subtree="docs", root=root
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_legacy_reports_stay_readable_but_new_reports_cannot_drop_binding(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            head, text, _ = self.report_fixture(root)
            fixture = shard_2.DirectProtectedAdmissionInVerificationReportsTests()
            legacy = fixture.report(head=head).replace(
                "## Handoff", "## Card verification\n\n## Handoff"
            )
            record = "docs/impl-guides/legacy-verification.md"
            path = root / record
            path.parent.mkdir(parents=True)
            path.write_text(legacy, encoding="utf-8")
            _test_git(root, "add", record)
            self.assertEqual(
                direct_protected_admission_corpus_errors(record, legacy, root=root), []
            )
            self.assertEqual(
                bound_dispatch_report_errors(record, legacy, root=root),
                ["new direct report requires the native dispatch payload binding"],
            )
            _test_git(root, "commit", "-qm", "legacy")
            boundary = _test_git(root, "rev-parse", "HEAD").strip()
            self.assertEqual(
                bound_dispatch_report_corpus(root=root, boundary=boundary),
                ([], [(record, legacy)]),
            )
            self.assertTrue(_has_direct_protected_admission_json(text))
            blocked = canonical_pre_admission_report().replace(
                "## Handoff",
                '```text\n{"schema":"direct-protected-admission-v2"}\n```\n\n## Handoff',
            )
            self.assertEqual(
                pre_admission_blocked_report_errors(blocked),
                ["pre-admission blocked report contains direct-admission JSON"],
            )


class ProducedReportSectionContractTests(unittest.TestCase):
    """IMPL-02: produced reports carry live headings and their mandated tables."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_parser_rejects_prose_and_incomplete_tables_but_accepts_the_mandated_form(
        self,
    ) -> None:
        contract = PRODUCED_SECTION_CONTRACTS[0]
        columns = mandated_report_columns(
            contract.skill, contract.anchor, contract.heading
        )
        table = (
            f"| {' | '.join(columns)} |\n"
            f"|{'---|' * len(columns)}\n"
            f"| {' | '.join('value' for _ in columns)} |\n"
        )
        prose = f"The report discusses `{contract.heading}` but emits no section.\n\n{table}"
        heading_only = f"{contract.heading}\n\nNo table was recorded.\n"
        pipe_prose = f"{contract.heading}\n\nThis | is prose\nnot a delimiter\n"
        incomplete = f"{contract.heading}\n\n| {columns[0]} |\n|---|\n| value |\n"
        valid = f"{contract.heading}\n\n{table}"
        self.assertTrue(produced_section_violates(heading_only, contract))
        self.assertTrue(produced_section_violates(pipe_prose, contract))
        self.assertTrue(produced_section_violates(prose, contract))
        self.assertTrue(produced_section_violates(incomplete, contract))
        self.assertFalse(produced_section_violates(valid, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_empty_card_walk_is_legal_but_empty_verification_samples_are_not(
        self,
    ) -> None:
        """Only Card walk defines header+delimiter as the explicit zero-bullet form."""
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            empty = (
                f"{contract.heading}\n\n| {' | '.join(columns)} |\n"
                f"|{'---|' * len(columns)}\n"
            )
            with self.subTest(role=contract.role):
                self.assertEqual(
                    produced_section_violates(empty, contract),
                    contract.role == "verification",
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_mandatory_data_cell_rejects_raw_or_entity_blank_for_both_roles(
        self,
    ) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            for blank in RENDER_BLANK_CELL_FIXTURES:
                for blank_index in (*range(len(columns)), -1):
                    cells = ["value"] * len(columns)
                    if blank_index == -1:
                        cells = [blank] * len(columns)
                    else:
                        cells[blank_index] = blank
                    report = (
                        f"{contract.heading}\n\n| {' | '.join(columns)} |\n"
                        f"|{'---|' * len(columns)}\n"
                        f"| {' | '.join(cells)} |\n"
                    )
                    with self.subTest(
                        role=contract.role,
                        blank=blank,
                        blank_index=blank_index,
                    ):
                        self.assertTrue(produced_section_violates(report, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_indented_entity_blank_rows_are_seen_then_rejected_for_both_roles(
        self,
    ) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            cells = ["value"] * len(columns)
            cells[0] = "&ZeroWidthSpace;"
            report = (
                f"{contract.heading}\n\n"
                f"   | {' | '.join(columns)} |\n"
                f"   |{'---|' * len(columns)}\n"
                f"   | {' | '.join(cells)} |\n"
            )
            document = reader_visible_markdown(report)
            bounds = exact_h2_section_bounds(document.visible, contract.heading)
            self.assertIsNotNone(bounds)
            assert bounds is not None
            match = markdown_table_match(document, *bounds)
            with self.subTest(role=contract.role):
                self.assertIsNotNone(match)
                assert match is not None
                self.assertEqual(len(match.table.rows), 1)
                self.assertEqual(match.table.rows[0][0], "&ZeroWidthSpace;")
                self.assertIsNone(report_section_table(report, contract.heading))
                self.assertTrue(produced_section_violates(report, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_detached_fragments_fail_after_accepted_tables_for_both_roles_and_stage(
        self,
    ) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            header = f"| {' | '.join(columns)} |\n|{'---|' * len(columns)}\n"
            accepted = [("valid", header + f"| {' | '.join(columns)} |\n")]
            if contract.heading == "## Card walk":
                accepted.append(("empty", header))
            for first_shape, table in accepted:
                for width in (1, 2, len(columns), len(columns) + 1):
                    cells = " | ".join(f"value-{index}" for index in range(width))
                    row_forms = [("outer", f"| {cells} |")]
                    if width > 1:
                        row_forms.append(("no outer", cells))
                    for outer, raw_row in row_forms:
                        for indentation in range(4):
                            row = " " * indentation + raw_row
                            for (
                                barrier_name,
                                barrier,
                            ) in DETACHED_TABLE_BARRIER_FIXTURES:
                                report = (
                                    f"{contract.heading}\n\n{table}\n{barrier}{row}\n"
                                )
                                with self.subTest(
                                    role=contract.role,
                                    first=first_shape,
                                    width=width,
                                    outer=outer,
                                    indentation=indentation,
                                    barrier=barrier_name,
                                ):
                                    self.assertIsNone(
                                        report_section_table(report, contract.heading)
                                    )
                                    self.assertTrue(
                                        produced_section_violates(report, contract)
                                    )

            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                head = _init_test_git_repository(root)
                suffix = "impl" if contract.role == "implementation" else "verify"
                record = f"docs/impl-guides/staged-{suffix}-report-20990101-0000.md"
                if contract.role == "implementation":
                    accepted_table = header
                    barrier = "<!-- barrier -->\n"
                    detached = "   value-0 | value-1\n"
                else:
                    accepted_table = header + f"| {' | '.join(columns)} |\n"
                    barrier = "```text\nbarrier\n```\n"
                    detached = (
                        "| "
                        + " | ".join(
                            f"value-{index}" for index in range(len(columns) + 1)
                        )
                        + " |\n"
                    )
                report = f"{contract.heading}\n\n{accepted_table}\n{barrier}{detached}"
                path = root / record
                path.parent.mkdir(parents=True)
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(head, role=contract.pattern, root=root)
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(staged_role=contract.role):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    self.assertTrue(produced_section_violates(post[0][1], contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_non_table_prose_after_produced_table_remains_legal(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            table = f"| {' | '.join(columns)} |\n|{'---|' * len(columns)}\n"
            if contract.role == "verification":
                table += f"| {' | '.join(columns)} |\n"
            report = (
                f"{contract.heading}\n\n{table}\n"
                "Ordinary explanatory prose remains legal.\n"
                "A literal `|` and an escaped \\| remain prose, not detached rows.\n"
                "An entity &#124; remains prose, and so does indented code:\n"
                "    code | stays code\n"
            )
            with self.subTest(role=contract.role):
                self.assertIsNotNone(report_section_table(report, contract.heading))
                self.assertFalse(produced_section_violates(report, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_one_to_six_backslashes_before_pipe_remain_produced_prose(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            table = f"| {' | '.join(columns)} |\n|{'---|' * len(columns)}\n"
            if contract.role == "verification":
                table += f"| {' | '.join(columns)} |\n"
            for slash_count in range(1, 7):
                slashes = "\\" * slash_count
                prose = f"slash-run-{slash_count} {slashes}| remains prose."
                report = f"{contract.heading}\n\n{table}\n{prose}\n"
                with self.subTest(role=contract.role, slash_count=slash_count):
                    self.assertEqual(len(markdown_table_cells(prose)), 1)
                    self.assertIsNone(detached_table_row_cells(prose))
                    self.assertIsNotNone(report_section_table(report, contract.heading))
                    self.assertFalse(produced_section_violates(report, contract))

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_each_role_has_a_nonvacuous_clean_post_rule_corpus(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            with self.subTest(role=contract.role):
                corpus = tracked_report_corpus(
                    contract.corpus_boundary, role=contract.pattern
                )
                if corpus is None:
                    self.skipTest(f"{contract.role} structure boundary is unavailable")
                post, _ = corpus
                # The non-vacuity floor is ungated; see `sweeping_the_whole_corpus`.
                if sweeping_the_whole_corpus():
                    self.assertGreaterEqual(len(post), contract.post_floor)
                violations = {
                    record
                    for record, text in post
                    if produced_section_violates(text, contract)
                }
                self.assertEqual(violations, set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_pre_rule_reports_are_baseline_not_illegal_rewrite_targets(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            with self.subTest(role=contract.role):
                corpus = tracked_report_corpus(
                    contract.corpus_boundary, role=contract.pattern
                )
                if corpus is None:
                    self.skipTest(f"{contract.role} structure boundary is unavailable")
                post, pre = corpus
                self.assertGreaterEqual(len(pre), contract.pre_floor)
                violations = {
                    record
                    for record, text in pre
                    if produced_section_violates(text, contract)
                }
                self.assertGreaterEqual(len(violations), contract.pre_violation_floor)
                self.assertTrue(
                    all(
                        not produced_section_violates(text, contract)
                        for _record, text in post
                    )
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_implementation_boundary_is_the_commit_adding_the_latest_missing_section(
        self,
    ) -> None:
        contract = PRODUCED_SECTION_CONTRACTS[0]
        self.assertIsNotNone(
            git_output("merge-base", "--is-ancestor", contract.boundary, "HEAD")
        )
        at_boundary = paths_added_before(contract.boundary)
        before_parent = paths_added_before(f"{contract.boundary}^")
        if at_boundary is None or before_parent is None:
            self.skipTest("implementation structure boundary is unavailable")
        self.assertIn(
            IMPLEMENTATION_SECTION_BOUNDARY_WITNESS, at_boundary - before_parent
        )
        witness = (ROOT / IMPLEMENTATION_SECTION_BOUNDARY_WITNESS).read_text(
            encoding="utf-8"
        )
        self.assertTrue(produced_section_violates(witness, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_verification_boundary_is_the_commit_introducing_its_template_section(
        self,
    ) -> None:
        contract = PRODUCED_SECTION_CONTRACTS[1]
        self.assertIsNotNone(
            git_output("merge-base", "--is-ancestor", contract.boundary, "HEAD")
        )
        current = git_output("show", f"{contract.boundary}:impl-verify/SKILL.md")
        parent = git_output("show", f"{contract.boundary}^:impl-verify/SKILL.md")
        if current is None or parent is None:
            self.skipTest("verification structure boundary is unavailable")
        header = "| Card | `A` | Sampled | Mutation (old → new) |"
        self.assertIn(contract.heading, current)
        self.assertIn(header, current)
        self.assertNotIn(contract.heading, parent)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_reader_barriers_cannot_join_produced_report_rows(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                head = _init_test_git_repository(root)
                suffix = "impl" if contract.role == "implementation" else "verify"
                record = f"docs/impl-guides/staged-{suffix}-report-20990101-0000.md"
                path = root / record
                path.parent.mkdir(parents=True)
                columns = mandated_report_columns(
                    contract.skill, contract.anchor, contract.heading
                )
                header = f"| {' | '.join(columns)} |"
                delimiter = f"|{'---|' * len(columns)}"
                row = f"| {' | '.join('value' for _ in columns)} |"
                reports: dict[tuple[str, str], str] = {}
                for barrier_name, barrier in TABLE_BARRIER_FIXTURES:
                    for position in ("header/delimiter", "delimiter/row"):
                        if position == "header/delimiter":
                            table = f"{header}\n{barrier}{delimiter}\n{row}\n"
                        else:
                            table = f"{header}\n{delimiter}\n{barrier}{row}\n"
                        report = f"{contract.heading}\n\n{table}"
                        reports[(barrier_name, position)] = report
                        with self.subTest(
                            role=contract.role,
                            barrier=barrier_name,
                            position=position,
                        ):
                            self.assertTrue(produced_section_violates(report, contract))
                staged_case = (
                    ("HTML", "delimiter/row")
                    if contract.role == "implementation"
                    else ("pre", "header/delimiter")
                )
                report = reports[staged_case]
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(head, role=contract.pattern, root=root)
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(role=contract.role, staged=staged_case):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    self.assertTrue(produced_section_violates(post[0][1], contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_index_visible_uncommitted_reports_are_subjects_before_their_commit(
        self,
    ) -> None:
        texts = {
            "docs/impl-guides/staged-impl-report-20990101-0000.md": (
                "Prose mentions `## Card walk`, but there is no heading.\n"
            ),
            "docs/impl-guides/staged-verify-report-20990101-0000.md": (
                "## Falsifiability samples\n\nNo table.\n"
            ),
        }
        for contract in PRODUCED_SECTION_CONTRACTS:
            with self.subTest(role=contract.role):
                post, pre = partition_report_corpus(
                    list(texts),
                    set(),
                    prefix="docs/impl-guides/",
                    role=contract.pattern,
                    read_text=texts.get,
                )
                self.assertEqual(pre, [])
                self.assertEqual(len(post), 1)
                self.assertTrue(produced_section_violates(post[0][1], contract))


class GuideFindingCoverageTests(unittest.TestCase):
    """OP-05: a guide cannot silently drop an eligible finding or invent closure."""

    REPORT = "docs/audits/operator-findings-20990101-0000-fixture.md"
    OTHER_REPORT = "docs/impl-guides/fixture-verify-report-20990101-0000.md"
    MEDIUM = f"{REPORT}#OP-01"
    CRITICAL = f"{REPORT}#OP-02"
    LOW = f"{REPORT}#OP-03"
    CARRY_ONE = f"{OTHER_REPORT}#IV-01"
    CARRY_TWO = f"{OTHER_REPORT}#IV-02"
    CONVERSION_REPORT = "docs/audits/conversion-review-report-v99.md"
    CONVERSION_LOW = f"{CONVERSION_REPORT}#CONV-01"
    PRODUCT_REPORT = "docs/audits/product-review-report-v99.md"
    PRODUCT_HIGH = f"{PRODUCT_REPORT}#PROD-01"
    LEGAL_REPORT = "docs/audits/legal-review-report-v99.md"
    LEGAL_HIGH = f"{LEGAL_REPORT}#LEG-01"
    PROJECTION_REPORT = "docs/audits/merged-review-report-20990101-0000.md"

    def guide(
        self,
        *,
        floor: str = "medium",
        card_sources: Mapping[str, Sequence[str]] | None = None,
        triage: str = "",
        omissions: Sequence[str] | None = None,
        instructions: Mapping[str, str] | None = None,
        contexts: Mapping[str, str] | None = None,
    ) -> str:
        cards = card_sources or {"IMPL-1": ()}
        triage_lines = [triage] if triage else []
        if omissions is not None:
            triage_lines.append(
                f"{DELIBERATE_OMISSION_LEAD} "
                + ", ".join(f"`{ref}`" for ref in omissions)
            )
        rendered_cards: list[str] = []
        for card, refs in cards.items():
            source = (
                "**Source:** " + ", ".join(f"`{ref}`" for ref in refs) + "\n\n"
                if refs
                else ""
            )
            what_to_do = (instructions or {}).get(card, "Implement the fixture.")
            context = (contexts or {}).get(card)
            rendered_context = f"#### Context\n\n{context}\n\n" if context else ""
            rendered_cards.append(
                f"### {card}: fixture card\n\n{source}"
                f"{rendered_context}#### What to do\n\n1. {what_to_do}\n"
            )
        return (
            "# Implementation Guide — fixture\n\n"
            f"**Source:** `{self.REPORT}`\n"
            f"**Severity filter:** {floor}\n\n"
            "## Triage notes\n\n"
            + "\n\n".join(triage_lines)
            + "\n\n"
            + "\n\n".join(rendered_cards)
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_unnamed_floor_and_above_floor_findings_are_refused(self) -> None:
        guide = self.guide(
            triage=(
                f"An unrelated paragraph names `{self.MEDIUM}` and bare `#OP-02`; "
                "neither is the deliberate-omission paragraph."
            )
        )
        errors = guide_floor_coverage_errors(
            guide,
            open_findings={self.MEDIUM: "medium", self.CRITICAL: "❌ crit."},
        )
        self.assertEqual(len(errors), 2, errors)
        self.assertEqual(
            {self.MEDIUM, self.CRITICAL},
            {
                ref
                for ref in (self.MEDIUM, self.CRITICAL)
                if any(ref in e for e in errors)
            },
            errors,
        )
        wrapped_header = guide.replace(
            f"**Source:** `{self.REPORT}`",
            f"**Source:** `{self.REPORT}`,\n  `{self.OTHER_REPORT}`",
        )
        wrapped_errors = guide_floor_coverage_errors(
            wrapped_header, open_findings={self.CARRY_ONE: "medium"}
        )
        self.assertEqual(len(wrapped_errors), 1, wrapped_errors)
        self.assertIn(self.CARRY_ONE, wrapped_errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_deliberate_omission_passes_and_a_below_floor_finding_is_not_demanded(
        self,
    ) -> None:
        guide = self.guide(
            card_sources={"IMPL-1": (self.CRITICAL,)}, omissions=(self.MEDIUM,)
        )
        self.assertEqual(
            guide_floor_coverage_errors(
                guide,
                open_findings={
                    self.MEDIUM.replace(
                        "docs/audits/", "docs/plumbrule/audits/"
                    ): "⚠️ med.",
                    self.CRITICAL: "critical",
                    self.LOW: "💡 low",
                },
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_no_omission_paragraph_passes_when_every_eligible_finding_is_carded(
        self,
    ) -> None:
        guide = self.guide(card_sources={"IMPL-1": (self.MEDIUM, self.CRITICAL)})
        self.assertEqual(
            guide_floor_coverage_errors(
                guide,
                open_findings={self.MEDIUM: "medium", self.CRITICAL: "high"},
            ),
            [],
        )
        missing_floor = guide.replace("**Severity filter:** medium\n", "")
        self.assertIn(
            "severity floor is read from that field and never guessed",
            guide_floor_coverage_errors(missing_floor, open_findings={})[0],
        )
        misplaced_floor = self.guide(
            contexts={"IMPL-1": "**Severity filter:** low"}
        ).replace("**Severity filter:** medium\n", "", 1)
        self.assertIn(
            "severity floor is read from that field and never guessed",
            guide_floor_coverage_errors(misplaced_floor, open_findings={})[0],
        )
        malformed_source = guide.replace(
            f"**Source:** `{self.REPORT}`", "**Source:** unreadable"
        )
        self.assertIn(
            "names no exact lifecycle report path",
            guide_floor_coverage_errors(malformed_source, open_findings={})[0],
        )
        self.assertIn(
            "absent from the index-authoritative lifecycle corpus",
            guide_floor_coverage_errors(guide, open_findings={}, source_texts={})[0],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_card_body_cannot_masquerade_as_the_omission_paragraph(self) -> None:
        guide = self.guide(
            contexts={"IMPL-1": f"{DELIBERATE_OMISSION_LEAD} `{self.MEDIUM}`"}
        )
        errors = guide_floor_coverage_errors(
            guide, open_findings={self.MEDIUM: "medium"}
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(self.MEDIUM, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_conversion_p1_hypothesis_is_below_a_medium_floor(self) -> None:
        guide = self.guide().replace(self.REPORT, self.CONVERSION_REPORT)
        source = (
            "## Findings\n\n"
            "| ID | Step | KPI mechanism | Evidence | Reach/confidence |\n"
            "|---|---|---|---|---|\n"
            "| CONV-01 | cart | P1 secondary KPI | [HYPOTHESIS] | low |\n"
        )
        self.assertEqual(
            guide_floor_coverage_errors(
                guide,
                open_findings={self.CONVERSION_LOW: "—"},
                source_texts={self.CONVERSION_REPORT: source},
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_conversion_axes_are_read_from_declared_evidence_and_never_guessed(
        self,
    ) -> None:
        guide = self.guide(floor="critical").replace(
            self.REPORT, self.CONVERSION_REPORT
        )
        source = (
            "## KPI tree and evidence mode\n\n"
            "- `CONV-01` measures a P1 step completion rate from [DATA].\n\n"
            "## Findings\n\n"
            "| ID | Step | KPI mechanism | Evidence | Reach/confidence | Effort |\n"
            "|---|---|---|---|---|---|\n"
            "| CONV-01 | shipping → payment | step completion rate | "
            "analytics funnel | high / high | M |\n"
        )
        inputs = {
            "open_findings": {self.CONVERSION_LOW: "—"},
            "source_texts": {self.CONVERSION_REPORT: source},
        }
        self.assertEqual(guide_floor_coverage_errors(guide, **inputs), [])
        errors = guide_floor_coverage_errors(
            guide.replace(
                "**Severity filter:** critical", "**Severity filter:** medium"
            ),
            **inputs,
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(self.CONVERSION_LOW, errors[0])
        unlabeled_source = source.replace(
            "- `CONV-01` measures a P1 step completion rate from [DATA].\n\n", ""
        )
        unmapped = guide_floor_coverage_errors(
            guide,
            open_findings={self.CONVERSION_LOW: "—"},
            source_texts={self.CONVERSION_REPORT: unlabeled_source},
        )
        self.assertEqual(len(unmapped), 1, unmapped)
        self.assertIn("refusing to guess", unmapped[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_product_and_legal_rows_use_their_own_exact_severity_columns(self) -> None:
        product_guide = self.guide(floor="critical").replace(
            self.REPORT, self.PRODUCT_REPORT
        )
        product_source = (
            "## Findings\n\n"
            "| ID | Kind | Impact/severity | Priority |\n"
            "|---|---|---|---|\n"
            "| PROD-01 | gap | high | P1 |\n"
        )
        product_errors = guide_floor_coverage_errors(
            product_guide,
            open_findings={self.PRODUCT_HIGH: "—"},
            source_texts={self.PRODUCT_REPORT: product_source},
        )
        self.assertEqual(len(product_errors), 1, product_errors)
        self.assertIn(self.PRODUCT_HIGH, product_errors[0])

        legal_guide = self.guide(floor="critical").replace(
            self.REPORT, self.LEGAL_REPORT
        )
        legal_source = (
            "## Findings\n\n"
            "| ID | Market/step | Exposure |\n"
            "|---|---|---|\n"
            "| LEG-01 | EU / payment | high exposure |\n"
        )
        legal_errors = guide_floor_coverage_errors(
            legal_guide,
            open_findings={self.LEGAL_HIGH: "—"},
            source_texts={self.LEGAL_REPORT: legal_source},
        )
        self.assertEqual(len(legal_errors), 1, legal_errors)
        self.assertIn(self.LEGAL_HIGH, legal_errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_projection_source_preserves_the_original_finding_identity(self) -> None:
        guide = self.guide().replace(self.REPORT, self.PROJECTION_REPORT)
        projection = (
            "## Finding projection\n\n"
            "| Source finding | Severity |\n"
            "|---|---|\n"
            f"| `{self.MEDIUM}` | medium |\n"
        )
        source_texts = {
            self.PROJECTION_REPORT: projection,
            self.REPORT: "## Findings\n",
        }
        errors = guide_floor_coverage_errors(
            guide,
            open_findings={self.MEDIUM: "medium"},
            source_texts=source_texts,
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(self.MEDIUM, errors[0])
        carded = self.guide(card_sources={"IMPL-1": (self.MEDIUM,)}).replace(
            self.REPORT, self.PROJECTION_REPORT, 1
        )
        self.assertEqual(
            guide_floor_coverage_errors(
                carded,
                open_findings={self.MEDIUM: "medium"},
                source_texts=source_texts,
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_closure_claims_missing_from_the_claimed_card_sources_are_refused(
        self,
    ) -> None:
        guide = self.guide(
            card_sources={"IMPL-1": (self.MEDIUM,)},
            triage=f"`{self.CARRY_ONE}` is closed by `IMPL-1`.",
            contexts={"IMPL-1": f"This card will close `{self.CARRY_TWO}`."},
        )
        errors = guide_prose_closure_errors(guide)
        self.assertEqual(len(errors), 2, errors)
        self.assertTrue(any(self.CARRY_ONE in error for error in errors), errors)
        self.assertTrue(any(self.CARRY_TWO in error for error in errors), errors)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_closure_claim_carried_by_the_claimed_card_passes(self) -> None:
        guide = self.guide(
            card_sources={"IMPL-1": (self.MEDIUM, self.CARRY_ONE, self.CARRY_TWO)},
            triage=f"`{self.CARRY_ONE}` is closed by `IMPL-1`.",
            instructions={"IMPL-1": f"This also closes `{self.CARRY_TWO}`; cite it."},
        )
        guide = guide.replace(
            f"`{self.MEDIUM}`, `{self.CARRY_ONE}`, `{self.CARRY_TWO}`",
            f"`{self.MEDIUM}`,\n  `{self.CARRY_ONE}`, `{self.CARRY_TWO}`",
        )
        self.assertEqual(guide_prose_closure_errors(guide), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_negated_or_unrelated_closure_language_mints_no_claim(self) -> None:
        guide = self.guide(
            card_sources={"IMPL-1": (self.MEDIUM,)},
            triage=(
                "These refs are closed by cards: "
                f"`{self.CARRY_ONE}` by `IMPL-1` remains open; "
                f"`{self.CARRY_TWO}` was closed elsewhere."
            ),
            contexts={"IMPL-1": f"This card does not close `{self.CARRY_TWO}`."},
        )
        self.assertEqual(guide_prose_closure_errors(guide), [])

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_live_prospective_guide_sweep_is_clean(self) -> None:
        corpus = tracked_report_corpus(
            GUIDE_FINDING_COVERAGE_RULE_COMMIT,
            prefix="docs/",
            role=GUIDE_DOCUMENT_ROLE,
            subtree="docs",
        )
        if corpus is None:
            self.skipTest(
                "no Git work tree, or "
                f"{GUIDE_FINDING_COVERAGE_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        if sweeping_the_whole_corpus():
            self.assertIn(
                GUIDE_FINDING_COVERAGE_BOUNDARY_GUIDE,
                {record for record, _text in pre},
                "the guide role or boundary no longer recognizes the rule's own guide",
            )
        inventory = indexed_report_inventory(
            prefix="docs/",
            role=LIFECYCLE_ARTIFACT_ROLE,
            subtree="docs",
            root=ROOT,
        )
        if inventory is None:
            self.skipTest("the lifecycle index snapshot is unavailable")
        indexed_subjects, indexed_texts = inventory
        worktree_subjects = {
            str(candidate.relative_to(ROOT))
            for artifact_root in GUARD.ARTIFACT_ROOTS
            for candidate in (ROOT / artifact_root).rglob("*.md")
            if candidate.is_file() or candidate.is_symlink()
        }
        self.assertEqual(
            set(indexed_subjects),
            worktree_subjects,
            "finding_guard's filesystem corpus differs from the index-authoritative "
            "guide corpus",
        )
        mismatched = [
            record
            for record, indexed_text in indexed_texts.items()
            if (ROOT / record).is_symlink()
            or not (ROOT / record).is_file()
            or (ROOT / record).read_text(encoding="utf-8") != indexed_text
        ]
        self.assertEqual(
            mismatched,
            [],
            "finding_guard would derive the open set from worktree bytes that differ "
            "from the admitted index snapshot",
        )
        source_texts = {
            GUARD._canonical_artifact_path(record): text
            for record, text in indexed_texts.items()
        }
        analysis = GUARD.analyze(ROOT)
        open_findings = {
            ref: GUARD.finding_severity(analysis, ref)
            for _state, ref, _evidence in GUARD.open_findings(analysis)
        }
        offenders = {
            record: errors
            for record, guide in post
            if (
                errors := [
                    *guide_floor_coverage_errors(
                        guide,
                        open_findings=open_findings,
                        source_texts=source_texts,
                    ),
                    *guide_prose_closure_errors(guide),
                ]
            )
        }
        self.assertEqual(offenders, {}, f"post-rule guides break the rule: {offenders}")


class ReportedArtifactIsCarriedOrDeviatedTests(unittest.TestCase):
    """IV-03: a guide step ordering an artifact into the implementation report is
    reportable — the report carries it, or `## Deviations from plan` names the card and
    the step. See the module comment above `REPORTED_ARTIFACT_RULE_COMMIT` for the
    subject set and the boundary."""

    GUIDE = "docs/impl-guides/fixture-impl-guide-20990101-0000.md"

    def guide(self, *, destination: str = "the implementation report") -> str:
        return (
            "# Fixture guide\n\n"
            "### IMPL-01: enumerate the event classes\n\n"
            "#### What to do\n\n"
            "1. Before writing the condition, enumerate every event class and put\n"
            f"   that table in {destination}.\n"
            "2. Then implement the guard.\n\n"
            "#### Scope\n\n- Files: none\n\n"
            "### IMPL-02: something else\n\n"
            "#### What to do\n\n1. Fix the parser.\n"
        )

    def report(self, *, deviation: str = "", extra: str = "") -> str:
        return (
            "# Implementation Report\n\n"
            "## Card results\n\n"
            f"| `{self.GUIDE}#IMPL-01` | implemented | `abc1234` |\n"
            f"| `{self.GUIDE}#IMPL-02` | implemented | `abc1234` |\n\n"
            f"{extra}"
            "## Deviations from plan\n\n"
            f"{deviation}"
            "\n## Failed / skipped cards\n\nnone\n"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unreported_required_artifact_is_exactly_one_named_error(self) -> None:
        errors = reported_artifact_errors(
            self.report(), guides={self.GUIDE: self.guide()}
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(f"{self.GUIDE}#IMPL-01", errors[0])
        self.assertIn("step 1", errors[0])
        self.assertIn("`table`", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_recorded_deviation_discharges_the_obligation(self) -> None:
        errors = reported_artifact_errors(
            self.report(
                deviation=(
                    "- `IMPL-01` step 1: the enumeration table is not in this "
                    "report; the classes were read but not transcribed.\n"
                )
            ),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(errors, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_deviation_that_names_no_card_leaves_the_obligation_open(self) -> None:
        errors = reported_artifact_errors(
            self.report(deviation="- the table was skipped.\n"),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(len(errors), 1, errors)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_carried_artifact_needs_no_particular_heading(self) -> None:
        errors = reported_artifact_errors(
            self.report(extra="## Architectural changes\n\nThe event-class table:\n\n"),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(errors, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_code_path_destination_raises_no_obligation(self) -> None:
        errors = reported_artifact_errors(
            self.report(),
            guides={self.GUIDE: self.guide(destination="`tools/x.py`")},
        )
        self.assertEqual(errors, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_conditional_step_raises_no_report_artifact_obligation(self) -> None:
        conditional = (
            "Prefer importing the real reader over parsing its source. If import cost "
            "is prohibitive on this host, record the measured cost and the tradeoff in "
            "the implementation report."
        )
        self.assertEqual(required_report_artifacts(conditional), [])
        self.assertEqual(
            required_report_artifacts(
                "Prefer importing the real reader over parsing its source. Record the "
                "measured cost and the tradeoff in the implementation report."
            ),
            ["tradeoff"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_card_with_no_such_step_yields_no_error(self) -> None:
        guide = "### IMPL-02: something else\n\n#### What to do\n\n1. Fix the parser.\n"
        report = (
            "## Card results\n\n"
            f"| `{self.GUIDE}#IMPL-02` | implemented | `abc1234` |\n\n"
            "## Deviations from plan\n\nnone\n"
        )
        self.assertEqual(
            reported_artifact_errors(report, guides={self.GUIDE: guide}), []
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self) -> None:
        corpus = tracked_report_corpus(
            REPORTED_ARTIFACT_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                "no Git work tree, or "
                f"{REPORTED_ARTIFACT_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        guides = tracked_guide_texts()
        self.assertTrue(guides, "no tracked guide is readable")
        # The pre-rule floors read the **ungated** corpus: they are the parser-drift
        # alarm, a property of the reader rather than of the staged artifact, and a
        # floor over a set narrowed to one staged report is trivially satisfiable.
        # `sweeping_the_whole_corpus` owns that boundary for every sweep in this
        # module.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(pre),
                PRE_RULE_REPORTED_ARTIFACT_REPORT_FLOOR,
                "the pre-boundary implementation-report corpus collapsed, so this "
                "sweep is reading a set it no longer recognises",
            )
            self.assertGreaterEqual(
                sum(
                    1
                    for _record, text in pre
                    if reported_artifact_errors(text, guides=guides)
                ),
                PRE_RULE_REPORTED_ARTIFACT_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the violations measured at "
                "the boundary, so the reader has stopped matching rather than the "
                "corpus having improved",
            )
        offenders = {
            record: errors
            for record, text in post
            if (errors := reported_artifact_errors(text, guides=guides))
        }
        self.assertEqual(
            offenders, {}, f"post-rule reports break the rule: {offenders}"
        )


class ProbeRowPerDodNamedProbeTests(unittest.TestCase):
    """IV-03: every DoD bullet naming a probe owes one row or one stated reason, and a
    recorded DoD figure may not exceed what is left evidenced. See the module comment
    above `PROBE_COVERAGE_RULE_COMMIT` for the subject set and the boundary."""

    GUIDE = "docs/impl-guides/fixture-impl-guide-20990101-0000.md"

    def guide(self, *, bullets: str | None = None) -> str:
        body = bullets or (
            "- [ ] The revert probe on `tools/x.py` reddens a named test.\n"
            "- [ ] A second probe reddens the shared reader.\n"
            "- [ ] The third probe covers the entry point.\n"
            "- [ ] Ruff and mypy are clean.\n"
        )
        return (
            "# Fixture guide\n\n"
            "### IMPL-01: probe the guard\n\n"
            "#### What to do\n\n1. Implement it.\n\n"
            "#### Definition of Done\n\n"
            f"{body}\n"
            "#### Scope\n\n- Files: none\n\n"
            "### IMPL-02: something else\n\n"
            "#### Definition of Done\n\n- [ ] Ruff is clean.\n"
        )

    def report(
        self, *, probe_rows: str = "", reasons: str = "", dod: str = "DoD 4/4"
    ) -> str:
        return (
            "# Implementation Report\n\n"
            "## Card results\n\n"
            "| Card | Outcome | Evidence |\n"
            "|------|---------|----------|\n"
            f"| `{self.GUIDE}#IMPL-01` | implemented | `abc1234`; {dod} |\n\n"
            f"{reasons}"
            "## Probe results\n\n"
            "| Probe | Card | Target | Payload (old → new) | Command | Verdict "
            "| Reddened (set difference) |\n"
            "|---|---|---|---|---|---|---|\n"
            f"{probe_rows}"
            "\n## Deviations from plan\n\nnone\n"
        )

    def row(self, probe: str, note: str = "") -> str:
        return (
            f"| `{probe}` | `{self.GUIDE}#IMPL-01`{note} | `tools/x.py` | "
            "`probe-payload:v1:abc` | `run-probes` | match | `test_name` |\n"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_three_named_probes_with_one_row_name_the_two_uncovered_bullets(
        self,
    ) -> None:
        errors = probe_coverage_errors(
            self.report(probe_rows=self.row("PROBE-01")),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(len(errors), 2, errors)
        self.assertTrue(all(f"{self.GUIDE}#IMPL-01" in error for error in errors))
        self.assertIn("DoD bullet 2", errors[0])
        self.assertIn("DoD bullet 3", errors[1])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_adding_the_two_rows_clears_it(self) -> None:
        rows = "".join(self.row(f"PROBE-0{index}") for index in (1, 2, 3))
        self.assertEqual(
            probe_coverage_errors(
                self.report(probe_rows=rows), guides={self.GUIDE: self.guide()}
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_one_stated_reason_per_uncovered_bullet_clears_it(self) -> None:
        reasons = (
            f"- No probe owed — `{self.GUIDE}#IMPL-01` DoD 2: the reader has no "
            "falsifiable payload.\n"
            f"- No probe owed — `{self.GUIDE}#IMPL-01` DoD 3: the entry point is "
            "generated.\n\n"
        )
        self.assertEqual(
            probe_coverage_errors(
                self.report(probe_rows=self.row("PROBE-01"), reasons=reasons),
                guides={self.GUIDE: self.guide()},
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_blank_stated_reason_does_not_clear_it(self) -> None:
        reasons = f"- No probe owed — `{self.GUIDE}#IMPL-01` DoD 2, 3: \n\n"
        errors = probe_coverage_errors(
            self.report(probe_rows=self.row("PROBE-01"), reasons=reasons),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(len(errors), 2, errors)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_grouped_row_covers_only_the_bullets_it_names(self) -> None:
        rows = self.row("PROBE-01", note=" DoD 1, 2")
        errors = probe_coverage_errors(
            self.report(probe_rows=rows), guides={self.GUIDE: self.guide()}
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("DoD bullet 3", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_quoted_probe_word_manufactures_no_owed_row(self) -> None:
        bullets = (
            "- [ ] `python3 references/scratch_workspace.py run-probes` is documented.\n"
            "- [ ] Ruff and mypy are clean.\n"
        )
        self.assertEqual(
            probe_coverage_errors(
                self.report(dod="DoD 2/2"),
                guides={self.GUIDE: self.guide(bullets=bullets)},
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_card_with_no_probe_bullet_keeps_an_empty_probe_table_legal(self) -> None:
        bullets = "- [ ] Ruff is clean.\n- [ ] mypy is clean.\n"
        report = self.report(dod="DoD 2/2")
        guides = {self.GUIDE: self.guide(bullets=bullets)}
        self.assertEqual(probe_coverage_errors(report, guides=guides), [])
        self.assertEqual(dod_figure_errors(report, guides=guides), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unevidenced_probe_bullet_lowers_the_dod_ceiling(self) -> None:
        errors = dod_figure_errors(
            self.report(probe_rows=self.row("PROBE-01"), dod="DoD 4/4"),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("above the 2 DoD bullets", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_lowered_figure_passes(self) -> None:
        self.assertEqual(
            dod_figure_errors(
                self.report(probe_rows=self.row("PROBE-01"), dod="DoD 2/4"),
                guides={self.GUIDE: self.guide()},
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_figure_above_the_bullet_count_errors_independently_of_probes(
        self,
    ) -> None:
        bullets = "- [ ] Ruff is clean.\n- [ ] mypy is clean.\n"
        guides = {self.GUIDE: self.guide(bullets=bullets)}
        report = self.report(dod="DoD 3/3")
        self.assertEqual(probe_coverage_errors(report, guides=guides), [])
        errors = dod_figure_errors(report, guides=guides)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("above the 2 DoD bullets", errors[0])

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self) -> None:
        corpus = tracked_report_corpus(
            PROBE_COVERAGE_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                "no Git work tree, or "
                f"{PROBE_COVERAGE_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        guides = tracked_guide_texts()
        self.assertTrue(guides, "no tracked guide is readable")
        # The pre-rule floors read the **ungated** corpus; see the identical guard on
        # `ReportedArtifactIsCarriedOrDeviatedTests` above and
        # `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(pre),
                PRE_RULE_PROBE_COVERAGE_REPORT_FLOOR,
                "the pre-boundary implementation-report corpus collapsed, so this "
                "sweep is reading a set it no longer recognises",
            )
            self.assertGreaterEqual(
                sum(
                    1
                    for _record, text in pre
                    if probe_coverage_errors(text, guides=guides)
                ),
                PRE_RULE_PROBE_COVERAGE_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the uncovered probes "
                "measured at the boundary, so the reader has stopped matching rather "
                "than the corpus having improved",
            )
            self.assertGreaterEqual(
                sum(
                    1 for _record, text in pre if dod_figure_errors(text, guides=guides)
                ),
                PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the inflated DoD figures "
                "measured at the boundary, so the figure reader has stopped matching",
            )
        offenders = {
            record: errors
            for record, text in post
            if (
                errors := probe_coverage_errors(text, guides=guides)
                + dod_figure_errors(text, guides=guides)
            )
        }
        self.assertEqual(
            offenders, {}, f"post-rule reports break the rule: {offenders}"
        )


class InstallationEvidenceFieldTests(unittest.TestCase):
    """IV-02: a post-boundary implementation report records installation, and unequal
    counts error naming the agent. See the module comment above
    `INSTALLATION_RULE_COMMIT` for the subject set and the boundary."""

    def report(self, field: str | None) -> str:
        line = "" if field is None else f"- **{INSTALLATION_FIELD}:** {field}\n"
        return (
            "# Implementation Report\n\n"
            "## Summary\n"
            "- **Result commit:** `abc1234`\n"
            f"{line}"
            "\n## Card results\n\nnone\n"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_unequal_counts_error_once_naming_the_agent(self) -> None:
        errors = installation_field_errors(
            self.report("tracked 29; claude 29; codex 20")
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("`codex`", errors[0])
        self.assertIn("20", errors[0])
        self.assertIn("29", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_equal_counts_produce_no_error(self) -> None:
        self.assertEqual(
            installation_field_errors(self.report("tracked 29; claude 29; codex 29")),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_not_applicable_produces_no_error(self) -> None:
        self.assertEqual(installation_field_errors(self.report("not applicable")), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_only_the_leading_evidence_segment_is_interpreted(self) -> None:
        self.assertEqual(
            installation_field_errors(
                self.report(
                    "`not applicable` — no skill directory was added, renamed or removed"
                )
            ),
            [],
        )
        self.assertEqual(
            installation_field_errors(
                self.report(
                    "`tracked 29; agent 29` — ./install.sh exited 0 and linked both agents"
                )
            ),
            [],
        )
        errors = installation_field_errors(
            self.report(
                "`tracked 29; agent 20` — the explanatory prose is not evidence"
            )
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("`agent`", errors[0])
        self.assertIn("20", errors[0])
        self.assertIn("29", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_omitted_field_is_exactly_one_error(self) -> None:
        errors = installation_field_errors(self.report(None))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(INSTALLATION_FIELD, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_deliberately_skipped_agent_records_its_reason(self) -> None:
        self.assertEqual(
            installation_field_errors(
                self.report("tracked 29; claude 29; codex skipped (SKIP_CODEX=1)")
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_blank_value_fails(self) -> None:
        errors = installation_field_errors(self.report(""))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("blank", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_count_with_no_agent_is_compared_against_nothing(self) -> None:
        errors = installation_field_errors(self.report("tracked 29"))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("no agent", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_value_that_records_no_tracked_count_errors(self) -> None:
        errors = installation_field_errors(self.report("ran ./install.sh"))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("tracked N", errors[0])

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self) -> None:
        corpus = tracked_report_corpus(
            INSTALLATION_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {INSTALLATION_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        # The pre-rule floors read the **ungated** corpus; see
        # `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(pre),
                PRE_RULE_INSTALLATION_REPORT_FLOOR,
                "the pre-boundary implementation-report corpus collapsed, so this "
                "sweep is reading a set it no longer recognises",
            )
            self.assertGreaterEqual(
                sum(1 for _record, text in pre if installation_field_errors(text)),
                PRE_RULE_INSTALLATION_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the omissions measured at "
                "the boundary, so the reader has stopped matching rather than the "
                "corpus having improved",
            )
        offenders = {
            record: errors
            for record, text in post
            if (errors := installation_field_errors(text))
        }
        self.assertEqual(
            offenders, {}, f"post-rule reports break the rule: {offenders}"
        )


class CardResultPlaceholderTests(unittest.TestCase):
    """v109 CR-01: a brace placeholder such as `{root}` is no copied reading.

    Measured on the 1718 verification draft: its IMPL-4 cell's only braces were
    `{root}`, and the reader refused it as an undated mapping literal (G-301).
    The first module's names are read at call time: it imports this shard
    before it defines them.
    """

    REFUSAL = (
        "docs/impl-guides/g.md#IMPL-1: the Evidence cell quotes a mapping literal "
        "but names no commit, so the reading it copies cannot be dated to any tree"
    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_placeholder_only_cell_names_no_commit_and_passes(self) -> None:
        for evidence in (
            "Uncovered: on this host the real `{root}` has no Codex trust entry",
            "the recipe writes `{path}/x` for rows `{n}`",
        ):
            fixture = shard_1._card_result_fixture(
                result_commit=f"`{'a' * 40}`",
                evidence=evidence,
                heading=shard_1.CARD_VERIFICATION_HEADING,
            )
            with self.subTest(evidence=evidence):
                self.assertEqual(shard_1.card_result_reading_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_real_undated_reading_is_still_refused_beside_a_placeholder(
        self,
    ) -> None:
        for evidence in (
            "`{root}`; reading re-run: {'x': 1}",
            'reading re-run: {"ok": true}',
            "reading re-run: {'type': …}",
        ):
            fixture = shard_1._card_result_fixture(
                result_commit=f"`{'a' * 40}`",
                evidence=evidence,
                heading=shard_1.CARD_VERIFICATION_HEADING,
            )
            with self.subTest(evidence=evidence):
                self.assertEqual(
                    shard_1.card_result_reading_errors(fixture), [self.REFUSAL]
                )
