"""Report proposals cannot acquire a final verdict through transcription."""

import copy
import hashlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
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


#: A signed single-author record: its one author signs, and no drafter is recorded.
ONE_AUTHOR_FIELDS = {"schema", "signer", "decisions", "admission", "contract"}


def report_of(*outcomes):
    """REPORT widened to one card per outcome; card N is `IMPL-N` of the same guide."""
    cards = [f"docs/impl-guides/guide.md#IMPL-{n}" for n in range(1, len(outcomes) + 1)]
    return (
        REPORT.replace(
            f"`{CARD}`\n\n## Card results",
            ", ".join(f"`{c}`" for c in cards) + "\n\n## Card results",
        )
        .replace(
            f"| `{CARD}` | implemented | named test exit 0 |",
            "\n".join(
                f"| `{c}` | {o} | named test exit 0 |"
                for c, o in zip(cards, outcomes, strict=True)
            ),
        )
        .replace(f"- Scope: `{CARD}`", "- Scope: " + ", ".join(f"`{c}`" for c in cards))
    )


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
        # Outside the single-author class: a third card keeps the promoted floor.
        report = report_of("implemented", "implemented", "implemented")
        base = self.root / "three-cards"
        base.mkdir()
        three = signed_authorship(report, base)
        for tier, profile, model, effort in [
            ("economy", "default", "claude-haiku-5-5", "low"),
            ("standard", "default", "claude-sonnet-5-5", "high"),
            ("standard", "promoted", "claude-sonnet-5-5", "high"),
        ]:
            with self.subTest(tier=tier, profile=profile):
                record = copy.deepcopy(three)
                r = record["signer"]["resolution"]
                r.update(
                    tier=tier,
                    profile=profile,
                    resolved={"model": model, "effort": effort},
                    arguments={"model": model, "effort": effort},
                )
                self.assertIn(
                    "REPORT_SIGNER_BELOW_FLOOR",
                    "; ".join(subject.errors(subject.embed(report, record))),
                )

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

    def test_sonnet_medium_draft_and_opus_high_signer_are_admitted(self):
        self.assertEqual(subject.errors(self.signed, recheck_native=True), [])
        self.assertEqual(
            self.record["drafter"]["resolution"]["arguments"],
            {"model": "claude-sonnet-5-5", "effort": "medium"},
        )
        self.assertEqual(
            self.record["signer"]["resolution"]["arguments"],
            {"model": "claude-opus-5-5", "effort": "high"},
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
        native.write_text(native.read_text().replace('"high"', '"low"'))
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
        # Readiness reads the report's guide from committed history, as resume does.
        (self.root / "docs/impl-guides").mkdir(parents=True)
        (self.root / "docs/impl-guides/guide.md").write_text("### IMPL-1: first\n")
        for args in (
            ["init", "-q"],
            ["config", "user.name", "Fixture"],
            ["config", "user.email", "fixture@example.test"],
            ["add", "docs/impl-guides/guide.md"],
            ["commit", "-qm", "base"],
        ):
            subprocess.run(
                ["git", *args], cwd=self.root, check=True, capture_output=True
            )
        target = "docs/impl-guides/report.md"
        draft = subject.embed(
            REPORT, {"schema": subject.SCHEMA, "drafter": self.record["drafter"]}
        )
        (self.root / "draft.md").write_text(draft)
        signer = self.record["signer"]
        (self.root / "resolution.json").write_text(json.dumps(signer["resolution"]))
        (self.root / "decisions.json").write_text(json.dumps(self.record["decisions"]))
        readings = self.root / "readings.json"
        reading = {"card": CARD, "command": "named test", "result": "exit 0"}
        readings.write_text(json.dumps([reading]))
        options = {
            "role": "signer",
            "resolution": self.root / "resolution.json",
            "native": Path(signer["launch_receipt"]["native_record"]),
            "root": self.root,
            "draft": self.root / "draft.md",
            "artifact_path": target,
            "decisions": self.root / "decisions.json",
            "required_readings": readings,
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
        # OP-26: the signer requires every attempted card's reading in the draft.
        (self.root / "draft.md").write_text(draft)
        launched = len(seen)
        for name, required, refusal in (
            ("absent", None, "REPORT_SIGNER_READINGS"),
            (
                "missing",
                [{**reading, "result": "exit 1"}],
                f"missing required recording for {CARD}: named test",
            ),
        ):
            with (
                self.subTest(readings=name),
                patch.object(round_close, "run_step", side_effect=gate),
            ):
                if required is not None:
                    readings.write_text(json.dumps(required))
                with self.assertRaisesRegex(round_close.RoundCloseError, refusal):
                    round_close.report_author(
                        **{**options, "required_readings": required and readings}
                    )
        self.assertEqual(launched, len(seen), "a refused signer reaches no guard")
        self.assertFalse((self.root / target).exists())

    def test_report_author_computes_the_signed_digest(self):
        from tests.test_round_close import RoundCloseReportCommandTests

        # A guide committed in its own repository, with the report template's facts.
        fixture = RoundCloseReportCommandTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        artifact = fixture.output.relative_to(fixture.root).as_posix()
        facts = fixture.facts()
        rendered = round_close.render_report(fixture.template, fixture.guide, facts)
        cache = write_cache(self.root / "catalogue.json")

        def cli(args, *, status=0):
            output, errors = io.StringIO(), io.StringIO()
            with redirect_stdout(output), redirect_stderr(errors):
                observed = round_close.main(args)
            self.assertEqual(status, observed, errors.getvalue())
            return json.loads(output.getvalue()) if status == 0 else errors.getvalue()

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

        def author(role, *signer, status=0):
            resolution_path, native = launch_material(role)
            return cli(
                [
                    "report-author",
                    "--role",
                    role,
                    "--resolution",
                    str(resolution_path),
                    "--native",
                    str(native),
                    "--root",
                    str(fixture.root),
                    *signer,
                ],
                status=status,
            )

        draft = subject.embed(rendered, author("drafter"))
        draft_path = self.root / "draft.md"
        draft_path.write_text(draft)
        decisions = {
            "signer_run_id": "report-signer",
            "card_outcomes": subject.card_outcomes(draft),
        }
        decisions_path = self.root / "decisions.json"
        readings_path = self.root / "readings.json"
        readings_path.write_text("[]")
        signer = [
            "--draft",
            str(draft_path),
            "--artifact-path",
            artifact,
            "--decisions",
            str(decisions_path),
            "--required-readings",
            str(readings_path),
        ]
        original = round_close.run_step

        def gate(step, argv, **kwargs):
            if step == "report/finding-guard":
                return "finding guard: ok"
            if step == "report/gate":
                return "chore: report\n" + "c" * 40
            return original(step, argv, **kwargs)

        with patch.object(round_close, "run_step", side_effect=gate):
            decisions_path.write_text(
                json.dumps({**decisions, "report_sha256": "0" * 64})
            )
            self.assertEqual(
                "round close blocked: REPORT_SIGNATURE_STALE: supplied report digest differs\n",
                author("signer", *signer, status=1),
            )
            # No hand-computed digest: the signer binds the one sign() computes.
            decisions_path.write_text(json.dumps(decisions))
            signed_record = author("signer", *signer)
            facts_path = self.root / "facts.json"
            facts_path.write_text(json.dumps({**facts, "authorship": signed_record}))
            published = cli(
                [
                    "report",
                    "--root",
                    str(fixture.root),
                    "--guide",
                    str(fixture.guide),
                    "--facts",
                    str(facts_path),
                    "--output",
                    str(fixture.output),
                    "--message-file",
                    str(fixture.message),
                    "--capture-base",
                    fixture.base,
                    "--capture-output",
                    str(fixture.capture_output),
                ]
            )
        self.assertEqual(artifact, published["report"])
        report = fixture.output.read_text()
        signed_payload = subject.payload(report)
        self.assertIsNotNone(signed_payload)
        self.assertEqual(
            subject.content_digest(draft),
            signed_payload["decisions"]["report_sha256"],
        )
        self.assertEqual(subject.errors(report, recheck_native=True), [])
        # A supplied digest is admitted when it is the one sign() computes.
        resigned = subject.payload(
            subject.sign(
                draft,
                author=signed_record["signer"],
                decisions={
                    **decisions,
                    "report_sha256": subject.content_digest(draft),
                },
                admission=signed_record["admission"],
            )
        )
        self.assertIsNotNone(resigned)
        self.assertEqual(
            subject.content_digest(draft), resigned["decisions"]["report_sha256"]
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
            ("signer", ("gpt-6.1-sol", "ultra")),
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
        # A three-card report is outside the single-author class: the floor holds.
        three = report_of("implemented", "implemented", "implemented")
        self.assertIn(
            "REPORT_SIGNER_BELOW_FLOOR",
            "; ".join(subject.errors(subject.embed(three, record))),
        )

    def test_multi_card_report_route_cli_resolves_codex_signer_to_sol(self):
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
        report = self.root / "report.md"
        report.write_text(
            report_of("implemented", "implemented", "implemented"),
            encoding="utf-8",
        )
        output = io.StringIO()
        with redirect_stdout(output):
            code = round_close.main(
                [
                    "report-route",
                    "--role",
                    "signer",
                    "--runtime",
                    "codex",
                    "--catalogue",
                    str(catalogue),
                    "--report",
                    str(report),
                ]
            )
        self.assertEqual(0, code)
        self.assertEqual(
            {"model": "gpt-6.1-sol", "reasoning_effort": "ultra"},
            json.loads(output.getvalue())["arguments"],
        )

    def _history_repository(self, root, *, with_contract=True):
        root.mkdir(parents=True, exist_ok=True)
        for args in (
            ["init", "-q"],
            ["config", "user.name", "Fixture"],
            ["config", "user.email", "fixture@example.test"],
        ):
            subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
        if not with_contract:
            return None  # A consumer repository: the contract is the toolkit's.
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

    def test_authorship_subject_names_the_canonical_supersession_ending(self):
        root = self.root / "supersession"
        self._history_repository(root, with_contract=False)
        old = "docs/impl-guides/old.md"
        new = "docs/impl-guides/new.md"
        (root / "docs/impl-guides").mkdir(parents=True)
        (root / old).write_text("# Earlier implementation report\n")
        self._history_commit(root, old, "earlier report")
        successor = (
            "# Implementation report\n\n## Superseded report\n\n"
            f"This report supersedes `{old}`\n"
        )

        with self.assertRaises(subject.AuthorshipError) as raised:
            subject._authorship_subject(successor, root, new)
        self.assertIn(
            "for the same delivery round and attempted card subset",
            str(raised.exception),
        )

    def test_a_head_correction_successor_keeps_its_predecessors_authorship(self):
        from tests.test_report_content_contract_2 import (
            ImplementationAuthorshipBindingTests,
        )

        guide = "docs/impl-guides/guide.md"
        other = "docs/impl-guides/other-verify-report-20260101-1000.md"
        old = "docs/impl-guides/guide-impl-report-20260101-1100.md"
        new = "docs/impl-guides/guide-impl-report-20260101-1200.md"
        # The attempt named another guide's verification where its own head belongs.
        wrong = (
            REPORT.replace(", `none`", f", `{other}`")
            .replace("chain head:** `none`", f"chain head:** `{other}`")
            .replace("**Source:**", "**Delivery round:** 1 of 5\n**Source:**", 1)
        )

        def staged_reader(root):
            env = {
                "LIFECYCLE_GATE_TARGET_ROOT": str(root),
                "LIFECYCLE_GATE_STAGED_PATHS": json.dumps([new]),
            }
            with patch.dict(os.environ, env):
                ImplementationAuthorshipBindingTests().test_new_implementation_reports_require_a_final_signer()

        # A consumer repository's history carries no runtime contract.
        for with_contract in (True, False):
            for signed in (False, True):
                with self.subTest(with_contract=with_contract, signed=signed):
                    root = self.root / f"history-{with_contract}-{signed}"
                    self._history_repository(root, with_contract=with_contract)
                    (root / "docs/impl-guides").mkdir(parents=True)
                    (root / guide).write_text("### IMPL-1: first\n\ntext\n")
                    (root / other).write_text(
                        "**Source:** `docs/impl-guides/other.md`, "
                        "`docs/impl-guides/other-impl-report-20260101-0900.md`, "
                        "`none`\n"
                    )
                    natives = self.root / f"natives-{with_contract}-{signed}"
                    natives.mkdir()
                    text = (
                        subject.embed(wrong, signed_authorship(wrong, natives))
                        if signed
                        else wrong
                    )
                    (root / old).write_text(text)
                    self._history_commit(root, "docs", "first attempt")
                    round_close.correct_head(root=root, report=old, output=root / new)
                    successor = (root / new).read_text()
                    self.assertEqual(
                        [], subject.errors(successor, root=root, artifact_path=new)
                    )
                    subprocess.run(["git", "add", new], cwd=root, check=True)
                    staged_reader(root)
                    (root / new).write_text(
                        successor.replace("named test exit 0", "changed evidence")
                    )
                    subprocess.run(["git", "add", new], cwd=root, check=True)
                    # One implemented card is the single-author class: unsigned, it
                    # lacks its one author, never a drafter.
                    with self.assertRaisesRegex(
                        AssertionError,
                        "REPORT_SIGNATURE_STALE" if signed else "REPORT_UNSIGNED_DRAFT",
                    ):
                        staged_reader(root)
                    # Committed authorship was read natively when it was admitted.
                    (root / new).write_text(successor)
                    subprocess.run(["git", "add", new], cwd=root, check=True)
                    for native in natives.glob("*-launch.jsonl"):
                        native.unlink()
                    staged_reader(root)

    def test_a_committed_signed_report_survives_a_later_calibration_change(self):
        report_path = "docs/impl-guides/committed.md"
        staged_path = "docs/impl-guides/staged-old-calibration.md"
        # Three cards keep the promoted signer floor the `floor` edit moves.
        three = report_of("implemented", "implemented", "implemented")
        base = self.root / "three-cards-history"
        base.mkdir()
        signed = subject.embed(three, signed_authorship(three, base))
        live = subject.routes.read_runtime_contract()
        reason = next(
            line
            for line in live.splitlines()
            if line.startswith("**Report drafter reason:** ")
        )
        edits = {
            "calibration": (
                live.replace(
                    "report drafter effort `medium`", "report drafter effort `high`"
                ),
                "REPORT_DRAFTER_CALIBRATION",
            ),
            "reason": (
                live.replace(reason, "**Report drafter reason:** Another operator."),
                "REPORT_DRAFTER_CALIBRATION",
            ),
            "floor": (
                live.replace(
                    "| `claude-code` | `standard` | `promoted` |",
                    "| `claude-code` | `high` | `default` |",
                ),
                "REPORT_SIGNER_BELOW_FLOOR",
            ),
            "signer effort": (
                live.replace("; report signer effort `high`", ""),
                "REPORT_SIGNER_BELOW_FLOOR",
            ),
        }
        for edit, (changed, refusal) in edits.items():
            with self.subTest(edit=edit):
                self.assertNotEqual(live, changed)
                history = self.root / f"history-{edit}"
                contract = self._history_repository(history)
                (history / report_path).parent.mkdir(parents=True)
                (history / report_path).write_text(signed)
                self._history_commit(history, report_path, "signed report")
                contract.write_text(changed)
                self._history_commit(
                    history, "references/runtime-execution.md", f"{edit} change"
                )
                self.assertEqual(
                    [], subject.errors(signed, root=history, artifact_path=report_path)
                )
                (history / staged_path).write_text(signed)
                subprocess.run(
                    ["git", "add", staged_path],
                    cwd=history,
                    check=True,
                    capture_output=True,
                )
                self.assertIn(
                    refusal,
                    "; ".join(
                        subject.errors(signed, root=history, artifact_path=staged_path)
                    ),
                )

    def test_preflight_admits_a_head_correction_successor_of_a_signed_report(self):
        # OP-38: preflight judged the successor's own bytes against the signature
        # its predecessor recorded, so a proven head correction read as stale.
        guide = "docs/impl-guides/guide.md"
        other = "docs/impl-guides/other-verify-report-20260101-1000.md"
        old = "docs/impl-guides/guide-impl-report-20260101-1100.md"
        new = "docs/impl-guides/guide-impl-report-20260101-1200.md"
        wrong = (
            REPORT.replace(", `none`", f", `{other}`")
            .replace("chain head:** `none`", f"chain head:** `{other}`")
            .replace("**Source:**", "**Delivery round:** 1 of 5\n**Source:**", 1)
        )
        for with_contract in (True, False):
            with self.subTest(with_contract=with_contract):
                root = self.root / f"preflight-{with_contract}"
                self._history_repository(root, with_contract=with_contract)
                (root / "docs/impl-guides").mkdir(parents=True)
                (root / guide).write_text("### IMPL-1: first\n\ntext\n")
                (root / other).write_text(
                    "**Source:** `docs/impl-guides/other.md`, "
                    "`docs/impl-guides/other-impl-report-20260101-0900.md`, `none`\n"
                )
                natives = self.root / f"preflight-natives-{with_contract}"
                natives.mkdir()
                (root / old).write_text(
                    subject.embed(wrong, signed_authorship(wrong, natives))
                )
                self._history_commit(root, "docs", "first attempt")
                round_close.correct_head(root=root, report=old, output=root / new)
                successor = (root / new).read_text()

                def preflight(text, root=root):
                    return report_preflight.draft_errors(
                        text, artifact_path=new, role="implementation", root=root
                    )

                self.assertEqual([], preflight(successor))
                self.assertEqual(
                    "REPORT_SIGNATURE_STALE: report differs from signed decisions",
                    preflight(
                        successor.replace("named test exit 0", "changed evidence")
                    )[0],
                )

    def test_preflight_admits_a_supplement_successor_of_a_signed_report(self):
        # A correct-supplement successor copies its predecessor's signed
        # authorship byte for byte, so preflight reads that predecessor's
        # subject; any other edit to the successor still reads as stale.
        guide = "docs/impl-guides/x-impl-guide-20260101-1000.md"
        old = "docs/impl-guides/x-impl-guide-20260101-1000-impl-report-20260101-1100.md"
        new = "docs/impl-guides/x-impl-guide-20260101-1000-impl-report-20260101-1200.md"
        head = (
            "docs/impl-guides/x-impl-guide-20260101-1000-verify-report-20260101-1050.md"
        )
        report = (
            REPORT.replace("docs/impl-guides/guide.md", guide)
            .replace(", `none`", f", `{head}`")
            .replace("chain head:** `none`", f"chain head:** `{head}`")
            .replace("**Source:**", "**Delivery round:** 2 of 5\n**Source:**", 1)
        )
        root = self.root / "supplement"
        self._history_repository(root, with_contract=True)
        (root / "docs/impl-guides").mkdir(parents=True)
        (root / guide).write_text("### IMPL-1: first\n\ntext\n")
        (root / head).write_text(
            f"**Source:** `{guide}`, "
            "`docs/impl-guides/x-impl-guide-20260101-1000-impl-report-20260101-1000.md`"
            ", `none`\n"
        )
        natives = self.root / "supplement-natives"
        natives.mkdir()
        (root / old).write_text(
            subject.embed(report, signed_authorship(report, natives))
        )
        self._history_commit(root, "docs", "first attempt")
        round_close.correct_supplement(
            root=root,
            report=old,
            supplement="docs/audits/measurement-repair.md",
            output=root / new,
        )
        successor = (root / new).read_text()

        def signature_errors(text):
            # Only the authorship binding is this test's subject; the supplement's
            # own content is checked by the measurement-correction readers.
            return [
                error
                for error in report_preflight.draft_errors(
                    text, artifact_path=new, role="implementation", root=root
                )
                if error.startswith("REPORT_SIGNATURE")
            ]

        self.assertEqual([], signature_errors(successor))
        self.assertEqual(
            ["REPORT_SIGNATURE_STALE: report differs from signed decisions"],
            signature_errors(
                successor.replace("named test exit 0", "changed evidence")
            ),
        )

    def test_preflight_keeps_a_committed_signed_report_after_a_contract_edit(self):
        report_path = "docs/impl-guides/committed.md"
        signed = subject.embed(REPORT, self.record)
        live = subject.routes.read_runtime_contract()
        changed = live.replace(
            "report drafter effort `medium`", "report drafter effort `high`"
        )
        history = self.root / "history"
        contract = self._history_repository(history)
        (history / report_path).parent.mkdir(parents=True)
        (history / report_path).write_text(signed)
        # Readiness reads the report's guide from committed history, as resume does.
        (history / "docs/impl-guides/guide.md").write_text("### IMPL-1: first\n")
        self._history_commit(history, "docs/impl-guides", "signed report")
        contract.write_text(changed)
        self._history_commit(
            history, "references/runtime-execution.md", "calibration change"
        )

        def preflight(path):
            return report_preflight.draft_errors(
                signed, artifact_path=path, role="implementation", root=history
            )

        # Preflight read the toolkit's live contract, never the report's own.
        with patch.object(
            subject.routes, "read_runtime_contract", return_value=changed
        ):
            self.assertEqual([], preflight(report_path))
            self.assertIn(
                "REPORT_DRAFTER_CALIBRATION",
                "; ".join(preflight("docs/impl-guides/uncommitted.md")),
            )

    def test_a_consumer_signed_report_is_judged_by_its_recorded_contract_identity(
        self,
    ):
        live = subject.routes.read_runtime_contract()
        identity = self.record["contract"]
        self.assertEqual(
            {
                "toolkit_commit": subprocess.run(
                    ["git", "rev-parse", "HEAD"],
                    cwd=subject.routes.TOOLKIT_ROOT,
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout.strip(),
                "runtime_execution_sha256": hashlib.sha256(live.encode()).hexdigest(),
            },
            identity,
        )
        changed = live.replace(
            "report drafter effort `medium`", "report drafter effort `high`"
        )
        consumer = self.root / "consumer"
        self._history_repository(consumer, with_contract=False)
        path = "docs/impl-guides/consumer-report.md"
        (consumer / path).parent.mkdir(parents=True)
        legacy = {key: value for key, value in self.record.items() if key != "contract"}
        cases = (
            ("recorded identity", self.record, []),
            (
                "digest altered",
                {
                    **self.record,
                    "contract": {**identity, "runtime_execution_sha256": "0" * 64},
                },
                [
                    "REPORT_CONTRACT_IDENTITY: the recorded digest differs from "
                    "references/runtime-execution.md at toolkit commit "
                    f"{identity['toolkit_commit']}"
                ],
            ),
            (
                "malformed identity",
                {**self.record, "contract": {"toolkit_commit": "HEAD"}},
                ["REPORT_CONTRACT_IDENTITY: malformed signing contract identity"],
            ),
            (
                "unresolvable commit",
                {**self.record, "contract": {**identity, "toolkit_commit": "0" * 40}},
                [
                    f"REPORT_CONTRACT_IDENTITY: toolkit commit {'0' * 40} has no "
                    "references/runtime-execution.md here"
                ],
            ),
            (
                "signed before the identity existed",
                legacy,
                [
                    "REPORT_DRAFTER_CALIBRATION: model/effort does not resolve to the "
                    "declared rung"
                ],
            ),
        )
        for name, record, expected in cases:
            with self.subTest(case=name):
                text = subject.embed(REPORT, record)
                (consumer / path).write_text(text)
                self._history_commit(consumer, path, name)
                # The consumer's history holds no contract; the live one changed.
                with patch.object(
                    subject.routes, "read_runtime_contract", return_value=changed
                ):
                    self.assertEqual(
                        expected,
                        subject.errors(text, root=consumer, artifact_path=path),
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

    NOTE = "; report signer effort `high`"
    OPUS_HIGH = {"model": "claude-opus-5-5", "effort": "high"}
    OPUS_XHIGH = {"model": "claude-opus-5-5", "effort": "xhigh"}
    PROMOTED = {"tier": "standard", "profile": "promoted"}

    def signer_at(self, effort, report=None):
        """The recorded signer re-launched on Opus 5.5 at *effort*, natively received."""
        pair = {"model": "claude-opus-5-5", "effort": effort}
        resolution = copy.deepcopy(self.record["signer"]["resolution"])
        resolution.update(resolved=pair, arguments=dict(pair))
        resolution.pop("placement", None)
        native = self.root / f"signer-at-{effort}.jsonl"
        native.write_text(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": f"report-signer-{effort}",
                    "timestamp": datetime.now(UTC).isoformat(),
                    **pair,
                }
            )
            + "\n"
        )
        return subject.record_author("signer", resolution, native, report=report)

    def three_card_record(self, name):
        report = report_of("implemented", "implemented", "implemented")
        base = self.root / name
        base.mkdir()
        return report, signed_authorship(report, base)

    def test_the_live_signer_route_is_opus_high_on_the_promoted_rung(self):
        live = subject.routes.read_runtime_contract()
        catalogue = write_cache(self.root / "route-catalogue.json")
        route = subject.resolve_route("signer", "claude-code", catalogue=catalogue)
        self.assertEqual(
            (route["tier"], route["profile"], route["authority"]),
            ("standard", "promoted", "final"),
        )
        self.assertEqual(route["resolved"], self.OPUS_HIGH)
        self.assertEqual(route["arguments"], self.OPUS_HIGH)
        # A contract without the note keeps the rung's own effort.
        bare = live.replace(self.NOTE, "")
        self.assertNotEqual(live, bare)
        route = subject.resolve_route(
            "signer", "claude-code", catalogue=catalogue, contract=bare
        )
        self.assertEqual(route["resolved"], self.OPUS_XHIGH)
        self.assertEqual(route["arguments"], self.OPUS_XHIGH)

    def test_the_signer_note_never_moves_the_rung_it_annotates(self):
        live = subject.routes.read_runtime_contract()
        standard = subject.routes.advisory_claude_column(live)["standard"]
        self.assertEqual(
            [[(arm.model, arm.efforts) for arm in rung] for rung in standard],
            [[("claude-sonnet-5-5", ("high",))], [("claude-opus-5-5", ("xhigh",))]],
        )
        catalogue = write_cache(self.root / "rung-catalogue.json")
        for task_class, variant in (
            ("synthesis/integration", None),
            ("planning", "default"),
        ):
            with self.subTest(task_class=task_class):
                rung = subject.routes.resolve_cardless_rung(
                    live,
                    task_class=task_class,
                    runtime="claude-code",
                    selectors="model,effort",
                    variant=variant,
                    catalogue=catalogue,
                )
                self.assertEqual(rung["resolved"], self.OPUS_XHIGH)

    def test_the_signer_note_is_read_from_the_standard_promoted_rung_only(self):
        live = subject.routes.read_runtime_contract()
        self.assertEqual(
            subject._signer_arm(live),
            subject.routes.ClaudeArm("claude-opus-5-5", ("high",)),
        )
        self.assertIsNone(subject._signer_arm(live.replace(self.NOTE, "")))
        # The economy row's drafter note and the default rung's position are no signer note.
        renamed = live.replace(self.NOTE, "").replace(
            "report drafter effort `medium`", "report signer effort `high`"
        )
        self.assertIsNone(subject._signer_arm(renamed))
        before_arrow = live.replace(self.NOTE, "").replace(
            "`default`; $2/$10) → Opus",
            "`default`; report signer effort `high`; $2/$10) → Opus",
        )
        self.assertIsNone(subject._signer_arm(before_arrow))
        unreadable = live.replace("Opus 5.5 at `xhigh` (`promoted`", "Opus (`promoted`")
        with self.assertRaisesRegex(
            subject.AuthorshipError, "REPORT_SIGNER_CALIBRATION"
        ):
            subject._signer_arm(unreadable)

    def test_a_three_card_signer_at_opus_high_is_admitted_and_below_it_is_refused(self):
        report, record = self.three_card_record("three-high")
        resolution = record["signer"]["resolution"]
        self.assertEqual(resolution["arguments"], self.OPUS_HIGH)
        self.assertEqual(resolution["placement"], self.PROMOTED)
        self.assertEqual(
            subject.errors(subject.embed(report, record), recheck_native=True), []
        )
        for effort in ("low", "medium"):
            with (
                self.subTest(effort=effort),
                self.assertRaisesRegex(
                    subject.AuthorshipError, "REPORT_SIGNER_BELOW_FLOOR"
                ),
            ):
                self.signer_at(effort, report=report)
        forged = copy.deepcopy(record)
        medium = {"model": "claude-opus-5-5", "effort": "medium"}
        forged["signer"]["resolution"].update(resolved=medium, arguments=dict(medium))
        forged["signer"]["resolution"].pop("placement")
        self.assertIn(
            "REPORT_SIGNER_BELOW_FLOOR",
            "; ".join(subject.errors(subject.embed(report, forged))),
        )

    def test_a_signer_at_opus_xhigh_is_still_admitted_with_and_without_the_note(self):
        report, record = self.three_card_record("three-xhigh")
        signer = self.signer_at("xhigh", report=report)
        self.assertEqual(signer["resolution"]["placement"], self.PROMOTED)
        record["signer"] = signer
        record["decisions"]["signer_run_id"] = signer["launch_receipt"][
            "no_history_run_id"
        ]
        self.assertEqual(subject.errors(subject.embed(report, record)), [])
        live = subject.routes.read_runtime_contract()
        bare = live.replace(self.NOTE, "")
        high, xhigh = ({"resolved": pair} for pair in (self.OPUS_HIGH, self.OPUS_XHIGH))
        for name, contract in (("note", live), ("no note", bare)):
            with self.subTest(contract=name):
                self.assertEqual(
                    subject._signer_placement(xhigh, contract), self.PROMOTED
                )
        # Only the note admits the lower effort.
        self.assertEqual(subject._signer_placement(high, live), self.PROMOTED)
        self.assertIsNone(subject._signer_placement(high, bare))

    def test_a_report_signed_at_opus_xhigh_before_the_note_keeps_its_recorded_contract(
        self,
    ):
        report, record = self.three_card_record("three-before-note")
        signer = self.signer_at("xhigh", report=report)
        record["signer"] = signer
        record["decisions"]["signer_run_id"] = signer["launch_receipt"][
            "no_history_run_id"
        ]
        text = subject.embed(report, record)
        live = subject.routes.read_runtime_contract()
        history = self.root / "history-before-note"
        contract = self._history_repository(history)
        contract.write_text(live.replace(self.NOTE, ""))
        self._history_commit(history, "references/runtime-execution.md", "no note")
        path = "docs/impl-guides/before-note.md"
        (history / path).parent.mkdir(parents=True)
        (history / path).write_text(text)
        self._history_commit(history, path, "signed at xhigh")
        contract.write_text(live)
        self._history_commit(history, "references/runtime-execution.md", "add note")
        self.assertEqual([], subject.errors(text, root=history, artifact_path=path))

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


class SingleAuthorReportTests(unittest.TestCase):
    """A one- or two-card report whose cards are all implemented needs no promoted signer."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def author(self, role, runtime, report=None):
        directory = self.root / runtime
        directory.mkdir(exist_ok=True)
        if runtime == "claude-code":
            catalogue = write_cache(directory / "catalogue.json")
        else:
            from tests.test_launch_preconditions import model_catalogue_fixture

            catalogue = directory / "catalogue.json"
            catalogue.write_text(
                json.dumps(
                    {
                        "status": "ready",
                        "version": "codex-cli 0.159.2",
                        "catalogue": model_catalogue_fixture(),
                    }
                )
            )
        route = subject.resolve_route(role, runtime, catalogue=catalogue, report=report)
        native = directory / f"{role}.jsonl"
        pair = tuple(route["resolved"].values())
        if runtime == "claude-code":
            rows = [
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": f"report-{role}",
                    "timestamp": datetime.now(UTC).isoformat(),
                    **route["arguments"],
                }
            ]
        else:
            rows = [
                {"type": "session_meta", "payload": {"id": f"report-{role}"}},
                {
                    "type": "turn_context",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {"model": pair[0], "effort": pair[1]},
                },
            ]
        native.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
        return subject.record_author(role, route, native, report=report), route

    def signed(self, report, runtime="claude-code"):
        drafter, _ = self.author("drafter", runtime)
        draft = subject.embed(report, {"schema": subject.SCHEMA, "drafter": drafter})
        signer, route = self.author("signer", runtime, report)
        signed = subject.sign(
            draft,
            author=signer,
            decisions={
                "signer_run_id": signer["launch_receipt"]["no_history_run_id"],
                "card_outcomes": subject.card_outcomes(draft),
            },
            admission={
                "head": "a" * 40,
                "preflight": 0,
                "finding_guard": 0,
                "report_sha256": subject.content_digest(draft),
            },
        )
        record = subject.payload(signed)
        self.assertIsNotNone(record)
        return record, route

    def test_the_report_route_cli_reaches_the_class_through_its_report(self):
        """Integration repair of IMPL-5: `report-route --report` reads the draft's outcomes."""

        cache = write_cache(self.root / "catalogue.json")
        small = self.root / "small.md"
        small.write_text(report_of("implemented"), encoding="utf-8")
        large = self.root / "large.md"
        large.write_text(
            report_of("implemented", "implemented", "implemented"), encoding="utf-8"
        )

        def model(*extra):
            out = io.StringIO()
            with redirect_stdout(out):
                code = round_close.main(
                    [
                        "report-route",
                        "--role",
                        "signer",
                        "--runtime",
                        "claude-code",
                        "--catalogue",
                        str(cache),
                        *extra,
                    ]
                )
            self.assertEqual(code, 0)
            return json.loads(out.getvalue())["arguments"]["model"]

        strict = subject.resolve_route("signer", "claude-code", catalogue=cache)
        single = subject.resolve_route(
            "signer", "claude-code", catalogue=cache, report=report_of("implemented")
        )
        self.assertNotEqual(strict["arguments"], single["arguments"])
        self.assertEqual(
            [
                single["arguments"]["model"],
                strict["arguments"]["model"],
                strict["arguments"]["model"],
            ],
            [model("--report", str(small)), model("--report", str(large)), model()],
        )

    def test_report_author_hands_the_signer_floor_its_draft(self):
        """Integration repair of IMPL-5: the signer's record is judged with its draft."""

        draft = self.root / "draft.md"
        draft.write_text(report_of("implemented"), encoding="utf-8")
        resolution = self.root / "route.json"
        resolution.write_text("{}", encoding="utf-8")
        seen = {}

        def record(role, route, native, *, report=None):
            seen[role] = report
            raise subject.AuthorshipError("recorded")

        with patch.object(subject, "record_author", side_effect=record):
            for role, draft_path in (("signer", draft), ("drafter", None)):
                with self.assertRaisesRegex(subject.AuthorshipError, "recorded"):
                    round_close.report_author(
                        role=role,
                        resolution=resolution,
                        native=self.root / "native.jsonl",
                        root=self.root,
                        draft=draft_path,
                    )
        self.assertEqual(
            {"signer": draft.read_text(encoding="utf-8"), "drafter": None}, seen
        )

    def test_a_small_report_without_a_downgrade_admits_one_standard_author(self):
        for outcomes in (("implemented",), ("implemented", "implemented")):
            with self.subTest(cards=len(outcomes)):
                self.assertTrue(
                    subject.single_author_class(
                        subject.card_outcomes(report_of(*outcomes))
                    )
                )
        for runtime, pair in (
            ("claude-code", ("claude-sonnet-5-5", "high")),
            ("codex", ("gpt-6-luna", "max")),
        ):
            for outcomes in (("implemented",), ("implemented", "implemented")):
                with self.subTest(runtime=runtime, cards=len(outcomes)):
                    report = report_of(*outcomes)
                    record, route = self.signed(report, runtime)
                    resolution = record["signer"]["resolution"]
                    self.assertEqual(
                        (resolution["tier"], resolution["profile"]),
                        ("standard", "default"),
                    )
                    self.assertEqual(resolution["authority"], "final")
                    self.assertEqual(tuple(route["resolved"].values()), pair)
                    self.assertEqual(
                        subject.errors(
                            subject.embed(report, record), recheck_native=True
                        ),
                        [],
                    )
        # The class is the report's own map: a recorded route with no report stays strict.
        _, standard = self.author("signer", "claude-code", report_of("implemented"))
        native = self.root / "claude-code" / "signer.jsonl"
        with self.assertRaisesRegex(
            subject.AuthorshipError, "REPORT_SIGNER_BELOW_FLOOR"
        ):
            subject.record_author("signer", standard, native)

    def test_one_implemented_card_resolves_the_standard_signer_at_sonnet_high(self):
        catalogue = write_cache(self.root / "single-catalogue.json")
        route = subject.resolve_route(
            "signer",
            "claude-code",
            catalogue=catalogue,
            report=report_of("implemented"),
        )
        pair = {"model": "claude-sonnet-5-5", "effort": "high"}
        self.assertEqual(
            (route["tier"], route["profile"], route["authority"]),
            ("standard", "default", "final"),
        )
        self.assertEqual((route["resolved"], route["arguments"]), (pair, pair))
        # The report signer effort note reaches the promoted rung alone.
        outside = subject.resolve_route(
            "signer",
            "claude-code",
            catalogue=catalogue,
            report=report_of("implemented", "blocked"),
        )
        self.assertEqual(
            outside["resolved"], {"model": "claude-opus-5-5", "effort": "high"}
        )

    def test_a_downgraded_or_three_card_report_keeps_the_promoted_signer(self):
        for outcomes in (
            ("implemented", "implemented", "implemented"),
            ("implemented", "blocked"),
            ("failed",),
            ("blocked",),
            ("skipped",),
        ):
            with self.subTest(outcomes=outcomes):
                self.assertFalse(
                    subject.single_author_class(
                        subject.card_outcomes(report_of(*outcomes))
                    )
                )
        clean = report_of("implemented")
        for runtime, promoted in (
            ("claude-code", ("claude-opus-5-5", "high")),
            ("codex", ("gpt-6.1-sol", "ultra")),
        ):
            standard = self.signed(clean, runtime)[0]["signer"]
            for name, outcomes in (
                ("three cards", ("implemented",) * 3),
                ("one blocked beside one implemented", ("implemented", "blocked")),
                ("failed", ("failed",)),
                ("blocked", ("blocked",)),
            ):
                with self.subTest(runtime=runtime, report=name):
                    report = report_of(*outcomes)
                    record, route = self.signed(report, runtime)
                    self.assertEqual(
                        (route["tier"], route["profile"]),
                        ("high", "default")
                        if runtime == "codex"
                        else ("standard", "promoted"),
                    )
                    self.assertEqual(tuple(route["resolved"].values()), promoted)
                    self.assertEqual(
                        subject.errors(
                            subject.embed(report, record), recheck_native=True
                        ),
                        [],
                    )
                    # A standard author recorded for a clean report cannot sign this one.
                    forged = copy.deepcopy(record)
                    forged["signer"] = standard
                    forged["decisions"]["signer_run_id"] = standard["launch_receipt"][
                        "no_history_run_id"
                    ]
                    self.assertIn(
                        "REPORT_SIGNER_BELOW_FLOOR",
                        "; ".join(subject.errors(subject.embed(report, forged))),
                    )
                    draft = subject.embed(
                        report,
                        {"schema": subject.SCHEMA, "drafter": record["drafter"]},
                    )
                    with self.assertRaisesRegex(
                        subject.AuthorshipError, "REPORT_SIGNER_BELOW_FLOOR"
                    ):
                        subject.sign(
                            draft,
                            author=standard,
                            decisions={
                                "signer_run_id": standard["launch_receipt"][
                                    "no_history_run_id"
                                ],
                                "card_outcomes": subject.card_outcomes(draft),
                            },
                            admission=record["admission"],
                        )

    def sign_alone(self, report, runtime="claude-code"):
        """One author resolved for *report* signs it; the report embeds no drafter."""
        signer, route = self.author("signer", runtime, report)
        signed = subject.sign(
            report,
            author=signer,
            decisions={
                "signer_run_id": signer["launch_receipt"]["no_history_run_id"],
                "card_outcomes": subject.card_outcomes(report),
            },
            admission={
                "head": "a" * 40,
                "preflight": 0,
                "finding_guard": 0,
                "report_sha256": subject.content_digest(report),
            },
        )
        return signed, route

    def test_one_standard_author_signs_a_small_report_without_a_drafter(self):
        for runtime, pair in (
            ("claude-code", ("claude-sonnet-5-5", "high")),
            ("codex", ("gpt-6-luna", "max")),
        ):
            for outcomes in (("implemented",), ("implemented", "implemented")):
                with self.subTest(runtime=runtime, cards=len(outcomes)):
                    report = report_of(*outcomes)
                    self.assertEqual(subject.errors(report, require_signer=False), [])
                    signed, route = self.sign_alone(report, runtime)
                    record = subject.payload(signed)
                    assert record is not None
                    self.assertEqual(ONE_AUTHOR_FIELDS, set(record))
                    resolution = record["signer"]["resolution"]
                    self.assertEqual(
                        (resolution["tier"], resolution["profile"]),
                        ("standard", "default"),
                    )
                    self.assertEqual(tuple(route["resolved"].values()), pair)
                    self.assertEqual(subject.errors(signed, recheck_native=True), [])
        # Its one author still meets the class floor: an economy signer is refused.
        report = report_of("implemented")
        record = subject.payload(self.sign_alone(report)[0])
        assert record is not None
        pair = {"model": "claude-haiku-5-5", "effort": "low"}
        record["signer"]["resolution"].update(
            tier="economy", profile="default", resolved=pair, arguments=dict(pair)
        )
        self.assertIn(
            "REPORT_SIGNER_BELOW_FLOOR",
            "; ".join(subject.errors(subject.embed(report, record))),
        )

    def test_a_signer_without_a_drafter_is_refused_outside_the_class(self):
        refusal = "REPORT_DRAFTER_REQUIRED: no recorded evidence-only drafter"
        for runtime in ("claude-code", "codex"):
            for name, outcomes in (
                ("three cards", ("implemented",) * 3),
                ("one blocked beside one implemented", ("implemented", "blocked")),
                ("failed", ("failed",)),
            ):
                with self.subTest(runtime=runtime, report=name):
                    report = report_of(*outcomes)
                    self.assertEqual(
                        subject.errors(report, require_signer=False), [refusal]
                    )
                    with self.assertRaisesRegex(subject.AuthorshipError, refusal):
                        self.sign_alone(report, runtime)
                    record, _ = self.signed(report, runtime)
                    del record["drafter"]
                    self.assertEqual(
                        subject.errors(subject.embed(report, record)), [refusal]
                    )

    def test_report_author_and_report_publish_a_one_author_report(self):
        from tests.test_round_close import RoundCloseReportCommandTests

        fixture = RoundCloseReportCommandTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        artifact = fixture.output.relative_to(fixture.root).as_posix()
        facts = fixture.facts()
        draft = self.root / "draft.md"
        draft.write_text(
            round_close.render_report(fixture.template, fixture.guide, facts)
        )
        cache = write_cache(self.root / "catalogue.json")

        def cli(*args):
            output, errors = io.StringIO(), io.StringIO()
            with redirect_stdout(output), redirect_stderr(errors):
                code = round_close.main(list(args))
            self.assertEqual(0, code, errors.getvalue())
            return json.loads(output.getvalue())

        route = self.root / "route.json"
        route.write_text(
            json.dumps(
                cli(
                    "report-route",
                    "--role",
                    "signer",
                    "--runtime",
                    "claude-code",
                    "--catalogue",
                    str(cache),
                    "--report",
                    str(draft),
                )
            )
        )
        native = self.root / "signer.jsonl"
        native.write_text(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": "report-signer",
                    "timestamp": datetime.now(UTC).isoformat(),
                    **json.loads(route.read_text())["arguments"],
                }
            )
            + "\n"
        )
        decisions = self.root / "decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "signer_run_id": "report-signer",
                    "card_outcomes": subject.card_outcomes(draft.read_text()),
                }
            )
        )
        readings = self.root / "readings.json"
        readings.write_text("[]")
        facts_path = self.root / "facts.json"
        original = round_close.run_step

        def gate(step, argv, **kwargs):
            if step == "report/finding-guard":
                return "finding guard: ok"
            if step == "report/gate":
                return "chore: report\n" + "c" * 40
            return original(step, argv, **kwargs)

        with patch.object(round_close, "run_step", side_effect=gate):
            record = cli(
                "report-author",
                "--role",
                "signer",
                "--resolution",
                str(route),
                "--native",
                str(native),
                "--root",
                str(fixture.root),
                "--draft",
                str(draft),
                "--artifact-path",
                artifact,
                "--decisions",
                str(decisions),
                "--required-readings",
                str(readings),
            )
            facts_path.write_text(json.dumps({**facts, "authorship": record}))
            published = cli(
                "report",
                "--root",
                str(fixture.root),
                "--guide",
                str(fixture.guide),
                "--facts",
                str(facts_path),
                "--output",
                str(fixture.output),
                "--message-file",
                str(fixture.message),
                "--capture-base",
                fixture.base,
                "--capture-output",
                str(fixture.capture_output),
            )
        self.assertEqual(ONE_AUTHOR_FIELDS, set(record))
        self.assertEqual(
            ("standard", "default"),
            (
                record["signer"]["resolution"]["tier"],
                record["signer"]["resolution"]["profile"],
            ),
        )
        self.assertEqual(artifact, published["report"])
        report = fixture.output.read_text()
        self.assertEqual(record, subject.payload(report))
        self.assertEqual(subject.errors(report, recheck_native=True), [])


if __name__ == "__main__":
    unittest.main()
