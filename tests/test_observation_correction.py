"""Public correction keeps immutable observations and only removes proven clerical duplicates."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from tests import test_global_gate_resumption as gate
from tests import test_round_close as fixture
from tests.artifact_layout import identity
from tools import observation_correction as correction
from tools import round_close as close
from tools.refusal_route import next_step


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


class BelowFloorDemotionTests(unittest.TestCase):
    """v117 CR-02: demote an IV a committed row promoted from below the floor.

    Measured on a consumer cycle: O(2) named three `low` IVs under a `medium`
    floor, the next verifier carried none of them, and neither O(3) nor
    `correct-observation` could be written. Here round 4 verifies IMPL-1 and
    emits a low IV-01 naming it, O(1) names the IV, and round 5 verifies IMPL-2
    and carries nothing.
    """

    def setUp(self) -> None:
        helper = fixture.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        root, guide, source = helper.root, helper.guide, helper.fixture.SOURCE
        v4, self.v5 = helper.verification, helper.verification.replace("1100", "1300")
        self.helper, self.root, self.guide, self.iv = helper, root, guide, f"{v4}#IV-01"
        report = root / v4
        report.write_text(
            report.read_text().replace(
                "| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
                "| IV-01 | IMPL-2 | medium | rejected measurement |",
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                "| IV-01 | Weak test | 💡 low | IMPL-1 | `src/path.py` | constant only | compare a value |",
            )
        )
        rows = [
            line
            for line in helper.ledger.read_text().splitlines()
            if line.startswith(("| 0 | 3 |", "| 1 | 4 |"))
        ]
        self.ledger = root / "demotion-ledger.md"
        op1, op2 = f"{source}#OP-01", f"{source}#OP-02"
        self.op2 = op2
        for count, (opened, delivery) in enumerate(
            (([op1, op2], 3), ([op2, self.iv], 4)), start=1
        ):
            self.ledger.write_text(
                "**Cycle plan:** `none — standalone goal`\n\n"
                + fixture.LEDGER.replace(
                    "\n## A prose section",
                    "\n" + "\n".join(rows[:count]) + "\n\n## A prose section",
                )
            )
            snapshot = root / close.EVIDENCE_ROOT / f"round-{delivery}"
            snapshot.mkdir(parents=True, exist_ok=True)
            (snapshot / f"demotion-ledger-open-refs-{count - 1}.json").write_text(
                close.canonical_json(
                    {
                        "schema": "round-close-open-refs-v1",
                        "iteration": count - 1,
                        "delivery_round": delivery,
                        "digest": close.open_set_digest(opened),
                        "cardinality": len(opened),
                        "refs": sorted(opened),
                    }
                )
            )
            helper.commit()
        package = "\n".join(
            line
            for line in (root / guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        i5 = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
        (root / i5).write_text(
            f"# Implementation report\n**Delivery round:** 5 of 50\n"
            f"**Source:** `{guide}`, `{v4}`\n{package}\n\n## Card results\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide}#IMPL-2` | implemented | remaining gap repaired |\n\n"
            f"## Handoff\n- Source: `{guide}`\n- Scope: `{guide}#IMPL-2`\n"
            "- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        (root / self.v5).write_text(
            f"# Verification\n**Delivery round:** 5 of 50\n"
            f"**Source:** `{guide}`, `{i5}`, `{v4}`\n{package}\n"
            f"- **Previous verification-chain head:** `{v4}`\n\n## Global checks\n"
            "| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 5/5 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | PASS | See `## Holistic audit`; completed independent walk |\n\n"
            f"## Holistic audit\nIndependent walk.\n\n{fixture.ADMISSION_BLOCK}\n"
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide}#IMPL-1` | not checked | outside the repair attempt |\n"
            f"| `{guide}#IMPL-2` | verified | independent observed repair |\n\n"
            f"## Verification chain\n\n- Attempted set: `{guide}#IMPL-2`\n"
            f"- Re-measured set: `{guide}#IMPL-2`\n\n## Handoff\n- Source: `{guide}`\n"
            f"- Scope: `{guide}#IMPL-1`, `{guide}#IMPL-2`\n- State: `verified`\n"
            "- Evidence: `fixture`\n- Next: `none`\n"
        )
        helper.commit()

    def drive(self, *argv: str) -> tuple[int, str, str]:
        with patch.object(close, "validate_record_bytes", return_value=[]):
            return fixture.drive(*argv)

    def observe(self, *extra: str) -> tuple[int, str, str]:
        previous = self.root / close.EVIDENCE_ROOT / "round-4"
        return self.drive(
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.ledger),
            "--guide",
            self.guide,
            "--iter",
            "2",
            "--delivery-round",
            "5",
            "--phase",
            "verify",
            "--round-cost",
            "1",
            "--progress",
            "fixture",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(previous / "demotion-ledger-open-refs-1.json"),
            "--demote-reason",
            "O(1) named a below-floor IV by mistake",
            *extra,
        )

    def test_observe_demotes_a_promoted_below_floor_iv_no_verifier_carried(
        self,
    ) -> None:
        before = self.ledger.read_text()
        self.assertEqual(1, self.observe("--target-subset", self.iv)[0])
        self.assertEqual(0, self.observe("--demote", self.iv)[0])
        self.helper.commit()
        written = self.ledger.read_text()
        record = correction.read(written)
        assert record is not None
        status, out, _ = self.drive(
            "resume",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--verification",
            self.v5,
            "--ledger",
            str(self.ledger),
        )
        state = json.loads(out)
        self.assertEqual(
            (True, 1, [self.iv], [self.op2], 0, "verify clean", [], [self.iv], 5),
            (
                written.startswith(before.split("\n\n## A prose")[0]),
                record["iteration"],
                record["demoted"],
                record["target_subset"],
                status,
                state["phase"],
                state["open_target_ivs"],
                state["open_below_floor_ivs"],
                state["spent_rounds"],
            ),
        )

    def test_a_demotion_names_only_an_iv_its_row_newly_named(self) -> None:
        source = self.helper.fixture.SOURCE
        before = self.ledger.read_bytes()
        self.assertEqual(
            (
                1,
                [
                    "round close blocked: observation-correction: a demotion removes only IVs this observation newly named as targets"
                ],
                before,
            ),
            (
                lambda r: (
                    r[0],
                    r[2].strip().splitlines()[-1:],
                    self.ledger.read_bytes(),
                )
            )(self.observe("--demote", f"{source}#OP-02")),
        )


class RestoreHeldTargetIVTests(unittest.TestCase):
    """`correct-observation --restore` puts back a held target IV a row omitted.

    16.12.68 admitted an O(1) omitting an at-floor IV of a GLOBAL_GATE-blocked
    report; once the act holds that IV as target work, `resume` refuses the
    committed row and names this route (pragmatic v165 CR-02).
    """

    def setUp(self) -> None:
        self.chain = chain = gate.Chain(self)
        # O(0) retained as `observe` retains it, so a correction can bind it.
        refs = sorted(map(identity, chain.ops))
        snapshot = chain.root / close.EVIDENCE_ROOT / "round-0"
        (snapshot / f"{chain.ledger.stem}-open-refs-0.json").write_text(
            close.canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": 0,
                    "delivery_round": 0,
                    "digest": close.open_set_digest(refs),
                    "cardinality": len(refs),
                    "refs": refs,
                }
            )
        )
        chain.commit()

    def stop(self, severity: str) -> str:
        """The blocked round, its act, and an O(1) that omits the IV, committed."""
        self.chain.dix({"IV-01": severity})
        act = self.chain.act("1200", 1)
        # Written as 16.12.68 admitted it, before the act held the IV.
        with patch.object(close, "_validate_observation_targets"):
            self.chain.observe(act, targets=self.chain.ops[:-1])
        self.chain.commit()
        return act

    def evidence(self) -> dict[str, bytes]:
        return {
            path.relative_to(self.chain.root).as_posix(): path.read_bytes()
            for path in sorted((self.chain.root / close.EVIDENCE_ROOT).rglob("*"))
            if path.is_file()
        }

    def correct(self, act: str, *restore: str) -> tuple[int, str, str]:
        return gate.cli(
            close,
            f"correct-observation --guide {gate.GUIDE} --verification {gate.VERIFY1}",
            *("--root", self.chain.root, "--ledger", self.chain.ledger),
            *("--iter", 1, "--reason", "O(1) omitted the held target IV"),
            *("--global-gate-resumption", act),
            *[part for ref in restore for part in ("--restore", ref)],
        )

    def test_the_committed_shape_is_restored_and_resumes_verify_dirty(self) -> None:
        act = self.stop("medium")
        chain, iv = self.chain, f"{gate.VERIFY1}#IV-01"
        ledger, evidence = chain.ledger.read_bytes(), self.evidence()
        code, out, err = gate.cli(
            close,
            f"resume --guide {gate.GUIDE} --verification {gate.VERIFY1}",
            *("--root", chain.root, "--ledger", chain.ledger),
            *("--global-gate-resumption", act),
        )
        route = (
            close.NEXT_CORRECT_OBSERVATION.replace("<n>", "1")
            + f" --global-gate-resumption {act} --restore {identity(iv)}"
        )
        required = sorted(map(identity, [*chain.ops[:-1], iv]))
        self.assertEqual(
            (
                1,
                "",
                "round close blocked: ledger target subset must retain every "
                f"still-open target ref; required {required}; a committed row is "
                "corrected by correct-observation (--restore puts back an omitted "
                "held target IV), and observe refuses any other such row before it "
                f"writes it; {next_step(route)}\n",
            ),
            (code, out, err),
        )
        code, out, err = self.correct(act, iv)
        self.assertEqual((0, ""), (code, err))
        record = json.loads(out)["correction"]
        self.assertEqual(
            ([identity(iv)], sorted([*required])),
            (record["restored"], record["target_subset"]),
        )
        self.assertEqual(
            (True, evidence),
            (chain.ledger.read_bytes().startswith(ledger), self.evidence()),
        )
        chain.commit()
        machine, state = chain.resume(act)
        self.assertEqual(
            ("verify dirty", None, [identity(iv)], 1, 2),
            (
                state["phase"],
                state["stop_reason"],
                state["open_target_ivs"],
                state["spent_rounds"],
                state["next_attempt"],
            ),
        )
        self.assertEqual(
            (
                1,
                "round close blocked: observation-correction: a correction already exists\n",
            ),
            self.correct(act, iv)[::2],
        )

    def test_an_op_or_a_below_floor_iv_is_never_restored(self) -> None:
        act = self.stop("low")
        chain, iv = self.chain, f"{gate.VERIFY1}#IV-01"
        ledger = chain.ledger.read_bytes()
        code, _, err = self.correct(act, chain.ops[-1])
        self.assertEqual(
            (
                1,
                "round close blocked: observation-correction: only a held target IV "
                f"is restored: {identity(chain.ops[-1])}; "
                + next_step(close.NEXT_CORRECT_OBSERVATION + " --restore <IV ref>")
                + "\n",
            ),
            (code, err),
        )
        code, _, err = self.correct(act, iv)
        self.assertEqual(
            (
                1,
                "round close blocked: observation-correction: correct-observation "
                f"--restore names only a held target IV; not held: {identity(iv)}; "
                f"{next_step(close.NEXT_RESUME)}\n",
            ),
            (code, err),
        )
        self.assertEqual(ledger, chain.ledger.read_bytes())


if __name__ == "__main__":
    unittest.main()
