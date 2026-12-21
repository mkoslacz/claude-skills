"""Integrity checks for delegated executor outcomes and generated stage routes."""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests.claude_model_fixture import evidence as model_evidence
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import delegated_routing, evidence_retention, tier_honouring, workflow_codex


ROOT = Path(__file__).resolve().parents[1]
EXECUTED_BY = "Executed-by: codex gpt-6.2-sol low (delegated)"
# Run c30-g423-w2's report shape: the brief's status block, then readings and
# deviations whose lines its cards lead, plus one undeclared card's note.
READINGS_AFTER_STATUSES = (
    "Agent 2 — Workstream B: the delivery readers — **complete**\n"
    "\n"
    "Base: `1081a0d7d326dbe9ef3cc676deedfd58c4f67958`\n"
    "Commit: not committed — orchestrator integrates\n"
    "\n"
    "- **IMPL-8: OK** — DoD 11/14; 15 new tests.\n"
    "- **IMPL-9: {status}** — DoD 12/15; 9 new tests.\n"
    "\n"
    "### Readings and size pins\n"
    "\n"
    "- IMPL-8: `writer-check ran: family fixture, 1 of 1 run(s) exited 0`\n"
    "- IMPL-9: `writer-check ran: family fixture, 1 of 1 run(s) exited 0`\n"
    "\n"
    "### Deviations\n"
    "\n"
    "- IMPL-9: the positive control omits the warning emoji.\n"
    "- IMPL-3: owned by another workstream and not touched."
)


def _completed_spec(root: Path, final: str) -> dict[str, object]:
    prefix = root / "codex-A"
    data = (
        "CODEX-EXIT=0\n"
        "CODEX-MODEL=gpt-6.2-sol\n"
        "CODEX-EFFORT=low\n"
        "CODEX-SANDBOX=workspace-write\n"
        f"CODEX-USAGE={json.dumps({'type': 'turn.completed', 'usage': {}})}\n"
        'CODEX-DELIVERY=["delivered.txt"]\n'
        "WRAPPER-EXIT=0\n"
        f"CODEX-FINAL-BEGIN\n{final}\nCODEX-FINAL-END\n"
    ).encode()
    Path(str(prefix) + ".out").write_bytes(data)
    Path(str(prefix) + ".done").write_text(hashlib.sha256(data).hexdigest() + "\n")
    return {
        "prefix": str(prefix),
        "cards": ["IMPL-8"],
        "model": "gpt-6.2-sol",
        "effort": "low",
        "worktree": str(root / "worktree"),
    }


class ExecutorOutcomeTests(unittest.TestCase):
    def test_completed_reports_failed_cards_and_blocked_terminal_state(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec = _completed_spec(
                root, "IMPL-8: FAILED\r\nTerminal state: blocked\u2028"
            )
            receipt = workflow_codex.completed(spec)
        self.assertEqual(receipt["failed_cards"], ["IMPL-8"])
        self.assertEqual(receipt["terminal_state"], "blocked")

    def test_completed_reads_bold_and_space_padded_status_lines(self):
        for final, failed, state in (
            (
                "**IMPL-8: FAILED**  \nTerminal state: complete  ",
                ["IMPL-8"],
                "complete",
            ),
            ("**IMPL-8: OK**  \n**Terminal state: blocked**  ", [], "blocked"),
            # The list-and-summary form a Codex executor wrote in the 16.3.0 wave.
            (
                "- **IMPL-8: OK** — parses both leads  \n**Terminal state:** complete  ",
                [],
                "complete",
            ),
            (
                "- **IMPL-8: FAILED** — the suite still fails\nTerminal state: complete",
                ["IMPL-8"],
                "complete",
            ),
        ):
            with self.subTest(final=final), tempfile.TemporaryDirectory() as directory:
                receipt = workflow_codex.completed(
                    _completed_spec(Path(directory), final)
                )
                self.assertEqual(
                    (receipt["failed_cards"], receipt["terminal_state"]),
                    (failed, state),
                )

    def test_completed_reads_dash_statuses_and_the_header_terminal_state(self):
        for final, failed, state in (
            # Workstream A of the 16.3.0 extended wave: an em dash after the card.
            (
                "- **IMPL-8 — OK.** Root cause/fix: x\nTerminal state: complete",
                [],
                "complete",
            ),
            (
                "IMPL-8 – FAILED, see checks\nTerminal state: complete",
                ["IMPL-8"],
                "complete",
            ),
            ("IMPL-8 - OK\nTerminal state: blocked", [], "blocked"),
            # Workstream B: the brief's report header, no `Terminal state:` line.
            ("Agent 2 — Workstream B: **complete**\n**IMPL-8: OK**", [], "complete"),
            ("# Agent 1 — Workstream A — blocked\nIMPL-8: OK", [], "blocked"),
            # An explicit terminal state wins over the header.
            (
                "Agent 2 — Workstream B: complete\nIMPL-8: OK\nTerminal state: blocked",
                [],
                "blocked",
            ),
        ):
            with self.subTest(final=final), tempfile.TemporaryDirectory() as directory:
                receipt = workflow_codex.completed(
                    _completed_spec(Path(directory), final)
                )
                self.assertEqual(
                    (receipt["failed_cards"], receipt["terminal_state"]),
                    (failed, state),
                )

    def test_completed_reads_heading_period_and_repeated_status_forms(self):
        # The three forms the 16.4.0 wave-1 executors wrote (runs dlg-w1, dlg-w1b).
        for final, failed, state in (
            ("### IMPL-8: OK\nTerminal state: complete", [], "complete"),
            ("**Agent 1 — Workstream A: complete.**\nIMPL-8: OK", [], "complete"),
            (
                "IMPL-8: FAILED. the suite still fails\n\nIMPL-8: FAILED\n"
                "Terminal state: complete",
                ["IMPL-8"],
                "complete",
            ),
        ):
            with self.subTest(final=final), tempfile.TemporaryDirectory() as directory:
                receipt = workflow_codex.completed(
                    _completed_spec(Path(directory), final)
                )
                self.assertEqual(
                    (receipt["failed_cards"], receipt["terminal_state"]),
                    (failed, state),
                )

    def test_completed_still_refuses_decorated_forms_that_are_ambiguous(self):
        for final, expected in (
            ("### IMPL-8: MAYBE\nTerminal state: complete", "malformed card status"),
            ("### Notes\nTerminal state: complete", "missing card status IMPL-8"),
            (
                "IMPL-8: OK\n### IMPL-8: FAILED\nTerminal state: complete",
                "duplicate card status IMPL-8",
            ),
            (
                "Agent 1 — Workstream A: complete.\n"
                "Agent 1 — Workstream A: blocked.\nIMPL-8: OK",
                "duplicate terminal state",
            ),
        ):
            with self.subTest(final=final), tempfile.TemporaryDirectory() as directory:
                spec = _completed_spec(Path(directory), final)
                with self.assertRaisesRegex(ValueError, expected):
                    workflow_codex.completed(spec)

    def test_completed_refuses_missing_duplicate_and_unknown_statuses(self):
        cases = (
            ("Terminal state: complete", "missing card status IMPL-8"),
            ("IMPL-8 — MAYBE\nTerminal state: complete", "malformed card status"),
            (
                "Agent 2 — Workstream B: complete\nAgent 2 — Workstream B: blocked\nIMPL-8: OK",
                "duplicate terminal state",
            ),
            (
                "IMPL-8: OK\nIMPL-8: FAILED\nTerminal state: complete",
                "duplicate card status IMPL-8",
            ),
            ("IMPL-9: FAILED\nTerminal state: complete", "unknown card status IMPL-9"),
            ("IMPL-8: MAYBE\nTerminal state: complete", "malformed card status"),
            ("IMPL-8: OK\nTerminal state: unknown", "malformed terminal state"),
            (
                "IMPL-8: OK\nTerminal state: complete\nTerminal state: blocked",
                "duplicate terminal state",
            ),
            ("IMPL-8: OK", "missing terminal state"),
        )
        for final, expected in cases:
            with self.subTest(final=final), tempfile.TemporaryDirectory() as directory:
                spec = _completed_spec(Path(directory), final)
                with self.assertRaisesRegex(ValueError, expected):
                    workflow_codex.completed(spec)

    def test_completed_reads_each_card_at_its_status_position(self):
        for status, failed in (("OK", []), ("FAILED", ["IMPL-9"])):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as root:
                spec = _completed_spec(
                    Path(root), READINGS_AFTER_STATUSES.format(status=status)
                )
                spec["cards"] = ["IMPL-8", "IMPL-9"]
                receipt = workflow_codex.completed(spec)
                self.assertEqual(
                    (
                        receipt["card_statuses"],
                        receipt["failed_cards"],
                        receipt["terminal_state"],
                    ),
                    ({"IMPL-8": "OK", "IMPL-9": status}, failed, "complete"),
                )

    def test_completed_keeps_refusing_the_status_position_and_conflicts(self):
        for final, expected in (
            # A status position that is not OK or FAILED refuses, even when a
            # later line names a status word.
            (
                "IMPL-8: ok\n- IMPL-8: OK\nTerminal state: complete",
                "malformed card status 'IMPL-8: ok'",
            ),
            (
                "- IMPL-8: `writer-check ran`\nIMPL-8: OK",
                "malformed card status 'IMPL-8: `writer-check ran`'",
            ),
            (
                "IMPL-8: OK\n### Readings\n- IMPL-8: FAILED — moved\n"
                "Terminal state: complete",
                "duplicate card status IMPL-8",
            ),
            (
                "IMPL-8: OK\n### Deviations\n- IMPL-9: FAILED\nTerminal state: complete",
                "unknown card status IMPL-9",
            ),
            (
                "### Readings\n- IMPL-9: `a reading`\nTerminal state: complete",
                "missing card status IMPL-8",
            ),
        ):
            with self.subTest(final=final), tempfile.TemporaryDirectory() as root:
                spec = _completed_spec(Path(root), final)
                with self.assertRaisesRegex(ValueError, expected):
                    workflow_codex.completed(spec)

    def test_completed_refuses_malformed_declared_cards(self):
        with tempfile.TemporaryDirectory() as directory:
            spec = _completed_spec(
                Path(directory), "IMPL-8: OK\nTerminal state: complete"
            )
            spec["cards"] = ["IMPL-eight"]

            with self.assertRaisesRegex(
                ValueError, "DELEGATED_EXECUTOR_STATUS: declared cards are malformed"
            ):
                workflow_codex.completed(spec)

    def test_completed_refuses_wrapper_output_without_final_framing(self):
        with tempfile.TemporaryDirectory() as directory:
            spec = _completed_spec(
                Path(directory), "IMPL-8: OK\nTerminal state: complete"
            )
            output = Path(str(spec["prefix"]) + ".out")
            data = (
                output.read_bytes()
                .replace(b"CODEX-FINAL-BEGIN\n", b"")
                .replace(b"\nCODEX-FINAL-END\n", b"\n")
            )
            output.write_bytes(data)
            Path(str(spec["prefix"]) + ".done").write_text(
                hashlib.sha256(data).hexdigest() + "\n"
            )

            with self.assertRaisesRegex(
                ValueError, "DELEGATED_RETURN_INCOMPLETE: final message is absent"
            ):
                workflow_codex.completed(spec)

    def test_retry_reads_card_statuses_from_the_bound_executor_report(self) -> None:
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            root = Path(directory)
            record = root / "launch.jsonl"
            record.write_text(
                json.dumps({"type": "session_meta", "payload": {"id": "thread"}})
                + "\n"
                + json.dumps(
                    {
                        "type": "turn_context",
                        "timestamp": "2026-10-15T10:00:00Z",
                        "payload": {
                            "turn_id": "turn-1",
                            "model": "gpt-6.2-sol",
                            "effort": "low",
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            spec = _completed_spec(
                root,
                "IMPL-56: FAILED\nIMPL-57: OK\nTerminal state: complete",
            )
            spec["cards"] = ["IMPL-56", "IMPL-57"]
            spec["record"] = str(record)
            spec_path = Path(str(spec["prefix"]) + workflow_codex.SPEC_SUFFIX)
            brief = root / "brief.txt"
            brief.write_text("Generated executor brief\n", encoding="utf-8")
            worktree = root / "worktree"
            spec.update(
                {
                    "schema": workflow_codex.SCHEMA,
                    "stdin": str(brief),
                    "brief_source": str(brief),
                    "interpreter": sys.executable,
                    "network_access": False,
                    "writable_roots": [str(worktree)],
                    "argv": workflow_codex.executor_argv(
                        "codex",
                        "gpt-6.2-sol",
                        "low",
                        worktree,
                        Path(str(spec["prefix"])),
                        False,
                        [str(worktree)],
                    ),
                    "stdin_sha256": hashlib.sha256(brief.read_bytes()).hexdigest(),
                    "install_command": "none",
                }
            )
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            record.with_suffix(".meta.json").write_text(
                json.dumps({"description": "IMPL-56, IMPL-57"}), encoding="utf-8"
            )

            receipt = workflow_codex.completed(spec)
            self.assertEqual(
                {"IMPL-56": "FAILED", "IMPL-57": "OK"},
                receipt["card_statuses"],
            )
            metadata = record.with_suffix(".meta.json").read_bytes()
            launch = tier_honouring.read_record(record, "codex")
            self.assertEqual(
                {"IMPL-56": "FAILED", "IMPL-57": "OK"},
                launch.card_statuses,
            )
            self.assertEqual(metadata, record.with_suffix(".meta.json").read_bytes())
            Path(str(spec["prefix"]) + ".out").write_text("unreadable report")
            unreadable = tier_honouring.read_record(record, "codex")
            self.assertIsNone(unreadable.card_statuses)


class FinalBlockTests(unittest.TestCase):
    def test_final_block_lines_accepts_end_and_trailer_but_rejects_bad_framing(self):
        cases = (
            (
                "CODEX-FINAL-BEGIN \t\nIMPL-8: OK\nTerminal state: complete\nCODEX-FINAL-END",
                {"IMPL-8": "OK"},
            ),
            (
                "CODEX-FINAL-BEGIN\nIMPL-8: FAILED\nTerminal state: complete\nCODEX-FINAL-END\nWAIT-RC=0",
                {"IMPL-8": "FAILED"},
            ),
            ("CODEX-FINAL-BEGIN\nIMPL-8: FAILED\nTerminal state: complete", None),
            (
                "CODEX-FINAL-BEGIN\nIMPL-8: OK\nCODEX-FINAL-BEGIN\nTerminal state: complete\nCODEX-FINAL-END",
                None,
            ),
        )
        for relay, expected in cases:
            with self.subTest(relay=relay):
                result = workflow_codex.final_block_lines(
                    relay, ["IMPL-8"], require_complete=True
                )
                self.assertEqual(None if result is None else result[0], expected)


def _pipeline_script() -> str:
    evidence = model_evidence()
    stages = [
        {
            "role": role,
            "label": role,
            "model": model,
            "effort": effort,
            "model_evidence": evidence,
            "prompt": f"run {role}",
        }
        for role, model, effort in (
            ("launcher", "claude-haiku-5-5", "low"),
            ("integrator", "claude-sonnet-5-6", "high"),
            ("fix", "claude-sonnet-5-6", "high"),
        )
    ]
    return workflow_codex.render_workflow(
        guide=Path("guide.md"), wave=1, agents=[{"stages": stages}]
    )


#: An integrator return carrying neither `REMEASUREMENT=` line: after a `FAILED`
#: card it still starts `fix` (B-8 OP-01), so the reading of the card decides.
NO_VERDICT = "integrated\n"


def _run_pipeline(
    script: str, final: str, integrated: str = "REMEASUREMENT=PASS\n"
) -> list[str]:
    launcher = (
        "CODEX-EXIT=0\nWRAPPER-EXIT=0\n"
        f'CODEX-OUT-SHA256={"a" * 64}\nCODEX-DELIVERY=["delivered.txt"]\n'
        f"CODEX-FINAL-BEGIN\n{final}\nCODEX-FINAL-END\n"
    )
    responses = [launcher, integrated, "fixed\n"]
    harness = (
        f"const args = {{launchedAt: {int(time.time() * 1000)}}};\n"
        "const seen = []; let index = 0;\n"
        f"const responses = {json.dumps(responses)};\n"
        "const phase = () => {}; const parallel = (tasks) => Promise.all(tasks.map((task) => task()));\n"
        "const agent = async (_prompt, options) => { seen.push(options.label); return responses[index++]; };\n"
        "(async () => {\n"
        + script.replace("export const meta =", "const meta =")
        + "\n})().then(() => console.log(JSON.stringify(seen))).catch((error) => { console.error(error); process.exitCode = 1; });"
    )
    result = subprocess.run(["node", "-e", harness], capture_output=True, text=True)
    if result.returncode:
        raise AssertionError(result.stdout + result.stderr)
    return json.loads(result.stdout.splitlines()[-1])


@unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
class GeneratedRouteTests(unittest.TestCase):
    def test_executor_failure_or_blocked_starts_fix_after_integrator_pass(self):
        # B-8 OP-01: a `FAILED` card the integrator's re-runs pass is cleared; a
        # `blocked` executor still starts `fix` after `REMEASUREMENT=PASS`.
        script = _pipeline_script()
        for final, expected in (
            ("IMPL-8: FAILED\r\nTerminal state: complete", ["launcher", "integrator"]),
            (
                "IMPL-8: OK\u2028Terminal state: blocked",
                ["launcher", "integrator", "fix"],
            ),
        ):
            with self.subTest(final=final):
                self.assertEqual(_run_pipeline(script, final), expected)

    def test_bold_and_space_padded_executor_failure_starts_fix(self):
        script = _pipeline_script()
        for final in (
            "**IMPL-8: FAILED**  \nTerminal state: complete  ",
            "**IMPL-8: OK**  \n**Terminal state: blocked**  ",
            "- **IMPL-8: FAILED** — the suite still fails\nTerminal state: complete",
            "- **IMPL-8: OK** — done\n**Terminal state:** blocked  ",
        ):
            with self.subTest(final=final):
                self.assertEqual(
                    _run_pipeline(script, final, NO_VERDICT),
                    ["launcher", "integrator", "fix"],
                )

    def test_generated_route_and_stage_due_agree_on_decorated_executor_lines(self):
        cases = (
            ("**IMPL-8**: FAILED\nTerminal state: complete", True),
            ("- **IMPL-8**: FAILED — summary\nTerminal state: complete", True),
            ("IMPL-8: FAILED   \nTerminal state: complete  ", True),
            ("IMPL-8: FAILED\rTerminal state: complete", True),
            ("IMPL-8: FAILED\r\nTerminal state: complete", True),
            ("IMPL-8: OK\u2028**Terminal state**: blocked", True),
            ("IMPL-8: OK\u2029Terminal state: blocked", True),
            ("IMPL-8: OK\nTerminal state: complete", False),
            ("- **IMPL-8 \u2014 FAILED.** summary\nTerminal state: complete", True),
            ("IMPL-8 - FAILED\nTerminal state: complete", True),
            ("Agent 2 \u2014 Workstream B: blocked\nIMPL-8: OK", True),
            ("Agent 2 \u2014 Workstream B: complete\nIMPL-8 \u2014 OK", False),
            (
                "Agent 2 \u2014 Workstream B: blocked\nIMPL-8: OK\nTerminal state: complete",
                False,
            ),
        )
        script = _pipeline_script()
        for final, expected_fix in cases:
            with self.subTest(final=final), tempfile.TemporaryDirectory() as directory:
                route_due = "fix" in _run_pipeline(script, final, NO_VERDICT)
                record, run = _stage_due_case(
                    Path(directory), final, ["IMPL-8"], NO_VERDICT
                )
                retained_due = (
                    delegated_routing.stage_due(record, run, "fix") is not None
                )
                self.assertEqual(route_due, expected_fix)
                self.assertEqual(retained_due, expected_fix)
                self.assertEqual(route_due, retained_due)

    def test_generated_route_and_stage_due_agree_past_card_led_readings(self):
        script = _pipeline_script()
        for status, expected_fix in (("OK", False), ("FAILED", True)):
            final = READINGS_AFTER_STATUSES.format(status=status)
            with self.subTest(status=status), tempfile.TemporaryDirectory() as root:
                record, run = _stage_due_case(
                    Path(root), final, ["IMPL-8", "IMPL-9"], NO_VERDICT
                )
                self.assertEqual(
                    (
                        "fix" in _run_pipeline(script, final, NO_VERDICT),
                        delegated_routing.stage_due(record, run, "fix") is not None,
                    ),
                    (expected_fix, expected_fix),
                )

    def test_all_ok_and_complete_keeps_the_integrator_remeasurement_gate(self):
        for final in (
            "IMPL-8: OK\rTerminal state: complete",
            "- **IMPL-8: OK** — parses both leads\n**Terminal state:** complete  ",
        ):
            with self.subTest(final=final):
                self.assertEqual(
                    _run_pipeline(_pipeline_script(), final),
                    ["launcher", "integrator"],
                )

    def test_unreadable_executor_relay_starts_fix(self):
        self.assertEqual(
            _run_pipeline(
                _pipeline_script(),
                "IMPL-8: OK\nCODEX-FINAL-BEGIN\nTerminal state: complete",
            ),
            ["launcher", "integrator", "fix"],
        )


def _stage_due_case(
    root: Path, final: str, cards: list[str], integrated: str = "REMEASUREMENT=PASS\n"
) -> tuple[Path, str]:
    run_dir = root / "run"
    records = run_dir / "records"
    records.mkdir(parents=True)
    record = records / "executor.jsonl"
    launcher_record = records / "executor.launcher.jsonl"
    run = run_dir / "codex-A.launch.json"
    spec = _completed_spec(run_dir, final)
    spec["cards"] = cards
    run.write_text(json.dumps(spec))
    returned = (
        "CODEX-EXIT=0\nWRAPPER-EXIT=0\n"
        f'CODEX-OUT-SHA256={"b" * 64}\nCODEX-DELIVERY=["delivered.txt"]\n'
        f"CODEX-FINAL-BEGIN\n{final}\nCODEX-FINAL-END\n"
    )
    launcher_record.write_text(
        json.dumps(
            {
                "type": "assistant",
                "message": {
                    "content": [{"type": "text", "text": returned}],
                    "stop_reason": "end_turn",
                },
            }
        )
        + "\n"
    )
    Path(str(run)[: -len(".launch.json")] + ".integrator-return.txt").write_text(
        integrated
    )
    return record, str(run)


class RetainedRouteTests(unittest.TestCase):
    def test_stage_due_reads_executor_failure_and_blocked_from_retained_record(self):
        cases = (
            "IMPL-8: FAILED\r\nTerminal state: complete",
            "IMPL-8: OK\u2028Terminal state: blocked",
        )
        for final in cases:
            with self.subTest(final=final), tempfile.TemporaryDirectory() as directory:
                record, run = _stage_due_case(Path(directory), final, ["IMPL-8"])
                self.assertIsNotNone(delegated_routing.stage_due(record, run, "fix"))

    def test_stage_due_keeps_fix_conditional_when_executor_and_integrator_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            record, run = _stage_due_case(
                Path(directory), "IMPL-8: OK\rTerminal state: complete", ["IMPL-8"]
            )
            self.assertIsNone(delegated_routing.stage_due(record, run, "fix"))

    def test_stage_due_reads_the_executor_record_past_a_relayed_wait_line(self):
        # A reattached launcher's first attempt carries no CODEX-EXIT, and the return its
        # pipeline went on with ends with `wait`'s own `WAIT-RC=0` after the final block.
        # Without the wrapper's `.out` beside the run, the relay is read up to its
        # final block instead.
        cases = (
            ("IMPL-8: OK\nTerminal state: complete", False, True),
            ("IMPL-8: FAILED\nTerminal state: complete", True, True),
            ("IMPL-8: OK\nTerminal state: complete", False, False),
            ("IMPL-8: FAILED\nTerminal state: complete", True, False),
        )
        for final, owed, kept in cases:
            with (
                self.subTest(final=final, out_kept=kept),
                tempfile.TemporaryDirectory() as directory,
            ):
                record, run = _stage_due_case(Path(directory), final, ["IMPL-8"])
                if not kept:
                    prefix = str(run)[: -len(".launch.json")]
                    Path(prefix + ".out").unlink()
                    Path(prefix + ".done").unlink()
                launcher = Path(record).with_name("executor.launcher.jsonl")
                launcher.write_text(
                    json.dumps(
                        {
                            "type": "assistant",
                            "message": {
                                "content": [
                                    {
                                        "type": "text",
                                        "text": "Incomplete delegated return; wait again.",
                                    }
                                ],
                                "stop_reason": "end_turn",
                            },
                        }
                    )
                    + "\n"
                )
                Path(
                    str(run)[: -len(".launch.json")] + ".launcher-return.txt"
                ).write_text(
                    "CODEX-EXIT=0\nWRAPPER-EXIT=0\n"
                    f'CODEX-OUT-SHA256={"b" * 64}\nCODEX-DELIVERY=["delivered.txt"]\n'
                    f"CODEX-FINAL-BEGIN\n{final}\nCODEX-FINAL-END\nWAIT-RC=0\n"
                )
                due = delegated_routing.stage_due(record, run, "fix")
                self.assertEqual(due is not None, owed)

    def test_stage_due_reads_each_final_block_shape_without_wrapper_output(self):
        prefix = (
            "CODEX-EXIT=0\nWRAPPER-EXIT=0\n"
            f'CODEX-OUT-SHA256={"b" * 64}\nCODEX-DELIVERY=["delivered.txt"]\n'
        )
        cases = (
            (
                prefix
                + "CODEX-FINAL-BEGIN \t\nIMPL-8: FAILED\nTerminal state: complete\nCODEX-FINAL-END",
                True,
            ),
            (
                prefix
                + "CODEX-FINAL-BEGIN\nIMPL-8: OK\nTerminal state: complete\nCODEX-FINAL-END\nWAIT-RC=0",
                False,
            ),
            (
                prefix + "CODEX-FINAL-BEGIN\nIMPL-8: FAILED\nTerminal state: complete",
                True,
            ),
            (
                prefix
                + "CODEX-FINAL-BEGIN\nIMPL-8: OK\nCODEX-FINAL-BEGIN\nTerminal state: complete\nCODEX-FINAL-END",
                True,
            ),
        )
        for relay, expected in cases:
            with self.subTest(relay=relay), tempfile.TemporaryDirectory() as directory:
                record, run = _stage_due_case(
                    Path(directory), "IMPL-8: OK\nTerminal state: complete", ["IMPL-8"]
                )
                run_path = Path(run)
                Path(str(run_path)[: -len(".launch.json")] + ".out").unlink()
                Path(str(run_path)[: -len(".launch.json")] + ".done").unlink()
                launcher = Path(record).with_name("executor.launcher.jsonl")
                entry = json.loads(launcher.read_text())
                entry["message"]["content"][0]["text"] = relay
                launcher.write_text(json.dumps(entry) + "\n")
                due = delegated_routing.stage_due(record, run, "fix")
                self.assertEqual(due is not None, expected)


def _git(root: Path, *arguments: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *arguments], text=True
    ).strip()


def corpus_ledger_path(spec: dict[str, object]) -> Path:
    brief = Path(str(spec["brief_source"])).read_text(encoding="utf-8")
    match = re.search(r"(?ms)^## Test scope\s*\n```json\s*\n(.*?)\n```", brief)
    if match is None:
        raise AssertionError("fixture brief has no Test scope")
    return Path(json.loads(match.group(1))["checks_ledger"])


def record_corpus_check(
    spec: dict[str, object],
    *,
    command: list[str] | None = None,
    commit: str | None = None,
    cwd: str | None = None,
    exit_code: int = 0,
) -> None:
    ledger = corpus_ledger_path(spec)
    worktree = Path(str(spec["worktree"]))
    measured_commit = commit or _git(worktree, "rev-parse", "HEAD")
    row = {
        "family": "delegated-corpus",
        "command": command or workflow_codex.CORPUS_CHECK.split(),
        "cwd": cwd or str(worktree),
        "commit": measured_commit,
        "requires": [],
        "repeat": 1,
        "at": "fixture",
        "event": "ran",
        "runs": 1,
        "exit": exit_code,
    }
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")


def _close_fixture(
    root: Path,
    final: str,
    *,
    cards: tuple[str, ...] = ("IMPL-8",),
    shared_executor_commit: bool = False,
    shared_fix_commit: bool = False,
    base_control: bool = False,
) -> tuple[dict[str, object], str]:
    run_dir = root / "run"
    run_dir.mkdir()
    worktree = run_dir / "worktree"
    worktree.mkdir()
    _git(root, "init", str(worktree))
    _git(worktree, "config", "user.name", "Test")
    _git(worktree, "config", "user.email", "test@example.invalid")
    (worktree / "base.txt").write_text("base\n")
    _git(worktree, "add", "base.txt")
    _git(worktree, "commit", "-qm", "base")
    base = _git(worktree, "rev-parse", "HEAD")
    delivery_commits: dict[str, str] = {}
    delivery_paths: list[str] = []
    if shared_executor_commit:
        delivery_paths.append("delivered.txt")
        (worktree / "delivered.txt").write_text("delivered\n")
        _git(worktree, "add", "delivered.txt")
        _git(
            worktree,
            "commit",
            "-qm",
            f"deliver cards [{', '.join(cards)}]\n\n{EXECUTED_BY}",
        )
        commit = _git(worktree, "rev-parse", "HEAD")
        delivery_commits.update(dict.fromkeys(cards, commit))
    else:
        for index, card in enumerate(cards):
            path = "delivered.txt" if index == 0 else f"delivered-{card.lower()}.txt"
            delivery_paths.append(path)
            (worktree / path).write_text("delivered\n")
            _git(worktree, "add", path)
            _git(worktree, "commit", "-qm", f"deliver {card} [{card}]\n\n{EXECUTED_BY}")
            delivery_commits[card] = _git(worktree, "rev-parse", "HEAD")
    fixed_commit = None
    if shared_fix_commit:
        trailer = "Fixed-by: gpt-6.2-sol low (delegated fix stage)"
        _git(
            worktree,
            "commit",
            "--allow-empty",
            "-qm",
            f"fix shared cards [{', '.join(cards)}]\n\n{trailer}",
        )
        fixed_commit = _git(worktree, "rev-parse", "HEAD")

    prefix = run_dir / "codex-A"
    spec_path = Path(str(prefix) + ".launch.json")
    checks_ledger = run_dir / "writer-checks.jsonl"
    brief = (
        "## Test scope\n```json\n"
        + json.dumps({"checks_ledger": str(checks_ledger)})
        + "\n```\n"
    )
    brief_source = run_dir / "codex-A.generated.txt"
    brief_source.write_text(brief)
    (run_dir / "codex-A.brief.txt").write_text(brief)
    record = run_dir / "records" / "agent.jsonl"
    record.parent.mkdir()
    argv = workflow_codex.executor_argv(
        "codex", "gpt-6.2-sol", "low", worktree, prefix, False, [str(worktree)]
    )
    spec = {
        "schema": workflow_codex.SCHEMA,
        "prefix": str(prefix),
        "stdin": str(run_dir / "codex-A.brief.txt"),
        "brief_source": str(brief_source),
        "record": str(record),
        "worktree": str(worktree),
        "root": str(worktree),
        "base": base,
        "cards": list(cards),
        "model": "gpt-6.2-sol",
        "effort": "low",
        "network_access": False,
        "writable_roots": [str(worktree)],
        "interpreter": sys.executable,
        "argv": argv,
        "stdin_sha256": hashlib.sha256(brief.encode()).hexdigest(),
        "install_command": "none",
    }
    spec_path.write_text(json.dumps(spec))
    data = (
        "CODEX-EXIT=0\n"
        "CODEX-MODEL=gpt-6.2-sol\n"
        "CODEX-EFFORT=low\n"
        "CODEX-SANDBOX=workspace-write\n"
        f"CODEX-USAGE={json.dumps({'type': 'turn.completed', 'usage': {}})}\n"
        f"CODEX-DELIVERY={json.dumps(delivery_paths)}\n"
        "WRAPPER-EXIT=0\n"
        f"CODEX-FINAL-BEGIN\n{final}\nCODEX-FINAL-END\n"
    ).encode()
    Path(str(prefix) + ".out").write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    Path(str(prefix) + ".done").write_text(digest + "\n")
    Path(str(prefix) + ".launcher-return.txt").write_text(
        f"CODEX-OUT-SHA256={digest}\n" + data.decode()
    )
    rows = []
    for card in cards:
        commit = delivery_commits[card]
        rows.extend(
            [
                f"| {card} | test | python3 -c print(1 \\| 2) | 0 | PASS | {commit} | {commit} |",
                f"| {card} | reading | focused reading | 0 | PASS | {commit} | {commit} |",
            ]
        )
        if fixed_commit is not None:
            rows.append(
                f"| {card} | reading | shared fix | 0 | PASS | {fixed_commit} | {fixed_commit} |"
            )
    if base_control:
        rows.append(
            f"| {cards[0]} | control | negative control | 1 | expected refusal | none | {base} |"
        )
    table = (
        "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
        "|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
    )
    Path(str(prefix) + ".integration.md").write_text(table)
    agent: dict[str, object] = {
        "name": "Agent 2 — Workstream B",
        "record": str(record),
        "cards": list(cards),
        "workflow_executor": str(spec_path),
        "stages": [{"role": "launcher", "model": "claude-haiku-5-5", "effort": "low"}],
    }
    if shared_fix_commit:
        agent["stages"].append({"role": "fix", "model": "gpt-6.2-sol", "effort": "low"})
    return agent, table


class IntegrationTableAndCloseTests(unittest.TestCase):
    def test_close_admits_a_negative_control_measured_at_base(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nTerminal state: complete",
                base_control=True,
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
        self.assertEqual(closed.refusals, [])
        self.assertEqual(len(closed), 1)

    def test_close_admits_a_report_whose_readings_its_cards_lead(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _close_fixture(
                Path(directory),
                READINGS_AFTER_STATUSES.format(status="OK"),
                cards=("IMPL-8", "IMPL-9"),
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
        self.assertEqual((len(closed), closed.refusals), (1, []))

    def test_table_rows_unescape_pipes_and_reject_wrong_cell_counts_by_row(self):
        valid = (
            "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n"
            "| IMPL-1 | test | python3 -c print(1 \\| 2) | 0 | PASS | abc | def |\n"
            "| IMPL-1 | reading | focused check | 0 | PASS \\| detail | abc | def |\n"
        )
        rows = workflow_codex._table_rows(valid)
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[2][2], "python3 -c print(1 | 2)")
        self.assertEqual(rows[3][4], "PASS | detail")
        raw_pipe = valid.replace("1 \\| 2", "1 | 2")
        rows = workflow_codex._table_rows(raw_pipe)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[2][1], "reading")

    def test_close_admits_escaped_pipe_table_unchanged(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, table = _close_fixture(
                Path(directory), "IMPL-8: OK\nTerminal state: complete"
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
        self.assertEqual(len(closed), 1)
        self.assertEqual(closed.refusals, [])
        self.assertEqual(closed[0]["remeasurement_table"], table)

    def test_shared_fixed_by_commit_keeps_all_named_cards(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete",
                cards=("IMPL-8", "IMPL-9"),
                shared_fix_commit=True,
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
        self.assertEqual(closed.refusals, [])
        fix_commit = next(
            row
            for row in closed[0]["commits"]
            if row["attribution"].startswith("Fixed-by:")
        )
        self.assertIsNone(fix_commit["card"])
        self.assertEqual(fix_commit["cards"], ["IMPL-8", "IMPL-9"])


class SeededReadingDefectTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_close_round_records_a_seeded_reading_defect(self):
        from tools import wave_driver

        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            (run_dir / "guide.md").write_text(
                "### IMPL-1: Seeded reading\n\n"
                "#### Reading at guide time\n"
                '`guide.md` — From the repository root run `python3 -c "from pathlib import Path; '
                "value=Path('delivered.txt').read_text().strip(); print(value); "
                "raise SystemExit(7 if value == 'seeded defect' else 0)\"`\n",
                encoding="utf-8",
            )
            delivered = run_dir / "delivered.txt"
            delivered.write_text("seeded defect\n", encoding="utf-8")
            agent = SimpleNamespace(
                label="Agent 1 — Workstream A",
                workstream="A",
                files=("tools/workflow_codex.py",),
                plan=SimpleNamespace(
                    name="Agent 1",
                    assigned_tier="standard",
                    start_profile="default",
                    cards=("IMPL-1",),
                ),
            )
            spec = {
                "prefix": str(run_dir / "codex-A"),
                "stdin": str(run_dir / "codex-A.brief.txt"),
                "brief_source": str(run_dir / "codex-A.generated.txt"),
                "worktree": str(run_dir / "worktree"),
                "base": "b" * 40,
                "guide": str(run_dir / "guide.md"),
                "cards": ["IMPL-1"],
                "interpreter": sys.executable,
                "model": "gpt-6.2-sol",
                "effort": "low",
                "install_command": "none",
            }
            stages = workflow_codex.stages(
                agent=agent,
                spec=spec,
                spec_path=run_dir / "codex-A.launch.json",
                model_evidence=model_evidence(),
                toolkit=ROOT,
                write=True,
            )
            integrator_brief = Path(
                next(
                    stage["brief"] for stage in stages if stage["role"] == "integrator"
                )
            ).read_text(encoding="utf-8")
            self.assertEqual(
                [],
                [
                    sentence
                    for sentence in re.split(r"(?<=[.!?])\s+", integrator_brief)
                    if "`reading`" in sentence
                ],
            )
            rows, _transcript = wave_driver.final_readings(
                run_dir, "guide.md", ("IMPL-1",)
            )
            self.assertEqual("seeded defect (exit 7)", rows[0]["result"])

            delivered.write_text("expected value\n", encoding="utf-8")
            rows, _transcript = wave_driver.final_readings(
                run_dir, "guide.md", ("IMPL-1",)
            )
            self.assertEqual("expected value", rows[0]["result"])


class StageBriefTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_integrator_and_fix_briefs_bind_every_command_to_worktree(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            worktree = str(run_dir / "worktree with spaces")
            agent = SimpleNamespace(
                label="Agent 1 — Workstream A",
                workstream="A",
                files=("src/alpha_owned.py", "tests/test_alpha_owned.py"),
                plan=SimpleNamespace(
                    name="Agent 1",
                    assigned_tier="standard",
                    start_profile="default",
                    cards=("IMPL-1",),
                ),
            )
            spec = {
                "prefix": str(run_dir / "codex-A"),
                "stdin": str(run_dir / "codex-A.brief.txt"),
                "brief_source": str(run_dir / "codex-A.generated.txt"),
                "worktree": worktree,
                "base": "b" * 40,
                "guide": str(run_dir / "guide.md"),
                "cards": ["IMPL-1"],
                "interpreter": sys.executable,
                "model": "gpt-6.2-sol",
                "effort": "low",
            }
            stages = workflow_codex.stages(
                agent=agent,
                spec=spec,
                spec_path=run_dir / "codex-A.launch.json",
                model_evidence=model_evidence(),
                toolkit=ROOT,
                write=True,
            )
            quote = "'" + worktree + "'"
            rules = (
                f"cd {quote} && ",
                f"--root {quote}",
                f"git -C {quote} rev-parse --show-toplevel",
            )
            pipe_rule = "Escape a literal pipe inside a cell with a backslash."
            owned = workflow_codex._owned_files_section(agent.files)
            for stage in stages:
                text = Path(stage["brief"]).read_text()
                if stage["role"] in {"integrator", "fix"}:
                    for rule in rules:
                        self.assertIn(rule, text)
                    self.assertIn(pipe_rule, text)
                    self.assertEqual(text.count(owned), 1)
                    if stage["role"] == "integrator":
                        self.assertNotIn("writer_checks.py", text)
                        self.assertNotIn("| Card | control | <exact command>", text)
                        self.assertIn(
                            "Re-run each test the executor return lists under "
                            "`Pending integration checks` at its card's commit as a `test` row",
                            text,
                        )
                        self.assertIn(
                            "`close-round --final` runs each card's guide-time readings, "
                            "and the independent verifier re-measures every card.",
                            text,
                        )
                        self.assertEqual(
                            [],
                            [
                                sentence
                                for sentence in re.split(r"(?<=[.!?])\s+", text)
                                if "`reading`" in sentence
                            ],
                        )
                        self.assertIn(
                            "A `blocked` executor or the FAIL line starts the fix stage; "
                            "a passing `FAILED` card does not.",
                            text,
                        )
                        self.assertIn(
                            "if any re-run check exited non-zero, missed its card's "
                            "expectation or was not run, or the executor is `blocked`, "
                            "else `REMEASUREMENT=PASS`",
                            text,
                        )
                    else:
                        self.assertIn("| Card | control | <exact command>", text)
                        self.assertIn("never fails remeasurement", text)
                        self.assertIn("You run when the executor declared", text)
                else:
                    for rule in rules:
                        self.assertNotIn(rule, text)
                    self.assertNotIn(pipe_rule, text)
                    self.assertEqual(text.count(owned), 0)
                    for path in agent.files:
                        self.assertNotIn(path, text)

    def test_owned_files_section_handles_backticks_spaces_and_empty_scope(self):
        section = workflow_codex._owned_files_section(
            ["tests/folder with space/test.py", "src/alpha`owned.py"]
        )
        self.assertIn(
            "- ``src/alpha`owned.py``\n- `tests/folder with space/test.py`", section
        )
        self.assertIn(
            "No files are assigned to this stage.",
            workflow_codex._owned_files_section([]),
        )

    def test_owned_files_section_keeps_the_rule_sentence_exact(self):
        self.assertEqual(
            "## Owned files\n"
            "- `src/a.py`\n"
            "- `tests/folder with space/test.py`\n\n"
            "Report any change needed outside these files with its path and reason; "
            "never make it in this stage.\n",
            workflow_codex._owned_files_section(
                ["tests/folder with space/test.py", "src/a.py"]
            ),
        )

    def test_validate_stages_accepts_the_new_brief_digests(self):
        from tests.test_wave_driver import LAUNCHABLE_GUIDE
        from tools import wave_driver

        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            run_dir = Path(directory)
            agent = wave_driver.read_wave_agents(LAUNCHABLE_GUIDE, 1)[0]
            prefix = run_dir / "codex-A"
            worktree = str(run_dir / "worktree with spaces")
            brief_source = run_dir / "codex-A.generated.txt"
            brief_source.write_text("")
            (run_dir / "codex-A.brief.txt").write_text("")
            spec_path = Path(str(prefix) + workflow_codex.SPEC_SUFFIX)
            spec = {
                "schema": workflow_codex.SCHEMA,
                "prefix": str(prefix),
                "stdin": str(run_dir / "codex-A.brief.txt"),
                "brief_source": str(brief_source),
                "record": str(run_dir / "records" / "agent.jsonl"),
                "worktree": worktree,
                "base": "b" * 40,
                "guide": str(run_dir / "guide.md"),
                "cards": ["IMPL-1"],
                "interpreter": sys.executable,
                "model": "gpt-6.2-sol",
                "effort": "low",
                "network_access": False,
                "writable_roots": [worktree],
                "argv": workflow_codex.executor_argv(
                    "codex",
                    "gpt-6.2-sol",
                    "low",
                    Path(worktree),
                    prefix,
                    False,
                    [worktree],
                ),
                "stdin_sha256": hashlib.sha256(b"").hexdigest(),
                "install_command": "none",
            }
            spec_path.write_text(json.dumps(spec))
            stages = workflow_codex.stages(
                agent=agent,
                spec=spec,
                spec_path=spec_path,
                model_evidence=model_evidence(),
                toolkit=ROOT,
                write=True,
                include_launcher=True,
            )
            workflow_codex.validate_stages(
                {
                    "workflow_executor": str(spec_path),
                    "argv": spec["argv"],
                    "agent": agent.plan.name,
                    "workflow_stages": stages,
                },
                LAUNCHABLE_GUIDE,
                1,
                ["IMPL-1"],
            )


class WaitRoundTests(unittest.TestCase):
    def test_launcher_brief_waits_ten_rounds_and_names_the_bash_timeout(self):
        spec_path = Path("/tmp/agent.launch.json")
        spec = {
            "prefix": "/tmp/agent",
            "stdin": "/tmp/executor.txt",
            "worktree": "/tmp/worktree",
            "model": "gpt-6.2-sol",
            "effort": "low",
            "interpreter": sys.executable,
            "brief_source": "/tmp/source.txt",
        }
        brief = workflow_codex.launcher_brief(spec_path, spec, ROOT)
        spans = [
            shlex.split(value) for value in brief.split("`")[1::2] if value.strip()
        ]
        wait_argv = next(argv for argv in spans if argv[2:3] == ["wait"])
        wait_options = dict(zip(wait_argv[3::2], wait_argv[4::2], strict=True))
        self.assertEqual(wait_options["--seconds"], "50")
        self.assertEqual(wait_options["--rounds"], "5")
        self.assertIn("Exit 75", brief)
        self.assertIn("600000 ms timeout", brief)
        self.assertIn(
            "if the call is cut off before it returns, re-issue the same command.",
            brief,
        )

    def test_wait_cli_passes_the_requested_round_count(self):
        spec_path = Path("/tmp/agent.launch.json")
        with (
            patch.object(
                workflow_codex.sys,
                "argv",
                [
                    "workflow_codex",
                    "wait",
                    "--spec",
                    str(spec_path),
                    "--seconds",
                    "50",
                    "--rounds",
                    "10",
                ],
            ),
            patch.object(workflow_codex, "wait", return_value=75) as wait,
        ):
            result = workflow_codex.main()

        self.assertEqual(result, 75)
        wait.assert_called_once_with(spec_path, 50, 10)

    def test_wait_returns_when_completion_appears_during_a_later_round(self):
        with tempfile.TemporaryDirectory() as directory:
            spec_path = Path(directory) / "codex-A.launch.json"
            done = Path(str(spec_path)[: -len(workflow_codex.SPEC_SUFFIX)] + ".done")
            output = StringIO()

            def complete_wait(_seconds):
                done.write_text("complete\n")

            with (
                patch.object(workflow_codex, "_wrapper_gone", return_value=None),
                patch.object(
                    workflow_codex.time,
                    "monotonic",
                    side_effect=[0, 50, 50.1, 50.2, 50.3],
                ) as monotonic,
                patch.object(
                    workflow_codex.time, "sleep", side_effect=complete_wait
                ) as sleeper,
                patch.object(
                    workflow_codex, "_published", return_value="CODEX-EXIT=0\n"
                ) as published,
                redirect_stdout(output),
            ):
                result = workflow_codex.wait(spec_path, 50, rounds=3)

        self.assertEqual(result, 0)
        self.assertEqual(output.getvalue(), "CODEX-EXIT=0\n")
        self.assertEqual(monotonic.call_count, 5)
        sleeper.assert_called_once()
        published.assert_called_once()

    def test_wait_returns_75_only_after_every_round_expires(self):
        with (
            patch.object(workflow_codex, "_wrapper_gone", return_value=None),
            patch.object(
                workflow_codex.time, "monotonic", side_effect=[0, 1, 2, 3]
            ) as monotonic,
        ):
            result = workflow_codex.wait(Path("unused.launch.json"), 1, rounds=2)

        self.assertEqual(result, 75)
        self.assertEqual(monotonic.call_count, 4)

    def test_wait_refuses_nonpositive_rounds_and_more_than_540_seconds(self):
        for rounds in (0, 11):
            with (
                self.subTest(rounds=rounds),
                self.assertRaisesRegex(ValueError, "DELEGATED_WAIT_BOUND"),
            ):
                workflow_codex.wait(Path("unused.launch.json"), 50, rounds)


if __name__ == "__main__":
    unittest.main()
