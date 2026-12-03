"""Admission parity cells for an operator continuation of a spent repair attempt.

`docs/audits/pragmatic-review-report-v162.md#CR-01`, instance 8 (abdiag, 16.12.61).
A repair attempt reserved its one cycle (`repair | 1`), a toolkit refusal voided
its writer's work, and the consumer reset to the reservation commit. `prepare`
refused cycle 2 at the spent cap, and `amend` refused every grant for a repair
attempt ("operator recovery extends only a pending initial attempt"), although
`admit` already applied a grant keyed by any (guide, feedback) pair. The cell
drives the consumer's route: the grant from the operator's Claude Code message,
its commit through the dispatcher, `prepare` of repair cycle 2 with
`--decisions`, and the round through verification, `observe` and `resume`. The
refusals the initial route keeps stay refusals here.

The fixture is reached through `tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

from tests import test_admission_parity_e2e as cells
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tools.refusal_route import next_step

SESSION = "claude-operator-session"
QUOTE = "Tak, od zapisanego patcha (Recommended)"


class RepairContinuationCell(cells.AdmissionParityFixture):
    """A repair attempt whose only cycle was reserved, then voided by a toolkit refusal."""

    def amend(self, verification: str) -> subprocess.CompletedProcess[str]:
        """`inner_redispatch.py --amend-request` from this session's typed message."""
        transcript = self.directory / f"{SESSION}.jsonl"
        typed = {
            "type": "user",
            "userType": "external",
            "isSidechain": False,
            "sessionId": SESSION,
            "origin": {"kind": "human"},
            "promptSource": "typed",
        }
        transcript.write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in (
                    {
                        **typed,
                        "uuid": "notification-1",
                        "origin": {"kind": "task-notification"},
                        "message": {
                            "role": "user",
                            "content": "<task-notification>done</task-notification>",
                        },
                    },
                    {
                        "type": "assistant",
                        "sessionId": SESSION,
                        "uuid": "question-1",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "One more repair?"}],
                        },
                    },
                    {
                        **typed,
                        "uuid": "approval-1",
                        "message": {"role": "user", "content": QUOTE},
                    },
                )
            ),
            encoding="utf-8",
        )
        request = self.directory / "amend-request.json"
        request.write_text(
            json.dumps(
                {
                    "record": self.ledger,
                    "feedback": verification,
                    "additional": 1,
                    "report": "none",
                    "native": str(transcript),
                    "message": "approval-1",
                }
            ),
            encoding="utf-8",
        )
        return subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "tools" / "inner_redispatch.py"),
                "--root",
                str(self.root),
                "--guide",
                self.guide,
                "--amend-request",
                str(request),
            ],
            cwd=self.root,
            env={**base.child_environment(None), "CLAUDE_CODE_SESSION_ID": SESSION},
            capture_output=True,
            text=True,
            check=False,
        )

    def exercise_repair_continuation(self, path: str) -> None:
        implementation, verification, _collections, observed, _resumed = (
            self.first_chain_round(
                path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"}
            )
        )
        assert observed is not None
        repair = ("--cards", "IMPL-1", "--verification", verification)
        first = self.dispatch(
            f"{path}-repair-1",
            self.guide,
            {"feedback": verification, "kind": "repair", "cycle": 1},
            *repair,
        )
        self.assertEqual(0, first.returncode, first.stderr)
        # The writer's commit landed and the toolkit refused the round's close;
        # the consumer reset to the wave base, its reservation commit.
        wave_base = base.git(self.root, "rev-parse", "HEAD")
        base._write(self.root / "src" / "voided.py", "VALUE = 'voided writer'\n")
        base.git(self.root, "add", "--", "src/voided.py")
        base.git(self.root, "commit", "--quiet", "--message", "voided writer")
        base.git(self.root, "reset", "--quiet", "--hard", wave_base)
        capped = self.dispatch(
            f"{path}-repair-2-capped",
            self.guide,
            {"feedback": verification, "kind": "repair", "cycle": 2},
            *repair,
        )
        granted = self.amend(verification)
        self.assertEqual(0, granted.returncode, granted.stderr)
        grant = json.loads(granted.stdout)
        # The consumer's commit of the staged grant, through the dispatcher.
        message = self.directory / "grant-message.txt"
        message.write_text(
            "docs: operator grant of one repair cycle\n", encoding="utf-8"
        )
        committed = subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--root",
                str(self.root),
                "--path",
                self.ledger,
                "--execute",
                "--then-commit",
                "--message-file",
                str(message),
                "--capture-base",
                base.git(self.root, "rev-parse", "HEAD"),
                "--capture-output",
                str(self.directory / "grant-capture.json"),
                "--capture-owner",
                "orchestrator:budget-amendment",
            ],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, committed.returncode, committed.stderr or committed.stdout)
        plan = json.loads(
            next(line for line in committed.stdout.splitlines() if line[:1] == "{")
        )
        changed = base.git(self.root, "show", "--name-only", "--format=", "HEAD")
        decisions = self.directory / "decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "IMPL-1": [
                        "Operator approval quoted in the ledger grant: start from the "
                        "saved code-only patch of the voided repair writer, then "
                        "finish the card."
                    ]
                }
            ),
            encoding="utf-8",
        )
        run_id = f"{path}-repair-2"
        second = self.dispatch(
            run_id,
            self.guide,
            {"feedback": verification, "kind": "repair", "cycle": 2},
            *repair,
            "--decisions",
            str(decisions),
        )
        self.assertEqual(0, second.returncode, second.stderr)
        # The grant is single-use, and the repaired batch has no free planned dispatch.
        reused = self.amend(verification)
        planned = self.dispatch(
            f"{path}-planned-after-repair",
            self.guide,
            {"feedback": verification, "kind": "planned", "cycle": 0},
            *repair,
        )
        self.writer_commits(run_id, suffix="-repair")
        closed = self.close_round(path, run_id, 1, final=True)
        self.retain_final_writer_captures(run_id)
        implementation_two = self.stub_implementation_report(
            path,
            (run_id,),
            cards=("IMPL-1",),
            wave_status=(
                "wave 1: 0 (marker present, log 13B); wave 2: blocked — the fixture "
                "repair selects only this card's wave"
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
                "Newest prior implementation evidence": f"`{implementation}`",
            },
        )
        self.launch_verify(
            path,
            implementation_two,
            collections=(self.records / run_id / "collect.json",),
            cards=("IMPL-1",),
            wave=1,
            suffix="-repair",
        )
        verification_two = self._verification_report(
            implementation_two,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "not checked"},
            path=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-verify-report-20261130-1210.md",
            ),
            log_path=path,
            delivery_round="2 of 2",
            previous_verification=verification,
        )
        # Its verification ends the grant.
        verified = self.amend(verification)
        chain.LayoutNewChainTests.observe_round(
            self, path, self.guide, 2, observed["snapshot"]
        )
        resumed = self.resume(path, verification_two)
        self.assertEqual(
            (
                (
                    2,
                    "INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent; extra "
                    "launch denied. Formal-verifier readiness is not established by "
                    "this launch input. Next: existing draft report preflight and "
                    "before-verifier readiness; only a passing result admits formal "
                    "impl-verify",
                ),
                (2, False),
                ([self.ledger], self.ledger),
                (
                    2,
                    "INNER_REDISPATCH: operator authorization was already used; "
                    + next_step(chain.inner_redispatch.AMEND_COMMAND),
                ),
                (
                    2,
                    "INNER_REDISPATCH: repeated planned work must be an explicit "
                    f"repair cycle: {run_id} already dispatched wave 1 as repair | 2; "
                    "the next is repair | 3; "
                    + next_step(
                        chain.inner_redispatch.prepare_command(
                            "<request with kind repair and cycle 3>"
                        )
                    ),
                ),
                "ok",
                (
                    2,
                    "resume: supplied verification has a committed successor: "
                    f"{verification_two}; "
                    + next_step(
                        base.round_close.NEXT_RESUME.replace(
                            "<verification report>", verification_two
                        )
                    ),
                ),
                "verify clean",
                [],
            ),
            (
                (capped.returncode, self.reason(capped, "wave driver: ")),
                (grant["effective_limit"], grant["reserved"]),
                ([entry["path"] for entry in plan["paths"]], changed),
                (reused.returncode, reused.stderr.strip()),
                (planned.returncode, self.reason(planned, "wave driver: ")),
                closed["status"],
                (verified.returncode, verified.stderr.strip()),
                resumed["phase"],
                resumed["dirty"],
            ),
        )


class LegacyRepairContinuationTests(RepairContinuationCell):
    def test_a_spent_repair_attempt_continues_under_the_operators_grant(
        self,
    ) -> None:
        self.exercise_repair_continuation("legacy_repair_continuation")


class NewRepairContinuationTests(RepairContinuationCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_spent_repair_attempt_continues_under_the_operators_grant(
        self,
    ) -> None:
        self.exercise_repair_continuation("new_repair_continuation")


if __name__ == "__main__":
    unittest.main()
