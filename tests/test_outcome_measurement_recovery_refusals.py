"""Negative controls over one complete retained protected recovery history."""

from __future__ import annotations

from contextlib import contextmanager
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tests.outcome_recovery_fixture import PartialSourceFixture, RecoveryFixture
from tests.test_round_close import git
from tools import outcome_measurement_recovery as recovery


class OutcomeRecoveryRefusalTests(unittest.TestCase):
    """One real native fixture serves read-only mutations; every file is restored."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        base = Path(cls.directory.name).resolve()
        root = base / "consumer"
        root.mkdir()
        cls.fixture = RecoveryFixture(root, base / "native")
        _, draft = cls.fixture.report_draft()
        cls.text = draft.read_text()
        capsule = cls.text.split(recovery.HEADING, 1)[1].split("```json\n", 1)[1]
        cls.proof = json.loads(capsule.split("```", 1)[0])
        cls.spec = cls.proof["subject"]
        cls.baseline = git(root, "rev-parse", "HEAD")

    def setUp(self) -> None:
        self.assertEqual(git(self.fixture.root, "rev-parse", "HEAD"), self.baseline)

    def tearDown(self) -> None:
        # This checkout belongs solely to this TemporaryDirectory fixture.
        # Restoring its exact history keeps later refusals on their intended seam.
        git(self.fixture.root, "reset", "--hard", self.baseline)

    @contextmanager
    def changed_file(self, path: Path, text: str | None):
        before = path.read_bytes()
        try:
            if text is None:
                path.unlink()
            else:
                path.write_text(text)
            yield
        finally:
            path.write_bytes(before)

    def validate(self, proof: dict | None = None):
        text = (
            self.text
            if proof is None
            else recovery.render_report(
                self.fixture.root, self.fixture.recovered_report, proof
            )
        )
        return recovery.validate_report(
            self.fixture.root, self.fixture.recovered_report, text
        )

    def test_initial_a_b_c_and_mixed_batches_cannot_be_laundered_as_not_read(
        self,
    ) -> None:
        fixture = self.fixture
        original = (fixture.root / fixture.outcome).read_text()
        for label in ("A", "B", "C", "mixed"):
            with self.subTest(original_class=label):
                path = f"docs/audits/outcome-review-initial-{label.lower()}-20260103-1200.md"
                candidate = original.replace(fixture.outcome, path)
                finding = next(
                    line
                    for line in candidate.splitlines()
                    if line.startswith("| EFF-01 |")
                )
                if label == "mixed":
                    extra = finding.replace("EFF-01", "EFF-02", 1).replace(
                        "| not read |", "| A |", 1
                    )
                    candidate = candidate.replace(finding, finding + "\n" + extra)
                    expected = next(
                        line
                        for line in candidate.splitlines()
                        if line.startswith(f"| `{path}#EFF-01` |")
                    )
                    candidate = candidate.replace(
                        expected, expected + "\n" + expected.replace("EFF-01", "EFF-02")
                    ).replace("- Scope: `EFF-01`", "- Scope: `EFF-01, EFF-02`")
                else:
                    candidate = candidate.replace(
                        finding, finding.replace("| not read |", f"| {label} |", 1)
                    )
                fixture.write(path, candidate)
                fixture.commit("publish initial non-recovery classification " + label)
                spec = copy.deepcopy(self.spec)
                spec["source_report"] = path
                spec["expected_base"] = git(fixture.root, "rev-parse", "HEAD")
                spec["effect_refs"] = [f"{path}#EFF-01"]
                if label == "mixed":
                    spec["effect_refs"].append(f"{path}#EFF-02")
                spec["outcomes"] = [
                    path if item == fixture.outcome else item
                    for item in spec["outcomes"]
                ]
                with self.assertRaisesRegex(
                    ValueError, "entire unmixed not-read batch"
                ):
                    recovery._source_subject(fixture.root, spec, live=False)

    def test_changed_published_class_reader_and_source_are_refused(self) -> None:
        fixture = self.fixture
        path = fixture.root / fixture.outcome
        original = path.read_text()
        finding = next(
            line for line in original.splitlines() if line.startswith("| EFF-01 |")
        )
        changes = {
            **{
                label: original.replace(
                    finding, finding.replace("| not read |", f"| {label} |", 1)
                )
                for label in ("A", "B", "C")
            },
            "observable": original.replace(
                f"| `{fixture.effect}` | product marker |",
                f"| `{fixture.effect}` | unrelated product property |",
            ),
            "reader": original.replace(
                f"| `{fixture.effect}` | product marker | independent fixture read |",
                f"| `{fixture.effect}` | product marker | different command |",
            ),
            "source": original.replace(fixture.sources[5], fixture.sources[0]),
        }
        try:
            for label, changed in changes.items():
                with self.subTest(tamper=label):
                    path.write_text(changed)
                    fixture.commit("alter published recovery source " + label)
                    spec = copy.deepcopy(self.spec)
                    spec["expected_base"] = git(fixture.root, "rev-parse", "HEAD")
                    with self.assertRaisesRegex(
                        ValueError, "original outcome changed after publication"
                    ):
                        recovery._source_subject(fixture.root, spec, live=False)
        finally:
            path.write_text(original)

    def test_changed_underlying_source_observable_and_guide_scope_refuse(self) -> None:
        fixture = self.fixture
        for label, relative, before, after in (
            (
                "root effect",
                fixture.sources[5],
                "product marker",
                "different observable",
            ),
            ("guide scope", fixture.guide, "src/product.py", "src/another.py"),
        ):
            with self.subTest(source=label):
                path = fixture.root / relative
                original = path.read_text()
                changed = original.replace(before, after)
                self.assertNotEqual(changed, original)
                path.write_text(changed)
                fixture.commit("alter frozen recovery input " + label)
                spec = copy.deepcopy(self.spec)
                spec["expected_base"] = git(fixture.root, "rev-parse", "HEAD")
                with self.assertRaisesRegex(
                    ValueError, "source lifecycle artifact changed after publication"
                ):
                    recovery._source_subject(fixture.root, spec, live=False)
                git(fixture.root, "reset", "--hard", self.baseline)

    def test_wrong_refs_stale_conformance_and_repair_provenance_refuse(self) -> None:
        cases = (
            (
                "empty batch",
                lambda spec: spec.update(effect_refs=[]),
                "exact original batch",
            ),
            (
                "duplicate ref",
                lambda spec: spec.update(effect_refs=[self.fixture.effect] * 2),
                "exact original batch",
            ),
            (
                "wrong ref",
                lambda spec: spec.update(
                    effect_refs=[self.fixture.effect.replace("EFF-01", "EFF-99")]
                ),
                "exact original batch",
            ),
            (
                "stale head",
                lambda spec: spec.update(
                    verification="docs/impl-guides/stale-verify-report-20260101-1200.md"
                ),
                "closing provenance differs",
            ),
            (
                "missing repair",
                lambda spec: spec["repair"].update(files={}),
                "repair files missing",
            ),
            (
                "false repair",
                lambda spec: spec["repair"].update(files={"measurement.py": "0" * 64}),
                "repair commit proof differs",
            ),
            (
                "product repair",
                lambda spec: spec["repair"].update(root=str(self.fixture.root)),
                "repair must be external",
            ),
        )
        for label, change, message in cases:
            with self.subTest(refusal=label):
                spec = copy.deepcopy(self.spec)
                change(spec)
                with self.assertRaisesRegex(ValueError, message):
                    recovery._source_subject(self.fixture.root, spec, live=False)

    def test_missing_failure_consent_and_native_authority_are_not_saved_by_capsule(
        self,
    ) -> None:
        original_context = json.loads(
            Path(self.spec["original"]["context"]).read_text()
        )
        evidence = Path(
            original_context["protected_dispatch"]["envelope"]["protected_execution"][
                "evidence_directory"
            ]
        )
        files = (
            Path(self.spec["original"]["native"]),
            Path(self.spec["authorization"]["native"]),
            evidence / "admission.json",
            Path(self.proof["claim_path"]),
        )
        for path in files:
            with (
                self.subTest(missing=path.name),
                self.changed_file(path, None),
                self.assertRaises((ValueError, OSError)),
            ):
                self.validate()

    @contextmanager
    def changed_fresh_measurement(
        self, *, record_change=None, return_change=None, event_change=None
    ):
        """Retain actual native event bytes, then reconcile the candidate capsule.

        Changing both copies deliberately gets past mere capture equality. The
        reader must still reject the wrong command/hash/owner or withhold closure
        for an invalid measurement even when the child returned zero.
        """
        proof = copy.deepcopy(self.proof)
        capture = proof["measurement"]
        event = capture["event"]
        returned = json.loads(event["payload"]["item"]["content_items"][0]["text"])
        if record_change is not None:
            record = json.loads(capture["text"])
            record_change(record)
            capture["text"] = recovery.round_close.canonical_json(record)
            returned.update(
                sha256=hashlib.sha256(capture["text"].encode()).hexdigest(),
                evidence=record,
                measurement_valid=record["measurement_valid"],
            )
        if return_change is not None:
            return_change(returned)
        event["payload"]["item"]["content_items"][0]["text"] = (
            recovery.round_close.canonical_json(returned)
        )
        if event_change is not None:
            event_change(event)
        native = Path(capture["native"])
        rows = [
            json.loads(line) for line in native.read_text().splitlines() if line.strip()
        ]
        original_event = self.proof["measurement"]["event"]
        self.assertEqual(rows.count(original_event), 1)
        rows[rows.index(original_event)] = event
        text = "".join(json.dumps(row) + "\n" for row in rows)
        with self.changed_file(native, text):
            yield proof

    def test_fresh_native_command_digest_owner_and_validity_must_match(self) -> None:
        cases = (
            (
                "command",
                {
                    "event_change": lambda event: event["payload"]["item"][
                        "arguments"
                    ].update(command=["false"])
                },
                "native measurement command differs",
            ),
            (
                "digest",
                {"return_change": lambda returned: returned.update(sha256="0" * 64)},
                "native measurement digest differs",
            ),
            (
                "owner",
                {
                    "record_change": lambda record: record.update(
                        measurement_owner="another-reader"
                    )
                },
                "measurement belongs to another owner",
            ),
            (
                "validity",
                {
                    "return_change": lambda returned: returned.update(
                        measurement_valid=False
                    )
                },
                "native measurement validity differs",
            ),
        )
        for label, change, message in cases:
            with (
                self.subTest(native=label),
                self.changed_fresh_measurement(**change) as proof,
                self.assertRaisesRegex(ValueError, message),
            ):
                self.validate(proof)

    def test_zero_exit_requires_clean_closeout_and_the_executed_native_command(
        self,
    ) -> None:
        cases = (
            (
                "unclean owner",
                lambda record: record["owner_closeout"].update(clean=False),
            ),
            (
                "live lease",
                lambda record: record["owner_closeout"].update(lease_absent=False),
            ),
            (
                "changed snapshot",
                lambda record: record["snapshot_integrity"].update(unchanged=False),
            ),
            ("source drift", lambda record: record.update(source_unchanged=False)),
            ("no native child", lambda record: record.update(native_command=None)),
            (
                "another native command",
                lambda record: record.update(native_command=["false"]),
            ),
        )
        for label, change in cases:
            with (
                self.subTest(measurement=label),
                self.changed_fresh_measurement(record_change=change) as proof,
            ):
                self.assertEqual(
                    json.loads(proof["measurement"]["text"])["measurement_result"][
                        "returncode"
                    ],
                    0,
                )
                result = self.validate(proof)
                self.assertEqual(result.achieved_refs, frozenset())
                self.assertEqual(result.effect_refs, frozenset({self.fixture.effect}))

    def test_original_owner_cannot_supply_the_fresh_native_measurement(self) -> None:
        metadata = json.loads(self.fixture.context.read_text())
        for owner in (self.fixture.old_owner, self.spec["orchestrator_owner"]):
            with (
                self.subTest(owner=owner),
                self.assertRaisesRegex(
                    ValueError, "reused or self-issued recovery owner"
                ),
            ):
                recovery.RecoveryPolicy(metadata).authorize(
                    owner,
                    Path(self.proof["measurement"]["native"]),
                    self.proof["claim"]["adjudication"],
                    "forbidden-reuse",
                )

    def test_product_changes_before_publication_refuse_but_later_history_does_not(
        self,
    ) -> None:
        fixture = self.fixture
        product = fixture.root / "src/product.py"
        original = product.read_text()
        for committed in (False, True):
            with self.subTest(before_publication_committed=committed):
                product.write_text("marker = 'changed after measurement'\n")
                if committed:
                    fixture.commit("change product before publishing the reading")
                with self.assertRaises(ValueError):
                    self.validate()
                git(fixture.root, "reset", "--hard", self.baseline)
                self.assertEqual(product.read_text(), original)
        fixture.write(fixture.recovered_report, self.text)
        published = fixture.commit("publish the fresh reading at its measured subject")
        product.write_text("marker = 'later unrelated delivery'\n")
        fixture.commit("later product history does not rewrite a historical reading")
        proof = self.validate()
        self.assertEqual(proof.publication_commit, published)
        self.assertEqual(proof.achieved_refs, frozenset({fixture.effect}))


class RetainedRecoveryToolkitTests(unittest.TestCase):
    class RetainedCallReached(Exception):
        pass

    def fixture(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        toolkit = root / "retained-toolkit"
        (toolkit / "tools").mkdir(parents=True)
        (toolkit / "tools/codex_thread.py").write_text("")
        other_toolkit = root / "other-toolkit"
        (other_toolkit / "tools").mkdir(parents=True)
        (other_toolkit / "tools/codex_thread.py").write_text("")
        log = root / "events.jsonl"
        log.write_text("")
        record = root / "native.jsonl"
        argv = [
            str(root / "codex"),
            str(toolkit / "tools/codex_thread.py"),
            "--log",
            str(log),
            "--cd",
            str(root),
            "--task-class",
            "verification",
            "--orchestrator-runtime",
            "codex",
            "--sandbox",
            "read-only",
            "--model",
            "gpt-6-astra",
            "--effort",
            "ultra",
        ]
        call = {
            "runtime": "codex",
            "transport": "app-server",
            "provenance": "verification",
            "argv": argv,
            "launcher": {
                "argv": argv,
                "binary": str(root / "codex"),
                "version": "codex-cli fixture",
                "route": "app-server",
            },
            "record": str(record),
            "dispatch_payload_binding": {"toolkit_root": str(toolkit.resolve())},
        }
        calls = root / "calls.json"
        calls.write_text(json.dumps([call]))
        metadata = {
            "calls": str(calls),
            "record": str(record),
            "protected_dispatch": {
                "toolkit_root": str(toolkit.resolve()),
                "root": str(root),
                "expected_base": "a" * 40,
            },
        }
        return root, toolkit, other_toolkit, log, calls, metadata, call

    def test_retained_admission_uses_context_toolkit_for_launch_route(self) -> None:
        from tools import codex_thread

        _, _, _, log, _, metadata, _ = self.fixture()
        context = Path(metadata["calls"]).with_name("context.json")
        with (
            patch.object(
                codex_thread,
                "_retained_verification_call",
                side_effect=self.RetainedCallReached,
            ) as retained,
            self.assertRaises(self.RetainedCallReached),
        ):
            recovery._retained_admission(metadata, context, {})
        retained.assert_called_once_with(metadata, context, log)

    def test_retained_admission_refuses_mismatched_binding_or_provenance(self) -> None:
        from tools import round_evidence

        _, _, other_toolkit, _, _, metadata, call = self.fixture()
        call["dispatch_payload_binding"]["toolkit_root"] = str(other_toolkit.resolve())
        Path(metadata["calls"]).write_text(json.dumps([call]))
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError,
            "retained launch is not bound to its original toolkit",
        ):
            recovery._retained_admission(metadata, Path("context.json"), {})

        call["dispatch_payload_binding"]["toolkit_root"] = metadata[
            "protected_dispatch"
        ]["toolkit_root"]
        call["provenance"] = "implementation"
        Path(metadata["calls"]).write_text(json.dumps([call]))
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError,
            "retained launch is not bound to its original toolkit",
        ):
            recovery._retained_admission(metadata, Path("context.json"), {})


class OutcomeRecoveryInitialCompletenessTests(unittest.TestCase):
    def test_unrelated_root_without_verified_card_coverage_refuses(self) -> None:
        class IncompleteVerificationFixture(RecoveryFixture):
            """Card 7 still selects `ref(0, 2)`, but its row is dropped from the
            closing verification's own table — selected, yet never verified."""

            def verification_text(self, guide, impl, delivery, cards, **options):
                text = super().verification_text(
                    guide, impl, delivery, cards, **options
                )
                if delivery == 1:
                    row = (
                        f"| `{guide}#IMPL-7` | verified | independently read marker |\n"
                    )
                    assert text.count(row) == 1
                    text = text.replace(row, "", 1)
                return text

        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory).resolve()
            root = base / "consumer"
            root.mkdir()
            fixture = IncompleteVerificationFixture(root, base / "native")
            spec = {
                "expected_base": git(root, "rev-parse", "HEAD"),
                "source_report": fixture.outcome,
                "verification": fixture.verification,
                "effect_refs": [fixture.effect],
                "guide": fixture.guide,
                "outcomes": fixture.outcomes,
                "ledger": "ledger.md",
                "repair": fixture.repair,
            }
            with self.assertRaisesRegex(
                ValueError, "original root findings lack clean verified card coverage"
            ):
                recovery._source_subject(root, spec, live=False)


class PartialSourceEligibilityRefusalTests(unittest.TestCase):
    """Root 2 (selected `OP-01`/`OP-03`, excluded `OP-02`) drives every
    selected-subset refusal. Each variant bakes its mutation into root 2's
    outcome report at its one and only commit, never a later edit — a later
    edit would trip the unrelated "changed after publication" guard instead
    of the selected-subset check this test means to exercise.
    """

    NORMAL_REASON = (
        "Closed by an earlier operator `rejected` decision; the Goal's First "
        "guide never sources it."
    )
    NORMAL_EVIDENCE = (
        "docs/plumbrule/audits/operator-decisions-20260101-1300-root-rejections.md"
    )

    def build_fixture(self, mutate) -> PartialSourceFixture:
        class Variant(PartialSourceFixture):
            def add_root_outcome(self, index: int) -> None:
                if index != 1:
                    super().add_root_outcome(index)
                    return
                source, path = self.sources[1], self.root_outcomes[1]
                text = self.outcome_text(
                    source,
                    path,
                    self.verification,
                    [self.ref(1, 1), self.ref(1, 3)],
                    excluded={
                        self.ref(1, 2): (
                            PartialSourceEligibilityRefusalTests.NORMAL_REASON,
                            PartialSourceEligibilityRefusalTests.NORMAL_EVIDENCE,
                        )
                    },
                )
                self.write(path, mutate(self, text))
                self.commit("publish mutated root 2 outcome for a negative control")

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        base = Path(directory.name).resolve()
        root = base / "consumer"
        root.mkdir()
        return Variant(root, base / "native")

    @staticmethod
    def spec_for(fixture: PartialSourceFixture, **overrides) -> dict:
        spec = {
            "expected_base": git(fixture.root, "rev-parse", "HEAD"),
            "source_report": fixture.outcome,
            "verification": fixture.verification,
            "effect_refs": [fixture.effect],
            "guide": fixture.guide,
            "outcomes": fixture.outcomes,
            "ledger": "ledger.md",
            "repair": fixture.repair,
        }
        spec.update(overrides)
        return spec

    @staticmethod
    def replaced(text: str, old: str, new: str) -> str:
        assert old in text, f"fixture text missing expected substring: {old!r}"
        return text.replace(old, new, 1)

    def assert_refuses(self, mutate, message: str) -> None:
        fixture = self.build_fixture(mutate)
        with self.assertRaisesRegex(ValueError, message):
            recovery._source_subject(fixture.root, self.spec_for(fixture), live=False)

    def test_lost_selected_ref_refuses(self) -> None:
        row = "| `docs/audits/root-2.md#OP-01` | achieved | product marker | absent | present | independent fixture read |\n"
        self.assert_refuses(
            lambda fx, text: self.replaced(text, row, ""),
            "root outcome measurements are incomplete",
        )

    def test_measured_ref_the_guide_never_selected_refuses(self) -> None:
        extra = "| `docs/audits/root-2.md#OP-02` | achieved | product marker | absent | present | independent fixture read |\n"
        row = "| `docs/audits/root-2.md#OP-01` |"
        self.assert_refuses(
            lambda fx, text: self.replaced(text, row, extra + row),
            "root outcome measurements are incomplete",
        )

    def test_duplicate_measurement_refuses(self) -> None:
        row = "| `docs/audits/root-2.md#OP-01` | achieved | product marker | absent | present | independent fixture read |\n"
        self.assert_refuses(
            lambda fx, text: self.replaced(text, row, row + row),
            "root outcome measurements contain a duplicate finding",
        )

    def test_a_second_observable_for_one_finding_is_no_duplicate(self) -> None:
        row = "| `docs/audits/root-2.md#OP-01` | achieved | product marker | absent | present | independent fixture read |\n"
        extra = row.replace("product marker", "goal-level acceptance")
        fixture = self.build_fixture(
            lambda fx, text: self.replaced(text, row, row + extra)
        )
        recovery._source_subject(fixture.root, self.spec_for(fixture), live=False)

    def test_missing_exclusion_refuses(self) -> None:
        heading = (
            "\n## Excluded from measurement\n\n| Finding | Reason | Evidence |\n"
            "|---|---|---|\n| `docs/audits/root-2.md#OP-02` | "
            f"{self.NORMAL_REASON} | `{self.NORMAL_EVIDENCE}` |\n"
        )
        self.assert_refuses(
            lambda fx, text: self.replaced(text, heading, "\n"),
            "root outcome excluded-from-measurement rows do not name exactly "
            "the unselected findings",
        )

    def test_invented_exclusion_refuses(self) -> None:
        self.assert_refuses(
            lambda fx, text: self.replaced(
                text, "root-2.md#OP-02` |", "root-2.md#OP-99` |"
            ),
            "root outcome excluded-from-measurement rows do not name exactly "
            "the unselected findings",
        )

    def test_duplicate_exclusion_refuses(self) -> None:
        row = (
            "| `docs/audits/root-2.md#OP-02` | "
            f"{self.NORMAL_REASON} | `{self.NORMAL_EVIDENCE}` |\n"
        )
        self.assert_refuses(
            lambda fx, text: self.replaced(text, row, row + row),
            "root outcome excluded-from-measurement rows do not name exactly "
            "the unselected findings",
        )

    def test_blank_exclusion_reason_refuses(self) -> None:
        row = (
            "| `docs/audits/root-2.md#OP-02` | "
            f"{self.NORMAL_REASON} | `{self.NORMAL_EVIDENCE}` |\n"
        )
        blanked = f"| `docs/audits/root-2.md#OP-02` |  | `{self.NORMAL_EVIDENCE}` |\n"
        self.assert_refuses(
            lambda fx, text: self.replaced(text, row, blanked),
            "root outcome excluded-from-measurement rows do not name exactly "
            "the unselected findings",
        )

    def test_selected_overlapping_exclusion_refuses(self) -> None:
        self.assert_refuses(
            lambda fx, text: self.replaced(
                text, "root-2.md#OP-02` |", "root-2.md#OP-01` |"
            ),
            "root outcome excluded-from-measurement rows do not name exactly "
            "the unselected findings",
        )

    def test_guide_selection_outside_goal_roots_refuses(self) -> None:
        class OutsideScopeFixture(PartialSourceFixture):
            def build_card_sources(self):
                sources = super().build_card_sources()
                outside = f"{self.verification}#OP-01"
                sources[7] = [
                    outside if ref == self.ref(0, 2) else ref for ref in sources[7]
                ]
                return sources

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        base = Path(directory.name).resolve()
        root = base / "consumer"
        root.mkdir()
        fixture = OutsideScopeFixture(root, base / "native")
        with self.assertRaisesRegex(
            ValueError,
            "guide card sources do not match the Goal's Source reports",
        ):
            recovery._source_subject(fixture.root, self.spec_for(fixture), live=False)

    def test_goal_root_with_no_selected_finding_refuses(self) -> None:
        class NoSelectionFixture(PartialSourceFixture):
            def build_card_sources(self):
                sources = super().build_card_sources()
                # Root 3 (index 2) ends up with none of its findings selected:
                # card 5 falls back to an already-selected ref instead.
                sources[5] = [self.ref(0, 1)]
                return sources

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        base = Path(directory.name).resolve()
        root = base / "consumer"
        root.mkdir()
        fixture = NoSelectionFixture(root, base / "native")
        with self.assertRaisesRegex(
            ValueError,
            "guide card sources do not match the Goal's Source reports",
        ):
            recovery._source_subject(fixture.root, self.spec_for(fixture), live=False)

    def test_exclusion_row_outside_goal_roots_refuses(self) -> None:
        row = (
            "| `docs/audits/root-2.md#OP-02` | "
            f"{self.NORMAL_REASON} | `{self.NORMAL_EVIDENCE}` |\n"
        )
        foreign = (
            "| `docs/audits/outside-the-goal.md#OP-01` | "
            f"{self.NORMAL_REASON} | `{self.NORMAL_EVIDENCE}` |\n"
        )
        self.assert_refuses(
            lambda fx, text: self.replaced(text, row, row + foreign),
            "root outcome excluded-from-measurement rows do not name exactly "
            "the unselected findings",
        )

    def test_recovery_guide_must_be_the_goals_first_guide(self) -> None:
        fixture = self.build_fixture(lambda fx, text: text)
        spec = self.spec_for(fixture, guide=fixture.verification)
        with self.assertRaisesRegex(
            ValueError, "recovery guide is not the Goal's First guide"
        ):
            recovery._source_subject(fixture.root, spec, live=False)


if __name__ == "__main__":
    unittest.main()
