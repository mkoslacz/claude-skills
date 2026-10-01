"""Public correction keeps immutable observations and only removes proven clerical duplicates."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from tests import test_round_close as fixture
from tools import observation_correction as correction
from tools import round_close as close


class ObservationCorrectionTests(unittest.TestCase):
    def setUp(self) -> None:
        helper = fixture.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper = helper
        self.root, self.guide = helper.root, helper.guide
        self.ledger = self.root / "correction-ledger.md"
        self.refs = {f"{helper.fixture.SOURCE}#OP-01", f"{helper.fixture.SOURCE}#OP-02"}
        self.verify_path = self.root / helper.verification
        self.verify_text = self.verify_path.read_text()
        self.verify_path.unlink()
        self.rows: list[str] = []
        self.write_row(0, 3, "package", self.refs, set(), self.refs)
        self.commit("bootstrap")
        self.write_row(1, 4, "implementation", self.refs, set(), set())
        self.original = self.commit(
            "implementation observation omitted target metadata"
        )
        self.original_bytes = self.ledger.read_bytes()

    def commit(self, reason: str) -> str:
        fixture.git(self.root, "add", "--all")
        fixture.git(self.root, "commit", "-qm", reason)
        return fixture.git(self.root, "rev-parse", "HEAD")

    def write_row(
        self,
        number: int,
        delivery: int,
        phase: str,
        opened: set[str],
        left: set[str],
        target: set[str],
    ) -> None:
        def refs(values: set[str]) -> str:
            return close._ref_cell(sorted(values))

        self.rows.append(
            f"| {number} | {delivery} | {phase} | `{close.open_set_digest(opened)}` · {len(opened)} | "
            f"{refs(left)} | **empty** | {refs(target)} | `{self.guide}` | "
            f"{3 if number == 0 else 1} | {'baseline' if number == 0 else 'attempt 4 awaiting verification'} | none | none |"
        )
        self.ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n"
            + fixture.LEDGER.replace(
                "\n## A prose section",
                "\n" + "\n".join(self.rows) + "\n\n## A prose section",
            )
        )
        path = (
            self.root
            / close.EVIDENCE_ROOT
            / f"round-{delivery}"
            / f"{self.ledger.stem}-open-refs-{number}.json"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            close.canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": number,
                    "delivery_round": delivery,
                    "digest": close.open_set_digest(opened),
                    "cardinality": len(opened),
                    "refs": sorted(opened),
                }
            )
        )

    def duplicate(
        self,
        *,
        provenance: bool = True,
        extra: str | None = None,
        structured_provenance: bool = False,
    ) -> None:
        self.write_row(2, 4, "implementation", self.refs, set(), self.refs)
        if provenance:
            self.ledger.write_text(
                self.ledger.read_text()
                + "\n## Observation provenance\n\nObservation 2 only corrects observation 1's omitted target metadata. No new attempt or measurement occurred.\n"
            )
        if extra is not None:
            (self.root / extra).write_text("a separate measurement or failed attempt\n")
        if structured_provenance:
            self.ledger.write_text(
                self.ledger.read_text()
                + "\n| Measurement | Result |\n|---|---|\n| repeat | FAILED |\n"
            )
        self.duplicate_commit = self.commit("record original metadata-only explanation")
        self.native = self.root / ".git" / "operator-native.json"
        self.write_authorization()

    def write_authorization(
        self, *, role: str = "user", quote: str | None = None
    ) -> None:
        self.native.write_text(
            json.dumps(
                [
                    {"type": "session_meta", "payload": {"id": "operator-session"}},
                    {
                        "type": "response_item",
                        "payload": {
                            "id": "operator-authorization",
                            "role": role,
                            "content": [
                                {
                                    "type": "input_text",
                                    "text": quote
                                    if quote is not None
                                    else f"Authorize observation metadata correction: correction-ledger.md; original {self.original}; redundant {self.duplicate_commit}. I confirm no separate implementation attempt, measurement, or state change occurred between these observations.",
                                }
                            ],
                        },
                    },
                ]
            )
        )

    def finish(self, *, extra_stall: bool = False) -> None:
        if extra_stall:
            self.write_row(3, 4, "measurement", self.refs, set(), self.refs)
            self.commit("a real repeated measurement without progress")
        number = len(self.rows)
        self.verify_path.write_text(
            self.verify_text.replace(
                "| partial | independent remaining product gap |",
                "| verified | independent resolved product gap |",
            )
            .replace("| IV-01 | IMPL-2 | medium | rejected measurement |\n", "")
            .replace("- State: `partial`", "- State: `verified`")
            .replace(", IV-01", "")
        )
        self.write_row(number, 4, "verification", set(), self.refs, set())
        # Writing a new observation retains the original provenance section.
        if hasattr(self, "duplicate_commit"):
            self.ledger.write_text(
                self.ledger.read_text()
                + "\n## Observation provenance\n\nOriginal metadata-only duplicate retained.\n"
            )
        self.commit("independent verification and genuine complete closure")

    def command(
        self, *, redundant: bool = True, confirmation: bool = True
    ) -> tuple[int, str, str]:
        argv = [
            "correct-observation",
            "--root",
            str(self.root),
            "--ledger",
            str(self.ledger),
            "--guide",
            self.guide,
            "--verification",
            self.helper.verification,
            "--iter",
            "1",
            "--reason",
            "Restore targets omitted by the original command",
        ]
        if redundant:
            argv += ["--redundant-iter", "2"]
        if confirmation:
            argv += ["--confirm-no-execution"]
        if hasattr(self, "native"):
            argv += [
                "--native",
                str(self.native),
                "--message",
                "operator-authorization",
            ]
        with patch.object(close, "validate_record_bytes", return_value=[]):
            return fixture.drive(*argv)

    def assert_refused_unchanged(self, needle: str, **kwargs: bool) -> None:
        before = self.ledger.read_bytes()
        status, _, error = self.command(**kwargs)
        self.assertEqual(status, 1)
        self.assertRegex(error, needle)
        self.assertEqual(before, self.ledger.read_bytes())

    def test_public_correction_preserves_originals_and_resumes_at_original_cost(
        self,
    ) -> None:
        self.duplicate()
        self.finish()
        before = self.ledger.read_bytes()
        snapshots = {
            path: path.read_bytes() for path in self.root.rglob("*open-refs-*.json")
        }
        status, output, error = self.command()
        self.assertEqual((status, error), (0, ""))
        result = json.loads(output)
        self.assertEqual(
            (
                result["state"]["spent_rounds"],
                result["state"]["ledger_iteration"],
                result["state"]["open_set_cardinality"],
            ),
            (4, 2, 0),
        )
        self.assertEqual(self.ledger.read_bytes()[: len(before)], before)
        self.assertEqual(snapshots, {path: path.read_bytes() for path in snapshots})
        self.assertEqual(
            correction._blob(self.root, self.original, "correction-ledger.md"),
            self.original_bytes,
        )
        self.commit("authorized clerical correction")
        with patch.object(close, "validate_record_bytes", return_value=[]):
            resumed = fixture.succeeds(
                self,
                "resume",
                "--root",
                str(self.root),
                "--ledger",
                str(self.ledger),
                "--guide",
                self.guide,
                "--verification",
                self.helper.verification,
            )
        self.assertEqual(
            (
                resumed["spent_rounds"],
                resumed["ledger_iteration"],
                resumed["open_target_ivs"],
            ),
            (4, 2, []),
        )
        self.assertEqual(
            (resumed["raw_ledger_iteration"], resumed["next_observation_iteration"]),
            (3, 4),
        )
        previous = (
            self.root
            / close.EVIDENCE_ROOT
            / "round-4"
            / f"{self.ledger.stem}-open-refs-3.json"
        )
        with patch.object(close, "validate_record_bytes", return_value=[]):
            observed = fixture.succeeds(
                self,
                "observe",
                "--root",
                str(self.root),
                "--ledger",
                str(self.ledger),
                "--iter",
                "4",
                "--delivery-round",
                "4",
                "--phase",
                "verification",
                "--guide",
                self.guide,
                "--round-cost",
                "1",
                "--progress",
                "**ELI5:** closing outcomes remain owed",
                "--gate",
                "none",
                "--terminator",
                "none",
                "--previous",
                str(previous),
            )
        self.assertEqual(observed["iteration"], 4)
        self.commit("ordinary next observation preserves raw indices")
        with patch.object(close, "validate_record_bytes", return_value=[]):
            _, final_state = close.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=self.helper.verification,
                ledger=self.ledger,
            )
        self.assertEqual(
            (
                final_state["spent_rounds"],
                final_state["ledger_iteration"],
                final_state["raw_ledger_iteration"],
            ),
            (4, 3, 4),
        )

    def test_missing_confirmation_refuses_before_writing(self) -> None:
        self.duplicate()
        self.finish()
        self.assert_refused_unchanged("confirm-no-execution", confirmation=False)

    def test_missing_original_provenance_refuses(self) -> None:
        self.duplicate(provenance=False)
        self.finish()
        self.assert_refused_unchanged("original committed Observation provenance")

    def test_assistant_message_cannot_authorize_suppression(self) -> None:
        self.duplicate()
        self.finish()
        self.write_authorization(role="assistant")
        self.assert_refused_unchanged("original native user message")

    def test_unrelated_user_yes_cannot_authorize_suppression(self) -> None:
        self.duplicate()
        self.finish()
        self.write_authorization(quote="Yes, please continue")
        self.assert_refused_unchanged("both original full commits")

    def test_missing_native_record_refuses(self) -> None:
        self.duplicate()
        self.finish()
        self.native.unlink()
        self.assert_refused_unchanged("cannot read runtime record")

    def test_replay_remains_portable_when_original_native_file_is_unavailable(
        self,
    ) -> None:
        self.duplicate()
        self.finish()
        status, _, error = self.command()
        self.assertEqual((status, error), (0, ""))
        self.commit("authorized correction")
        self.native.unlink()
        with patch.object(close, "validate_record_bytes", return_value=[]):
            status, _, error = fixture.drive(
                "resume",
                "--root",
                str(self.root),
                "--ledger",
                str(self.ledger),
                "--guide",
                self.guide,
                "--verification",
                self.helper.verification,
            )
        self.assertEqual((status, error), (0, ""))

    def test_separate_measurement_evidence_cannot_be_suppressed(self) -> None:
        self.duplicate(extra="measurement.txt")
        self.finish()
        self.assert_refused_unchanged("attempt, measurement, or other state")

    def test_machine_readable_measurement_cannot_hide_inside_provenance(self) -> None:
        self.duplicate(structured_provenance=True)
        self.finish()
        self.assert_refused_unchanged("structured cost/measurement evidence")

    def test_user_denial_naming_correct_refs_is_not_authorization(self) -> None:
        self.duplicate()
        self.finish()
        self.write_authorization(
            quote=f"Do NOT suppress correction-ledger.md between {self.original} and {self.duplicate_commit}; I performed a second failed measurement."
        )
        self.assert_refused_unchanged("exact explicit declaration")

    def test_intervening_state_commit_cannot_be_suppressed(self) -> None:
        (self.root / "measurement.txt").write_text("measured without progress\n")
        self.commit("separate actual measurement")
        self.duplicate()
        self.finish()
        self.assert_refused_unchanged("directly after the original")

    def test_equal_findings_with_changed_cost_cannot_be_suppressed(self) -> None:
        self.write_row(2, 4, "implementation", self.refs, set(), self.refs)
        self.rows[-1] = self.rows[-1].replace(" | 1 | ", " | 2 | ")
        self.ledger.write_text(
            self.ledger.read_text().replace(
                "| 2 | 4 | implementation", "| 2 | 5 | implementation"
            )
        )
        self.commit("separate failed attempt with unchanged findings")
        self.assert_refused_unchanged("changes more than", redundant=True)

    def test_original_snapshot_tampering_refuses(self) -> None:
        self.duplicate()
        self.finish()
        snapshot = (
            self.root
            / close.EVIDENCE_ROOT
            / "round-4"
            / f"{self.ledger.stem}-open-refs-1.json"
        )
        snapshot.write_text(snapshot.read_text() + " ")
        self.assert_refused_unchanged("snapshot.*byte-identical")

    def test_a_real_repeated_measurement_still_causes_stall(self) -> None:
        self.duplicate()
        self.finish(extra_stall=True)
        self.assert_refused_unchanged("terminal.*stall|terminal.*STALL")

    def test_repairing_omission_alone_does_not_neutralize_second_observation(
        self,
    ) -> None:
        self.duplicate()
        self.finish()
        self.assert_refused_unchanged(
            "terminal.*stall|terminal.*STALL", redundant=False
        )

    def test_single_omission_needs_no_no_execution_declaration(self) -> None:
        self.finish()
        status, output, error = self.command(redundant=False, confirmation=False)
        self.assertEqual((status, error), (0, ""))
        self.assertEqual(json.loads(output)["correction"]["redundant"], None)

    def test_zero_without_independent_closure_is_not_a_correction(self) -> None:
        self.duplicate()
        self.finish()
        self.verify_path.write_text(self.verify_text)
        self.commit("a partial verdict cannot support the claimed zero")
        self.assert_refused_unchanged("cardinality/digest does not bind")

    def test_protected_verdict_admission_is_not_bypassed(self) -> None:
        self.duplicate()
        self.finish()
        before = self.ledger.read_bytes()
        with self.assertRaises(close.RoundCloseError):
            correction.correct(
                root=self.root,
                ledger=self.ledger,
                guide=self.guide,
                verification=self.helper.verification,
                iteration=1,
                reason="Restore original metadata",
                redundant_iteration=2,
                confirm_no_execution=True,
                native=self.native,
                message="operator-authorization",
            )
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_later_correction_cannot_alter_original_target_proof(self) -> None:
        self.duplicate()
        self.finish()
        status, _, error = self.command()
        self.assertEqual((status, error), (0, ""))
        self.commit("correction")
        record = correction.read(self.ledger.read_text())
        assert record is not None
        record["target_subset"] = []
        self.ledger.write_text(
            self.ledger.read_text().split(f"\n## {correction.HEADING}")[0]
            + f"\n## {correction.HEADING}\n\n```json\n{json.dumps(record)}\n```\n"
        )
        self.commit("tampered correction")
        with patch.object(close, "validate_record_bytes", return_value=[]):
            status, _, error = fixture.drive(
                "resume",
                "--root",
                str(self.root),
                "--ledger",
                str(self.ledger),
                "--guide",
                self.guide,
                "--verification",
                self.helper.verification,
            )
        self.assertEqual(status, 1)
        self.assertEqual(
            error,
            "round close blocked: observation-correction: committed correction evidence cannot be rewritten\n",
        )


if __name__ == "__main__":
    unittest.main()
