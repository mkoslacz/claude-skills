"""Report proposals cannot acquire a final verdict through transcription."""

import copy
import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

from tests.claude_model_fixture import write_cache
from tests.report_authorship_fixture import signed_authorship
from tools import implementation_authorship as subject, report_preflight, round_close


CARD = "docs/impl-guides/guide.md#IMPL-1"
REPORT = f"""# Implementation Report — fixture

**Source:** `docs/impl-guides/guide.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/guide.md`
- **Previous verification-chain head:** `none`
- **Attempted card subset:** `{CARD}`

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `{CARD}` | implemented | named test exit 0 |

## Deviations
none

## Warnings
none

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `{CARD}`
- State: implemented
- Evidence: measured
- Next: verify
"""


class ImplementationAuthorshipTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.record = signed_authorship(REPORT, self.root)
        self.signed = subject.embed(REPORT, self.record)

    def errors(self, record):
        return "; ".join(subject.errors(subject.embed(REPORT, record)))

    def test_draft_only_report_is_refused_for_publication(self):
        draft = subject.embed(
            REPORT, {"schema": subject.SCHEMA, "drafter": self.record["drafter"]}
        )
        self.assertEqual(subject.errors(draft, require_signer=False), [])
        self.assertEqual(
            subject.errors(draft), ["REPORT_UNSIGNED_DRAFT: no recorded final signer"]
        )

    def test_signer_below_standard_promoted_is_refused(self):
        for tier, profile, model, effort in [
            ("economy", "default", "claude-haiku-5-5", "low"),
            ("standard", "default", "claude-sonnet-5-5", "xhigh"),
            ("standard", "promoted", "claude-sonnet-5-5", "xhigh"),
        ]:
            with self.subTest(tier=tier, profile=profile):
                record = copy.deepcopy(self.record)
                r = record["signer"]["resolution"]
                r.update(
                    tier=tier,
                    profile=profile,
                    resolved={"model": model, "effort": effort},
                    arguments={"model": model, "effort": effort},
                )
                self.assertIn("REPORT_SIGNER_BELOW_FLOOR", self.errors(record))

    def test_drafter_alias_is_refused(self):
        record = copy.deepcopy(self.record)
        r = record["drafter"]["resolution"]
        r["resolved"]["model"] = r["arguments"]["model"] = "sonnet"
        self.assertIn("CLAUDE_MODEL_ALIAS_REFUSED", self.errors(record))

    def test_drafter_unrecorded_effort_is_refused(self):
        for field in ("arguments", "resolved"):
            with self.subTest(field=field):
                record = copy.deepcopy(self.record)
                del record["drafter"]["resolution"][field]["effort"]
                self.assertIn("ROUTING_EXPLICIT_PAIR_REQUIRED", self.errors(record))

    def test_sonnet_medium_draft_and_opus_xhigh_signer_are_admitted(self):
        self.assertEqual(subject.errors(self.signed, recheck_native=True), [])
        self.assertEqual(
            self.record["drafter"]["resolution"]["arguments"],
            {"model": "claude-sonnet-5-5", "effort": "medium"},
        )
        self.assertEqual(
            self.record["signer"]["resolution"]["arguments"],
            {"model": "claude-opus-5-5", "effort": "xhigh"},
        )

    def test_drafter_cannot_set_an_outcome_the_signer_did_not_record(self):
        record = copy.deepcopy(self.record)
        record["decisions"]["card_outcomes"][CARD] = "blocked"
        self.assertIn("REPORT_UNSIGNED_CARD_OUTCOME", self.errors(record))
        del record["decisions"]["card_outcomes"][CARD]
        self.assertIn("REPORT_UNSIGNED_CARD_OUTCOME", self.errors(record))

    def test_signature_binds_judgment_fields_and_identity(self):
        for old, new in [
            ("none\n\n## Warnings", "accepted deviation\n\n## Warnings"),
            ("- State: implemented", "- State: blocked"),
            ("- Evidence: measured", "- Evidence: invented"),
            ("- **Source guide:**", "- **Other guide:**"),
        ]:
            with self.subTest(old=old):
                self.assertNotEqual(self.signed, self.signed.replace(old, new))
                self.assertIn(
                    "REPORT_SIGNATURE_STALE",
                    "; ".join(subject.errors(self.signed.replace(old, new))),
                )

    def test_native_receipt_pair_is_remeasured_before_publication(self):
        native = Path(self.record["signer"]["launch_receipt"]["native_record"])
        with native.open("a") as stream:
            stream.write(json.dumps({"type": "assistant", "message": "signed"}) + "\n")
        self.assertEqual(subject.errors(self.signed, recheck_native=True), [])
        native.write_text(native.read_text().replace("xhigh", "low"))
        self.assertEqual(
            subject.errors(self.signed, recheck_native=True),
            ["REPORT_LAUNCH_MISMATCH: native launch coordinates changed"],
        )

    def test_unsigned_decisions_and_same_session_signer_are_refused(self):
        record = copy.deepcopy(self.record)
        del record["signer"]
        self.assertIn(
            "REPORT_UNSIGNED_DECISIONS",
            "; ".join(
                subject.errors(subject.embed(REPORT, record), require_signer=False)
            ),
        )
        record = copy.deepcopy(self.record)
        record["signer"]["launch_receipt"]["no_history_run_id"] = "report-drafter"
        self.assertIn("REPORT_SIGNER_SESSION", self.errors(record))

    def test_draft_preflight_validates_author_without_demanding_signature(self):
        draft = subject.embed(
            REPORT, {"schema": subject.SCHEMA, "drafter": self.record["drafter"]}
        )
        self.assertEqual(
            report_preflight.draft_errors(
                draft, artifact_path="docs/impl-guides/report.md", role="implementation"
            ),
            [],
        )
        broken = draft.replace('"effort":"medium"', '"effort":null')
        self.assertIn(
            "ROUTING_EXPLICIT_PAIR_REQUIRED",
            "; ".join(
                report_preflight.draft_errors(
                    broken,
                    artifact_path="docs/impl-guides/report.md",
                    role="implementation",
                )
            ),
        )

    def test_report_route_cli_records_canonical_pair_and_operator_reason(self):
        cache = write_cache(self.root / "catalogue.json")
        out = io.StringIO()
        with redirect_stdout(out):
            code = round_close.main(
                [
                    "report-route",
                    "--role",
                    "drafter",
                    "--runtime",
                    "claude-code",
                    "--catalogue",
                    str(cache),
                ]
            )
        r = json.loads(out.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(
            r["arguments"], {"model": "claude-sonnet-5-5", "effort": "medium"}
        )
        self.assertEqual(r["authority"], "evidence-only")
        self.assertTrue(
            r["reason"].startswith("Mateusz, 2026-10-08 chose Sonnet medium:")
        )

    def test_report_effort_is_calibrated_without_changing_the_card_alternative(self):
        from tools import launch_preconditions, wave_driver

        contract = launch_preconditions.read_runtime_contract()
        cache = write_cache(self.root / "catalogue.json")
        self.assertEqual(
            wave_driver.resolve_launch_pair(
                "economy",
                "default",
                toolkit=Path(__file__).resolve().parents[1],
                alternative=True,
            ),
            ("claude-sonnet-5-5", "low"),
        )
        changed = contract.replace(
            "report drafter effort `medium`", "report drafter effort `high`"
        )
        route = subject.resolve_route(
            "drafter", "claude-code", catalogue=cache, contract=changed
        )
        self.assertEqual(
            route["resolved"], {"model": "claude-sonnet-5-5", "effort": "high"}
        )
        listing = json.loads(cache.read_text())
        sonnet = next(
            m
            for m in listing["catalog"]["config"]["models"]
            if m["id"] == "claude-sonnet-5-5"
        )
        sonnet["thinking"]["effort_options"] = [{"id": "medium"}]
        cache.write_text(json.dumps(listing))
        self.assertEqual(
            subject.resolve_route("drafter", "claude-code", catalogue=cache)[
                "arguments"
            ],
            {"model": "claude-sonnet-5-5", "effort": "medium"},
        )
        record = copy.deepcopy(self.record)
        r = record["drafter"]["resolution"]
        r["resolved"]["effort"] = r["arguments"]["effort"] = "low"
        self.assertEqual(
            self.errors(record),
            "REPORT_DRAFTER_CALIBRATION: model/effort does not resolve to the declared rung",
        )

    def test_report_author_requires_both_mechanical_gates_before_signing(self):
        for args in (
            ["init", "-q"],
            ["config", "user.name", "Fixture"],
            ["config", "user.email", "fixture@example.test"],
            ["commit", "--allow-empty", "-qm", "base"],
        ):
            subprocess.run(
                ["git", *args], cwd=self.root, check=True, capture_output=True
            )
        target = "docs/impl-guides/report.md"
        (self.root / target).parent.mkdir(parents=True)
        draft = subject.embed(
            REPORT, {"schema": subject.SCHEMA, "drafter": self.record["drafter"]}
        )
        (self.root / "draft.md").write_text(draft)
        signer = self.record["signer"]
        (self.root / "resolution.json").write_text(json.dumps(signer["resolution"]))
        (self.root / "decisions.json").write_text(json.dumps(self.record["decisions"]))
        options = {
            "role": "signer",
            "resolution": self.root / "resolution.json",
            "native": Path(signer["launch_receipt"]["native_record"]),
            "root": self.root,
            "draft": self.root / "draft.md",
            "artifact_path": target,
            "decisions": self.root / "decisions.json",
        }
        original = round_close.run_step
        seen = []

        def gate(step, argv, **kwargs):
            if step == "report/finding-guard":
                self.assertEqual((self.root / target).read_text(), draft)
                seen.append(argv)
                return "finding guard: ok"
            return original(step, argv, **kwargs)

        with patch.object(round_close, "run_step", side_effect=gate):
            result = round_close.report_author(**options)
        self.assertEqual(len(seen), 1)
        self.assertEqual(
            seen[0][-5:],
            ["check", "--root", str(self.root.resolve()), "--base", "HEAD"],
        )
        self.assertEqual(subject.errors(subject.embed(REPORT, result)), [])
        self.assertFalse((self.root / target).exists())

        def refused_gate(step, argv, **kwargs):
            if step == "report/finding-guard":
                raise round_close.RoundCloseError("finding guard failed")
            return original(step, argv, **kwargs)

        with (
            patch.object(
                round_close,
                "run_step",
                side_effect=refused_gate,
            ),
            self.assertRaisesRegex(round_close.RoundCloseError, "finding guard failed"),
        ):
            round_close.report_author(**options)
        self.assertFalse((self.root / target).exists())
        (self.root / "draft.md").write_text(
            draft.replace("- Scope:", "- Missing scope:")
        )
        with patch.object(round_close, "run_step") as run:
            with self.assertRaisesRegex(round_close.RoundCloseError, "preflight"):
                round_close.report_author(**options)
            self.assertEqual(
                [
                    call
                    for call in run.call_args_list
                    if call.args[0] == "report/finding-guard"
                ],
                [],
            )

    def test_report_author_computes_the_signed_digest(self):
        for args in (
            ["init", "-q"],
            ["config", "user.name", "Fixture"],
            ["config", "user.email", "fixture@example.test"],
            ["commit", "--allow-empty", "-qm", "base"],
        ):
            subprocess.run(
                ["git", *args], cwd=self.root, check=True, capture_output=True
            )
        (self.root / "docs/impl-guides").mkdir(parents=True)
        cache = write_cache(self.root / "catalogue.json")

        def cli(args):
            output = io.StringIO()
            with redirect_stdout(output):
                status = round_close.main(args)
            self.assertEqual(0, status, output.getvalue())
            return json.loads(output.getvalue())

        def launch_material(role):
            resolution = cli(
                [
                    "report-route",
                    "--role",
                    role,
                    "--runtime",
                    "claude-code",
                    "--catalogue",
                    str(cache),
                ]
            )
            resolution_path = self.root / f"{role}-resolution.json"
            resolution_path.write_text(json.dumps(resolution))
            native = self.root / f"{role}-native.jsonl"
            native.write_text(
                json.dumps(
                    {
                        "type": "system",
                        "subtype": "init",
                        "agentId": f"report-{role}",
                        "timestamp": datetime.now(UTC).isoformat(),
                        **resolution["arguments"],
                    }
                )
                + "\n"
            )
            return resolution_path, native

        def drafter_author():
            resolution_path, native = launch_material("drafter")
            return cli(
                [
                    "report-author",
                    "--role",
                    "drafter",
                    "--resolution",
                    str(resolution_path),
                    "--native",
                    str(native),
                    "--root",
                    str(self.root),
                ]
            )

        drafter = drafter_author()
        draft = subject.embed(REPORT, drafter)
        draft_path = self.root / "draft.md"
        draft_path.write_text(draft)
        signer_resolution, signer_native = launch_material("signer")
        decisions = {
            "signer_run_id": "report-signer",
            "card_outcomes": subject.card_outcomes(draft),
        }
        decisions_path = self.root / "decisions.json"
        decisions_path.write_text(json.dumps(decisions))
        original = round_close.run_step

        def gate(step, argv, **kwargs):
            if step == "report/finding-guard":
                return "finding guard: ok"
            return original(step, argv, **kwargs)

        with patch.object(round_close, "run_step", side_effect=gate):
            signed_record = cli(
                [
                    "report-author",
                    "--role",
                    "signer",
                    "--resolution",
                    str(signer_resolution),
                    "--native",
                    str(signer_native),
                    "--root",
                    str(self.root),
                    "--draft",
                    str(draft_path),
                    "--artifact-path",
                    "docs/impl-guides/report.md",
                    "--decisions",
                    str(decisions_path),
                ]
            )
        signed = subject.embed(draft, signed_record)
        signed_payload = subject.payload(signed)
        self.assertIsNotNone(signed_payload)
        self.assertEqual(
            subject.content_digest(draft),
            signed_payload["decisions"]["report_sha256"],
        )
        self.assertEqual(subject.errors(signed, recheck_native=True), [])
        with self.assertRaisesRegex(subject.AuthorshipError, "REPORT_SIGNATURE_STALE"):
            subject.sign(
                draft,
                author=signed_record["signer"],
                decisions={**decisions, "report_sha256": "0" * 64},
                admission=signed_record["admission"],
            )

    def test_staged_gate_reads_unsigned_index_blob_not_signed_worktree(self):
        from tests.test_report_content_contract_2 import (
            ImplementationAuthorshipBindingTests,
        )

        for args in (
            ["init", "-q"],
            ["config", "user.name", "Fixture"],
            ["config", "user.email", "fixture@example.test"],
            ["commit", "--allow-empty", "-qm", "base"],
        ):
            subprocess.run(
                ["git", *args], cwd=self.root, check=True, capture_output=True
            )
        relative = "docs/impl-guides/report.md"
        path = self.root / relative
        path.parent.mkdir(parents=True)
        path.write_text(
            subject.embed(
                REPORT, {"schema": subject.SCHEMA, "drafter": self.record["drafter"]}
            )
        )
        subprocess.run(["git", "add", relative], cwd=self.root, check=True)
        path.write_text(self.signed)
        env = {
            "LIFECYCLE_GATE_TARGET_ROOT": str(self.root),
            "LIFECYCLE_GATE_STAGED_PATHS": json.dumps([relative]),
        }
        with patch.dict(os.environ, env):
            with self.assertRaisesRegex(AssertionError, "REPORT_UNSIGNED_DRAFT"):
                ImplementationAuthorshipBindingTests().test_new_implementation_reports_require_a_final_signer()
            subprocess.run(["git", "add", relative], cwd=self.root, check=True)
            ImplementationAuthorshipBindingTests().test_new_implementation_reports_require_a_final_signer()

    def test_codex_authors_keep_the_existing_stronger_final_floor(self):
        from tests.test_launch_preconditions import model_catalogue_fixture

        catalogue = self.root / "codex.json"
        catalogue.write_text(
            json.dumps(
                {
                    "status": "ready",
                    "version": "codex-cli 0.159.2",
                    "catalogue": model_catalogue_fixture(),
                }
            )
        )
        record = copy.deepcopy(self.record)
        for role, pair in (
            ("drafter", ("gpt-6-luna", "max")),
            ("signer", ("gpt-6-astra", "ultra")),
        ):
            route = subject.resolve_route(role, "codex", catalogue=catalogue)
            self.assertEqual(tuple(route["resolved"].values()), pair)
            native = self.root / f"codex-{role}.jsonl"
            native.write_text(
                "\n".join(
                    json.dumps(row)
                    for row in [
                        {"type": "session_meta", "payload": {"id": f"report-{role}"}},
                        {
                            "type": "turn_context",
                            "timestamp": datetime.now(UTC).isoformat(),
                            "payload": {"model": pair[0], "effort": pair[1]},
                        },
                    ]
                )
                + "\n"
            )
            record[role] = subject.record_author(role, route, native)
        self.assertEqual(
            subject.errors(subject.embed(REPORT, record), recheck_native=True), []
        )
        record["signer"]["resolution"].update(tier="standard", profile="promoted")
        self.assertIn("REPORT_SIGNER_BELOW_FLOOR", self.errors(record))

    def _history_repository(self, root):
        root.mkdir(parents=True, exist_ok=True)
        for args in (
            ["init", "-q"],
            ["config", "user.name", "Fixture"],
            ["config", "user.email", "fixture@example.test"],
        ):
            subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
        contract = root / "references/runtime-execution.md"
        contract.parent.mkdir(parents=True)
        contract.write_text(subject.routes.read_runtime_contract())
        subprocess.run(
            ["git", "add", "references/runtime-execution.md"],
            cwd=root,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["git", "commit", "-qm", "runtime contract"],
            cwd=root,
            check=True,
            capture_output=True,
        )
        return contract

    def _history_commit(self, root, path, message):
        subprocess.run(["git", "add", path], cwd=root, check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-qm", message],
            cwd=root,
            check=True,
            capture_output=True,
        )

    def test_a_head_correction_successor_keeps_its_predecessors_authorship(self):
        history = self.root / "history"
        self._history_repository(history)
        legacy_path = "docs/impl-guides/legacy.md"
        signed_path = "docs/impl-guides/signed.md"
        successor_legacy = "docs/impl-guides/legacy-corrected.md"
        successor_signed = "docs/impl-guides/signed-corrected.md"
        (history / "docs/impl-guides").mkdir(parents=True)

        def correction(text, old_path, new_head):
            changed = text.replace(
                "**Source:** `docs/impl-guides/guide.md`, `none`",
                f"**Source:** `docs/impl-guides/guide.md`, `{new_head}`",
            ).replace(
                "- **Previous verification-chain head:** `none`",
                f"- **Previous verification-chain head:** `{new_head}`",
            )
            return (
                changed
                + f"\n## Superseded report\n\nThis report supersedes `{old_path}`\n"
            )

        legacy = REPORT
        (history / legacy_path).write_text(legacy)
        self._history_commit(history, legacy_path, "legacy report")
        legacy_successor = correction(legacy, legacy_path, "b" * 40)
        self.assertEqual(
            [],
            subject.errors(
                legacy_successor,
                root=history,
                artifact_path=successor_legacy,
            ),
        )

        signed = subject.embed(REPORT, signed_authorship(REPORT, self.root))
        (history / signed_path).write_text(signed)
        self._history_commit(history, signed_path, "signed report")
        signed_successor = correction(signed, signed_path, "c" * 40)
        self.assertEqual(
            [],
            subject.errors(
                signed_successor,
                root=history,
                artifact_path=successor_signed,
            ),
        )
        altered = signed_successor.replace("named test exit 0", "changed evidence")
        self.assertIn(
            "REPORT_SIGNATURE_STALE",
            "; ".join(
                subject.errors(
                    altered,
                    root=history,
                    artifact_path=successor_signed,
                )
            ),
        )

    def test_a_committed_signed_report_survives_a_later_calibration_change(self):
        history = self.root / "history"
        contract = self._history_repository(history)
        report_path = "docs/impl-guides/committed.md"
        (history / report_path).parent.mkdir(parents=True)
        signed = subject.embed(REPORT, signed_authorship(REPORT, self.root))
        (history / report_path).write_text(signed)
        self._history_commit(history, report_path, "signed report")
        changed = contract.read_text().replace(
            "report drafter effort `medium`", "report drafter effort `high`"
        )
        self.assertNotEqual(contract.read_text(), changed)
        contract.write_text(changed)
        subprocess.run(
            ["git", "add", "references/runtime-execution.md"],
            cwd=history,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["git", "commit", "-qm", "calibration change"],
            cwd=history,
            check=True,
            capture_output=True,
        )
        self.assertEqual(
            [], subject.errors(signed, root=history, artifact_path=report_path)
        )

        staged_path = "docs/impl-guides/staged-old-calibration.md"
        (history / staged_path).write_text(signed)
        subprocess.run(
            ["git", "add", staged_path],
            cwd=history,
            check=True,
            capture_output=True,
        )
        self.assertIn(
            "REPORT_DRAFTER_CALIBRATION",
            "; ".join(subject.errors(signed, root=history, artifact_path=staged_path)),
        )

    def test_a_signer_above_the_floor_is_admitted(self):
        record = copy.deepcopy(self.record)
        resolution = copy.deepcopy(record["signer"]["resolution"])
        resolution["resolved"] = {"model": "claude-opus-5-5", "effort": "max"}
        resolution["arguments"] = {"model": "claude-opus-5-5", "effort": "max"}
        native = self.root / "signer-max.jsonl"
        native.write_text(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": "report-signer-max",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "model": "claude-opus-5-5",
                    "effort": "max",
                }
            )
            + "\n"
        )
        record["signer"] = subject.record_author("signer", resolution, native)
        record["decisions"]["signer_run_id"] = record["signer"]["launch_receipt"][
            "no_history_run_id"
        ]
        self.assertEqual(
            {"tier": "high", "profile": "default"},
            record["signer"]["resolution"]["placement"],
        )
        self.assertEqual(subject.errors(subject.embed(REPORT, record)), [])

    def test_an_unindexable_signer_rung_is_a_named_refusal(self):
        record = copy.deepcopy(self.record)
        resolution = record["signer"]["resolution"]
        resolution["tier"], resolution["profile"] = "high", "promoted"
        self.assertIn("REPORT_AUTHORSHIP_ROUTE", self.errors(record))

    def test_catalogue_must_be_fresh_at_the_native_launch(self):
        record = copy.deepcopy(self.record)
        record["drafter"]["launch_receipt"]["issued_at"] = "2099-01-01T00:00:00Z"
        self.assertIn("CLAUDE_CATALOGUE_STALE", self.errors(record))

    def test_signature_and_generated_cost_receipt_do_not_invalidate_each_other(self):
        from tools.durable_projection import artifact_content_digest, _receipt_fences

        with_cost = report_preflight.bind_cost_receipt(
            REPORT,
            artifact_path="docs/impl-guides/report.md",
            cost={
                "artifact_commit": "a" * 40,
                "events": [{"id": "draft", "kind": "close"}],
                "local": {
                    name: {"value": 1, "provenance": "measurement"}
                    for name in ("context_bytes", "prompt_bytes", "wall_clock_seconds")
                },
            },
        )
        signed = subject.embed(with_cost, self.record)
        self.assertEqual(subject.errors(signed), [])
        receipt = json.loads(_receipt_fences(signed)[0].group("body"))
        self.assertEqual(receipt["artifact_sha256"], artifact_content_digest(signed))
        self.assertEqual(
            report_preflight.draft_errors(
                signed,
                artifact_path="docs/impl-guides/report.md",
                role="implementation",
                require_cost_receipt=True,
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
