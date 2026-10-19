"""Public terminal closure of a real fixture EFF and a consumed one-use permission."""

from __future__ import annotations

import hashlib
import importlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tests import test_terminal_owner as native_tests
from tests.test_launch_preconditions import launch_fixture
from tests.test_round_close_outcome_resume import OutcomeResumeFixture
from tools import round_close, terminal_owner as subject

try:
    ZSTD = importlib.import_module("compression.zstd")
except ImportError:
    ZSTD = None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class EffectGateFixture(OutcomeResumeFixture):
    authorization = "docs/cycle-state/evidence/authorization.json"
    measurement = "docs/cycle-state/evidence/measurement.json"
    command = "python3 acceptance.py --strict"

    def add_outcome(self, *, second: bool = False) -> None:
        if not second:
            self.native = self.root / ".git/operator-native.json"
            question = {
                "message_id": "question-one",
                "timestamp": "2026-01-01T01:01:00Z",
                "text": "Authorize exactly one additional measurement of "
                + self.command
                + " for "
                + self.sources[0]
                + "?",
            }
            reply = {
                "message_id": "approval-one",
                "timestamp": "2026-01-01T01:02:00Z",
                "text": "I authorize",
            }
            records = [{"type": "session_meta", "payload": {"id": "operator-chat"}}]
            for message, role in ((question, "assistant"), (reply, "user")):
                records.append(
                    {
                        "type": "response_item",
                        "timestamp": message["timestamp"],
                        "payload": {
                            "id": message["message_id"],
                            "role": role,
                            "content": [
                                {
                                    "type": "input_text"
                                    if role == "user"
                                    else "output_text",
                                    "text": message["text"],
                                }
                            ],
                        },
                    }
                )
            self.native.write_text(json.dumps(records))
            self.write(
                self.authorization,
                json.dumps(
                    {
                        "schema": "operator-authorization-evidence-v1",
                        "chat": "operator-chat",
                        "question": question,
                        "user_reply": reply,
                        "source_report": self.sources[0],
                        "command": self.command,
                        "source_head_before_authorization": self.observation_head,
                        "spent_implementation_attempts": 1,
                        "implementation_attempt_bound": 2,
                    }
                ),
            )
            self.base = self.commit("record exactly one native operator permission")
            self.write(
                self.measurement,
                json.dumps(
                    {
                        "schema": "protected-measurement-v1",
                        "measurement_owner": "outcome-first",
                        "expected_base": self.base,
                        "command": self.command.split(),
                        "child_start_count": 1,
                        "measurement_valid": False,
                    }
                ),
            )
        super().add_outcome(second=second)

    def write(self, path: str, text: str) -> None:
        if path == self.outcome:
            text += (
                "\n## Measurement evidence\n\n"
                + sha(self.root / self.measurement)
                + "\n"
            )
        super().write(path, text)

    def gate(self) -> dict:
        return {
            "schema": "consumed-measurement-authorization-v1",
            "outcome_report": self.outcome,
            "native": str(self.native),
            "authorization": {
                "path": self.authorization,
                "sha256": sha(self.root / self.authorization),
            },
            "measurement": {
                "path": self.measurement,
                "sha256": sha(self.root / self.measurement),
            },
        }


class TerminalEffectGateTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary, records = (
            tempfile.TemporaryDirectory(),
            tempfile.TemporaryDirectory(),
        )
        self.addCleanup(temporary.cleanup)
        self.addCleanup(records.cleanup)
        self.fixture = EffectGateFixture(Path(temporary.name))
        self.native = native_tests.TerminalOwnerTests()
        self.addCleanup(self.native.doCleanups)
        self.native.root, self.native.records = self.fixture.root, Path(records.name)
        self.native.binary, self.native.context = launch_fixture(self.native.records)
        (self.fixture.root / "fixture-terminal.txt").write_text(
            "Account-free terminal fixture only.\n"
        )
        self.native.bind_context(
            self.fixture,
            {},
            guide=self.fixture.guide,
            verification=self.fixture.verification,
            reports=(),
            output="docs/impl-guides/first-guide-ledger-20260101-1400.md",
            evidence=self.fixture.effect,
        )
        self.context = self.native.context
        self.configure()

    def configure(self, *, second: bool = False) -> None:
        metadata = json.loads(self.context.read_text())
        spec = metadata["terminal_owner"]
        spec.update(
            outcomes=[
                self.fixture.outcome,
                *([self.fixture.second_outcome] if second else []),
            ],
            outcome_accounting=self.fixture.accounting,
            operator_gate=self.fixture.gate(),
        )
        self.context.write_text(json.dumps(metadata))
        self.native.refresh_head()
        self.native.result["assessment"] = (
            "Fixture only: exactly one measurement permission consumed; EFF remains open with budget available."
        )
        _, summary = subject._subject(json.loads(self.context.read_text()))
        self.native.result["operator_gate"] = {
            "authorization_is_single_use": True,
            "execution_consumed_authorization": True,
            "later_input_extends_authorization": False,
            "evidence_sha256": subject._digest(
                round_close.canonical_json(summary["operator_gate_evidence"])
            ),
            "reason": "Fixture native question names exactly one command/source, followed by its affirmative reply; no extending input.",
        }

    def compress_native_rollout(self) -> Path:
        assert ZSTD is not None
        original = self.fixture.native
        native = original.with_name("operator-native.jsonl")
        compressed = native.with_name(native.name + ".zst")
        compressed.write_bytes(ZSTD.compress(original.read_bytes()))
        original.unlink()
        self.fixture.native = native
        self.configure()
        return compressed

    def public(self) -> tuple[int, str, str]:
        native = self.native.codex_fixture()

        def dispatch(step, argv, *, cwd=None):
            if step == "terminal/gate":
                return "fixture classification gate; separately tested"
            return native(step, argv, cwd=cwd)

        out, err = io.StringIO(), io.StringIO()
        with (
            patch.object(round_close, "run_step", side_effect=dispatch),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        return status, out.getvalue(), err.getvalue()

    def test_public_blocked_preserves_remaining_root_effect_cost_and_original_bytes(
        self,
    ):
        status, output, error = self.public()
        self.assertEqual((status, error), (0, ""))
        result = next(
            json.loads(line)
            for line in output.splitlines()
            if line.startswith("{") and "product_success" in json.loads(line)
        )
        self.assertFalse(result["product_success"])
        self.assertEqual((result["spent_rounds"], result["round_bound"]), (1, 2))
        ledger = self.native.output.read_text()
        self.assertEqual(
            next(
                line for line in ledger.splitlines() if line.startswith("stop_reason:")
            ),
            "stop_reason: operator gate",
        )
        self.assertIn(self.fixture.sources[1], ledger)
        self.assertIn(self.fixture.effect, ledger)
        ledger_gate = json.loads(
            ledger.split("## Operator gate evidence\n\n```json\n", 1)[1].split(
                "```", 1
            )[0]
        )
        self.assertEqual(
            ledger_gate["measurement"]["sha256"],
            sha(self.fixture.root / self.fixture.measurement),
        )
        self.assertIn(sha(self.fixture.root / self.fixture.measurement), ledger)
        self.assertEqual(
            self.fixture.ledger.read_bytes(), self.fixture.historical_bytes
        )
        bound = json.loads(self.context.read_text())["protected_dispatch"]
        self.assertIn(self.fixture.command, bound["instruction"])
        self.assertEqual(
            bound["envelope"]["operator_gate_evidence"]["measurement"]["path"],
            self.fixture.measurement,
        )
        self.fixture.native.write_text(self.fixture.native.read_text() + " ")
        with self.assertRaisesRegex(ValueError, "instruction differs|dispatch differs"):
            subject.collect(self.context)

    @unittest.skipUnless(ZSTD is not None, "compression.zstd is unavailable")
    def test_operator_gate_admits_zst_only_native_authorization(self) -> None:
        self.compress_native_rollout()
        status, output, error = self.public()
        self.assertEqual((status, error), (0, ""))
        result = next(
            json.loads(line)
            for line in output.splitlines()
            if line.startswith("{") and "product_success" in json.loads(line)
        )
        self.assertFalse(result["product_success"])

    def test_operator_gate_names_unavailable_zstd_module(self) -> None:
        from tools import codex_native

        original = self.fixture.native
        native = original.with_name("operator-native.jsonl")
        sibling = native.with_name(native.name + ".zst")
        sibling.write_bytes(b"module import is checked before decompression")
        original.unlink()
        self.fixture.native = native
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"]["operator_gate"] = self.fixture.gate()
        self.context.write_text(json.dumps(metadata))

        def unavailable(name: str):
            self.assertEqual(name, "compression.zstd")
            raise ModuleNotFoundError(f"No module named {name}", name=name)

        with (
            patch.object(
                codex_native.importlib, "import_module", side_effect=unavailable
            ),
            self.assertRaisesRegex(ValueError, "compression.zstd") as error,
        ):
            subject._subject(metadata)
        self.assertIn(str(sibling), str(error.exception))

    def test_roots_drain_to_effect_plan_then_public_gate_never_success(self):
        self.fixture.add_outcome(second=True)
        self.configure(second=True)
        machine, _ = self.fixture.resume(second=True)
        self.assertEqual(machine.phase.value, "effect plan")
        self.assertEqual(machine.pointers.outcome_pending, ())
        status, output, error = self.public()
        self.assertEqual((status, error), (0, ""))
        self.assertFalse(
            next(
                json.loads(line)
                for line in output.splitlines()
                if line.startswith("{") and "product_success" in json.loads(line)
            )["product_success"]
        )
        self.assertIn(self.fixture.effect, self.native.output.read_text())
        self.assertEqual(
            self.fixture.ledger.read_bytes(), self.fixture.historical_bytes
        )
        metadata = json.loads(self.context.read_text())
        retained = metadata["protected_dispatch"]["envelope"]["outcome_accounting"]
        self.assertEqual(retained["rows"][0]["ref"], self.fixture.effect)
        self.assertIn(
            round_close.canonical_json(retained), self.native.output.read_text()
        )
        retained_ledger = json.loads(
            self.native.output.read_text()
            .split("## Cumulative outcome accounting\n\n```json\n", 1)[1]
            .split("```", 1)[0]
        )
        self.assertEqual(retained_ledger, retained)
        for tamper in ("context", "envelope"):
            with self.subTest(tamper=tamper):
                altered = json.loads(json.dumps(metadata))
                container = (
                    altered["terminal_owner"]
                    if tamper == "context"
                    else altered["protected_dispatch"]["envelope"]
                )
                container["outcome_accounting"]["rows"][0]["subject"] = (
                    "An unrelated claimed subject"
                )
                self.context.write_text(json.dumps(altered))
                with self.assertRaisesRegex(
                    ValueError, "instruction differs|cumulative outcome accounting"
                ):
                    subject.collect(self.context)
        self.context.write_text(json.dumps(metadata))

    def test_drained_root_accounting_values_and_proofs_bind_the_terminal_task(self):
        self.fixture.add_outcome(second=True)
        self.configure(second=True)
        original = json.loads(self.context.read_text())
        machine, summary = subject._subject(original)
        self.assertEqual(machine.pointers.entering_ref_accounting, ())
        task = subject.instruction(
            machine, summary["operator_gate_evidence"], summary["outcome_accounting"]
        )
        for field, value in (
            ("subject", "An unrelated claimed subject"),
            ("prior_cycle_count", 987),
            ("provenance", "An unsupported explanation"),
        ):
            with self.subTest(field=field):
                altered = json.loads(json.dumps(original))
                row = altered["terminal_owner"]["outcome_accounting"]["rows"][0]
                if field == "provenance":
                    row[field][0]["reason"] = value
                else:
                    row[field] = value
                changed_machine, changed = subject._subject(altered)
                self.assertEqual(changed_machine.pointers.entering_ref_accounting, ())
                self.assertNotEqual(
                    changed["outcome_accounting"], summary["outcome_accounting"]
                )
                changed_task = subject.instruction(
                    changed_machine,
                    changed["operator_gate_evidence"],
                    changed["outcome_accounting"],
                )
                self.assertNotEqual(changed_task, task)
                self.assertIn(str(value), changed_task)

    def test_arbitrary_stop_or_omitted_effect_cannot_launch(self):
        original = json.loads(self.context.read_text())
        for alteration, reason in (
            ({"stop": "operator gate"}, "context stop"),
            ({"outcomes": []}, "cardinality/digest"),
            ({"operator_gate": None}, "success requires"),
        ):
            with self.subTest(alteration=alteration):
                metadata = json.loads(json.dumps(original))
                metadata["terminal_owner"].update(alteration)
                with self.assertRaisesRegex(ValueError, reason):
                    subject._subject(metadata)

    def test_denied_unrelated_or_changed_native_permission_refuses(self):
        original = self.fixture.native.read_text()
        for key, value, reason in (
            ("role", "assistant", "native message"),
            ("text", "No, do not run it", "native message"),
            ("question", "What is the weather?", "native message"),
        ):
            with self.subTest(key=key):
                records = json.loads(original)
                if key == "role":
                    records[2]["payload"]["role"] = value
                else:
                    records[1 if key == "question" else 2]["payload"]["content"][0][
                        "text"
                    ] = value
                self.fixture.native.write_text(json.dumps(records))
                with self.assertRaisesRegex(ValueError, reason):
                    subject._subject(json.loads(self.context.read_text()))
        self.fixture.native.write_text(original)

    def test_false_success_or_missing_gate_adjudication_cannot_publish(self):
        self.native.result["state"] = "success"
        status, _, error = self.public()
        self.assertEqual(status, 1)
        self.assertIn("self-issued or contradictory verdict", error)
        self.assertFalse(self.native.output.exists())

    def test_later_native_user_input_is_bound_for_independent_scope_adjudication(self):
        rows = json.loads(self.fixture.native.read_text())
        rows.append(
            {
                "type": "response_item",
                "timestamp": "2026-01-01T03:00:00Z",
                "payload": {
                    "id": "later",
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": "Repair the toolkit; no further sweep is authorized.",
                        }
                    ],
                },
            }
        )
        self.fixture.native.write_text(json.dumps(rows))
        self.configure()
        status, _, error = self.public()
        self.assertEqual((status, error), (0, ""))
        ledger_gate = json.loads(
            self.native.output.read_text()
            .split("## Operator gate evidence\n\n```json\n", 1)[1]
            .split("```", 1)[0]
        )
        self.assertEqual(
            ledger_gate["subsequent_user_messages"][0]["payload"]["content"][0]["text"],
            "Repair the toolkit; no further sweep is authorized.",
        )

    def test_native_record_changing_during_read_cannot_bind_a_partial_transcript(self):
        from tools import codex_native

        original = codex_native.rows

        def racing(path):
            rows = original(path)
            path.write_text(path.read_text() + " ")
            return rows

        with (
            patch.object(codex_native, "rows", side_effect=racing),
            self.assertRaisesRegex(ValueError, "changed while being read"),
        ):
            subject._subject(json.loads(self.context.read_text()))

    def test_physical_report_aliases_preserve_the_same_gate_identity(self):
        destination = self.fixture.root / "docs/plumbrule"
        destination.mkdir()
        (self.fixture.root / "docs/audits").rename(destination / "audits")
        self.fixture.commit("move fixture reports to configured physical artifact root")
        metadata = json.loads(self.context.read_text())
        spec = metadata["terminal_owner"]
        spec["outcomes"] = [self.fixture.outcome.replace("docs/", "docs/plumbrule/", 1)]
        machine, _ = subject._subject(metadata)
        self.assertEqual(
            machine.pointers.target_open_refs, frozenset({self.fixture.effect})
        )
        self.assertEqual(machine.phase.value, "blocked")

    def test_unstarted_wrong_command_or_unbound_measurement_refuses(self):
        file = self.fixture.root / self.fixture.measurement
        original = json.loads(file.read_text())
        for field, value in (
            ("child_start_count", 0),
            ("child_start_count", True),
            ("command", ["echo", "unrelated"]),
            ("measurement_owner", "other"),
        ):
            with self.subTest(field=field, value=value):
                file.write_text(json.dumps({**original, field: value}))
                self.fixture.commit("tamper with fixture measurement evidence")
                metadata = json.loads(self.context.read_text())
                metadata["terminal_owner"]["operator_gate"] = self.fixture.gate()
                with self.assertRaisesRegex(ValueError, "consumed measurement"):
                    subject._subject(metadata)

    def test_a_later_permission_extension_is_not_an_attestable_stop(self):
        self.native.result["operator_gate"]["later_input_extends_authorization"] = True
        status, _, error = self.public()
        self.assertEqual(status, 1)
        self.assertIn("independent operator gate adjudication", error)
        self.assertFalse(self.native.output.exists())

    def test_unbound_permission_adjudication_cannot_publish(self):
        self.native.result.pop("operator_gate")
        status, _, error = self.public()
        self.assertEqual(status, 1)
        self.assertIn("independent operator gate adjudication", error)
        self.assertFalse(self.native.output.exists())


if __name__ == "__main__":
    unittest.main()
