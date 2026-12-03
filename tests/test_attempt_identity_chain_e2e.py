"""Attempt-context identity cells through the owner's terminal attestation."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from tests import test_admission_parity_e2e as cells
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tools import attempt_identity, inner_redispatch, report_kit
from tools.refusal_route import next_step
from tools.worker_terminal_record import canonical_json

OP_01 = identity("docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01")
CARD_IDS = ("IMPL-1", "IMPL-2")


class AttemptIdentityChainCell(cells.AdmissionParityFixture):
    """One dirty first pass, one two-wave repair, and its closing outcome."""

    def refuse_other_context(
        self, path: str, verification: str, first_context: Path, other_context: Path
    ) -> None:
        original_root, original_records, original_directory = (
            self.root,
            self.records,
            self.directory,
        )
        negative_directory = self.temporary_root / f"{path}-negative"
        negative_directory.mkdir()
        negative_root = negative_directory / "repository"
        subprocess.run(
            ["git", "clone", "--shared", "--quiet", str(self.root), str(negative_root)],
            env=base.child_environment(None),
            check=True,
            capture_output=True,
            text=True,
        )
        base.git(negative_root, "config", "user.email", "fixture@example.com")
        base.git(negative_root, "config", "user.name", "Fixture")
        self.root = negative_root
        self.directory = negative_directory
        self.records = negative_directory / "records"
        self.records.mkdir()
        try:
            run_ids = (f"{path}-negative-wave-1", f"{path}-negative-wave-2")
            self.prepare(
                path,
                run_ids[0],
                wave=1,
                cards=CARD_IDS[0],
                verification=verification,
                attempt_context=first_context,
            )
            self.writer_commits(run_ids[0], suffix="-repair")
            self.assertEqual("ok", self.close_round(path, run_ids[0], 1)["status"])
            self.prepare(
                path,
                run_ids[1],
                wave=2,
                cards=CARD_IDS[1],
                verification=verification,
                attempt_context=first_context,
            )
            # `prepare` re-derives the admission, so a context of other content is
            # named the way the dispatch records it: in the wave's launch input.
            launch = self.records / run_ids[1] / "launch-input.json"
            launch.write_text(
                json.dumps(
                    {
                        **json.loads(launch.read_text(encoding="utf-8")),
                        "attempt_context": str(other_context),
                    }
                ),
                encoding="utf-8",
            )
            refused = self.tool(
                "round_close.py",
                "report-kit",
                "--root",
                str(self.root),
                "--guide",
                self.guide,
                "--run-dir",
                str(self.records / run_ids[0]),
                "--run-dir",
                str(self.records / run_ids[1]),
                "--collection",
                str(self.records / run_ids[0] / "collect.json"),
                "--collection",
                str(self.records / run_ids[1] / "collect.json"),
                "--output-dir",
                str(self.records / f"{path}-negative-report-kit"),
                "--runtime",
                "claude-code",
                "--catalogue",
                str(self.claude_catalogue),
            )
            digests = [
                attempt_identity.attempt_context_digest(context)
                for context in (first_context, other_context)
            ]
            self.assertNotEqual(digests[0], digests[1])
            expected_refusal = (
                "report-kit: run directories name attempt contexts with different content; "
                "prepare every wave of one attempt from one repair-preflight result: "
                + ", ".join(
                    sorted(
                        f"{context.resolve()} (sha256 {digest})"
                        for context, digest in zip(
                            (first_context, other_context), digests, strict=True
                        )
                    )
                )
                # Integration repair (wave 5): report-kit's IMPL-17 tail.
                + f"; {next_step(report_kit.REPAIR_PREFLIGHT_COMMAND)}"
            )
            self.assertEqual(1, refused.returncode)
            self.assertEqual(
                expected_refusal, self.reason(refused, "round close blocked: ")
            )
        finally:
            self.root, self.records, self.directory = (
                original_root,
                original_records,
                original_directory,
            )

    def exercise_attempt(self, path: str) -> tuple[Path, Path]:
        first_implementation, verification, _initial_collections, observed, resumed = (
            self.first_chain_round(
                path, card_outcomes=dict.fromkeys(CARD_IDS, "partial")
            )
        )
        self.assertIsNotNone(observed)
        self.assertIsNotNone(resumed)
        assert observed is not None
        assert resumed is not None
        self.assertEqual("verify dirty", resumed["phase"])
        self.assertTrue(resumed["dirty"])

        preflight = self.oracle(self.guide, verification, ",".join(CARD_IDS))
        self.assertEqual(0, preflight.returncode, preflight.stderr)
        first_context = self.directory / f"{path}-repair-context.json"
        second_context = self.directory / f"{path}-repair-context-copy.json"
        first_context.write_text(preflight.stdout, encoding="utf-8")
        second_context.write_bytes(first_context.read_bytes())
        self.assertNotEqual(first_context.resolve(), second_context.resolve())
        self.assertEqual(first_context.read_bytes(), second_context.read_bytes())

        other_context = self.directory / f"{path}-other-content-context.json"
        other_context.write_text(
            canonical_json({**json.loads(preflight.stdout), "attempted_cards": []}),
            encoding="utf-8",
        )
        self.refuse_other_context(path, verification, first_context, other_context)

        run_ids = (f"{path}-repair-wave-1", f"{path}-repair-wave-2")
        self.prepare(
            path,
            run_ids[0],
            wave=1,
            cards=CARD_IDS[0],
            verification=verification,
            attempt_context=first_context,
        )
        self.writer_commits(run_ids[0], suffix="-repair")
        self.assertEqual("ok", self.close_round(path, run_ids[0], 1)["status"])
        self.prepare(
            path,
            run_ids[1],
            wave=2,
            cards=CARD_IDS[1],
            verification=verification,
            attempt_context=second_context,
        )
        self.writer_commits(run_ids[1], suffix="-repair")
        closed = self.close_round(path, run_ids[1], 2, final=True)
        self.assertEqual("ok", closed["status"])
        handover = (
            self.records / run_ids[1] / "close-round" / "handover.md"
        ).read_text(encoding="utf-8")
        self.assertIn(str(self.records / run_ids[0] / "collect.json"), handover)
        self.retain_final_writer_captures(run_ids[1])

        launches = [
            json.loads((self.records / run_id / "launch-input.json").read_text())
            for run_id in run_ids
        ]
        self.assertEqual(
            [str(first_context.resolve()), str(second_context.resolve())],
            [launch["attempt_context"] for launch in launches],
        )
        self.assertEqual(
            attempt_identity.attempt_context_digest(first_context),
            attempt_identity.attempt_context_digest(second_context),
        )
        repair_rows = [
            row
            for row in inner_redispatch._rows(
                (self.root / self.ledger).read_text(encoding="utf-8")
            )
            if row[7] in run_ids
        ]
        self.assertEqual(2, len(repair_rows))
        self.assertEqual({"1"}, {row[3] for row in repair_rows})
        self.assertEqual({"repair"}, {row[4] for row in repair_rows})
        self.assertEqual({"1", "2"}, {row[5] for row in repair_rows})

        repair_collections = tuple(
            self.records / run_id / "collect.json" for run_id in run_ids
        )
        implementation = self.stub_implementation_report(
            path,
            run_ids,
            cards=CARD_IDS,
            wave_status=(
                "wave 1: blocked — the fixture closes this wave before final "
                "integration; wave 2: 0 (marker present, log 13B)"
            ),
            report=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-impl-report-20261203-1300.md",
            ),
            delivery_round="2 of 2",
            summary={
                "Invocation mode": "same-guide selective repair",
                "Verification feedback": f"`{verification}`",
                "Previous verification-chain head": f"`{verification}`",
                "Newest prior implementation evidence": f"`{first_implementation}`",
            },
        )
        brief = self.records / f"{path}-{run_ids[-1]}-report-kit" / "signer-brief.md"
        card_section = (
            brief.read_text(encoding="utf-8")
            .split("## Card IDs\n\n", 1)[1]
            .split("\n\n", 1)[0]
        )
        self.assertEqual(
            [f"{self.guide}#{card}" for card in CARD_IDS],
            [line[3:-1] for line in card_section.splitlines()],
        )

        verified = self.launch_verify(
            path,
            implementation,
            collections=repair_collections,
            cards=CARD_IDS,
            wave=2,
            suffix="-repair",
            verification=verification,
            attempt_context=second_context,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        repair_verification = self._verification_report(
            implementation,
            card_outcomes=dict.fromkeys(CARD_IDS, "verified"),
            path=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-verify-report-20261203-1310.md",
            ),
            log_path=path,
            guide=self.guide,
            delivery_round="2 of 2",
            previous_verification=verification,
        )
        second_observation = chain.LayoutNewChainTests.observe_round(
            self,
            path,
            self.guide,
            2,
            observed["snapshot"],
            delivery_round=2,
        )
        resumed_repair = self.resume(path, repair_verification)
        self.assertEqual(
            ("verify clean", [], []),
            (
                resumed_repair["phase"],
                resumed_repair["dirty"],
                resumed_repair["open_target_ivs"],
            ),
        )

        final_verifier_collection = (
            self.records / f"verify-{path}-repair" / "collect-final.json"
        )
        outcome_launch = self.launch_outcome(
            path,
            repair_verification,
            collections=(*repair_collections, final_verifier_collection),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"),
            (outcome_launch["status"], outcome_launch["command"]),
        )
        completed = self.finish_closing_outcome(
            path,
            repair_verification,
            repair_collections,
            second_observation,
            iteration=3,
            delivery_round=2,
        )
        self.assertIs(completed.get("cycle_complete"), True)

        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(
            list(chain.THROUGH_TERMINAL), chain.logged_chain_steps(records)
        )
        return first_context, second_context


class LegacyAttemptIdentityChainTests(AttemptIdentityChainCell):
    def test_attempt_context(self) -> None:
        cell = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("legacy", "attempt-context")
        )
        self.assertEqual((OP_01,), cell.provenance)
        self.exercise_attempt("legacy_attempt_identity_chain")


if __name__ == "__main__":
    import unittest

    unittest.main()
