"""Attempt-context identity cells: one repair attempt, two waves, one context at two paths.

`docs/audits/pragmatic-review-report-v163.md#CR-01` (abdiag, 16.12.62). One
repair attempt ran wave 1 with `--attempt-context rp.json` and its later wave
with `--attempt-context rp3.json`, a fresh `repair-preflight` result at the later
head and byte-identical to the first. `prepare` admitted both, the final close
passed, and `round_close.py report-kit` refused: "run directories name different
attempt contexts". The final close's attempt readers matched the earlier wave by
the same path equality, so they silently left it out. An attempt context is its
content: every point now reads one digest, and a context whose content differs
still refuses, naming each path with its digest. The fixture is reached through
`tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import hashlib
import json
import unittest

from tests import test_admission_parity_e2e as cells
from tests import test_delivery_flow_e2e as base
from tools.round_evidence import canonical_json
from tools.refusal_route import next_step
from tools import report_kit


class AttemptContextIdentityCell(cells.AdmissionParityFixture):
    """Both cards dirty; one repair attempt holds both, one wave each."""

    def exercise_two_paths(self, path: str) -> None:
        first_implementation, verification, _collections, observed, _resumed = (
            self.first_chain_round(
                path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "partial"}
            )
        )
        assert observed is not None
        contexts = []
        run_ids = (f"{path}-repair-wave-1", f"{path}-repair-wave-2")
        for wave, (run_id, card) in enumerate(
            zip(run_ids, ("IMPL-1", "IMPL-2"), strict=True), 1
        ):
            # A fresh `repair-preflight` at this wave's head, written as its stdout.
            oracle = self.oracle(self.guide, verification, "IMPL-1,IMPL-2")
            self.assertEqual(0, oracle.returncode, oracle.stderr)
            context = self.directory / f"{path}-rp{wave}.json"
            context.write_text(oracle.stdout, encoding="utf-8")
            contexts.append(context)
            prepared = self.dispatch(
                run_id,
                self.guide,
                {"feedback": verification, "kind": "repair", "cycle": 1},
                "--cards",
                card,
                "--verification",
                verification,
                "--attempt-context",
                str(context),
                wave=str(wave),
            )
            self.assertEqual(0, prepared.returncode, prepared.stderr)
            self.writer_commits(run_id, suffix="-repair")
            closed = self.close_round(path, run_id, wave, final=wave == 2)
            self.assertEqual("ok", closed["status"])
        handover = (
            self.records / run_ids[1] / "close-round" / "handover.md"
        ).read_text(encoding="utf-8")
        self.retain_final_writer_captures(run_ids[1])
        implementation = self.stub_implementation_report(
            path,
            run_ids,
            cards=("IMPL-1", "IMPL-2"),
            wave_status=(
                "wave 1: blocked — the fixture closes this wave before final "
                "integration; wave 2: 0 (marker present, log 13B)"
            ),
            report=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-impl-report-20261130-1200.md",
            ),
            delivery_round="2 of 2",
            summary={
                "Invocation mode": "same-guide selective repair",
                "Verification feedback": f"`{verification}`",
                "Previous verification-chain head": f"`{verification}`",
                "Newest prior implementation evidence": f"`{first_implementation}`",
            },
        )
        # `stub_implementation_report` ran report-kit over both run directories.
        brief = self.records / f"{path}-{run_ids[-1]}-report-kit" / "signer-brief.md"
        card_section = (
            brief.read_text(encoding="utf-8")
            .split("## Card IDs\n\n", 1)[1]
            .split("\n\n", 1)[0]
        )
        # The verifier reads the context the final close handed over, by content.
        launched = self.launch_verify(
            path,
            implementation,
            collections=tuple(self.records / run / "collect.json" for run in run_ids),
            cards=("IMPL-1", "IMPL-2"),
            wave=2,
            suffix="-repair",
            verification=verification,
            attempt_context=contexts[1],
        )
        # A context whose content differs is another context: refused, both named.
        other = self.directory / f"{path}-rp-other.json"
        other.write_text(
            canonical_json(
                {**json.loads(contexts[1].read_text("utf-8")), "attempted_cards": []}
            ),
            encoding="utf-8",
        )
        launch = self.records / run_ids[1] / "launch-input.json"
        declared = json.loads(launch.read_text(encoding="utf-8"))
        launch.write_text(
            json.dumps({**declared, "attempt_context": str(other)}), encoding="utf-8"
        )
        refused = self.tool(
            "round_close.py",
            "report-kit",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            *(
                part
                for run_id in run_ids
                for part in (
                    "--run-dir",
                    str(self.records / run_id),
                    "--collection",
                    str(self.records / run_id / "collect.json"),
                )
            ),
            "--output-dir",
            str(self.records / f"{path}-refused-kit"),
            "--runtime",
            "claude-code",
            "--catalogue",
            str(self.claude_catalogue),
        )
        digests = [
            hashlib.sha256(context.read_bytes()).hexdigest()
            for context in (contexts[0], other)
        ]
        self.assertEqual(
            (
                True,
                True,
                ("ok", "launch-verify"),
                [f"{self.guide}#IMPL-1", f"{self.guide}#IMPL-2"],
                1,
                "report-kit: run directories name attempt contexts with different "
                "content; prepare every wave of one attempt from one repair-preflight "
                "result: "
                + ", ".join(
                    sorted(
                        f"{context.resolve()} (sha256 {digest})"
                        for context, digest in zip(
                            (contexts[0], other), digests, strict=True
                        )
                    )
                )
                + "; "
                + next_step(report_kit.REPAIR_PREFLIGHT_COMMAND),
            ),
            (
                contexts[0].read_bytes() == contexts[1].read_bytes()
                and contexts[0] != contexts[1],
                str(self.records / run_ids[0] / "collect.json") in handover,
                (launched["status"], launched["command"]),
                [line[3:-1] for line in card_section.splitlines()],
                refused.returncode,
                refused.stderr.strip()
                .splitlines()[-1]
                .removeprefix("round close blocked: "),
            ),
        )


class LegacyAttemptContextIdentityTests(AttemptContextIdentityCell):
    def test_one_attempt_context_at_two_paths_is_one_context(self) -> None:
        self.exercise_two_paths("legacy_attempt_context")


class NewAttemptContextIdentityTests(AttemptContextIdentityCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_one_attempt_context_at_two_paths_is_one_context(self) -> None:
        self.exercise_two_paths("new_attempt_context")


if __name__ == "__main__":
    unittest.main()
