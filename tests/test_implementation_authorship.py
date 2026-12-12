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
from tests.report_authorship_fixture import signed_authorship as _signed_authorship
from tools import implementation_authorship as subject, report_preflight, round_close
from tools.refusal_route import next_step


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


def _committed_runtime_contract():
    return subprocess.run(
        ["git", "show", "HEAD:references/runtime-execution.md"],
        cwd=subject.routes.TOOLKIT_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def _committed_contract_identity():
    contract = _committed_runtime_contract()
    return {
        "toolkit_commit": subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=subject.routes.TOOLKIT_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip(),
        "runtime_execution_sha256": hashlib.sha256(contract.encode()).hexdigest(),
    }


def signed_authorship(text, directory, head="a" * 40, *, contract=None):
    """Sign fixtures against the selected contract and matching model catalogue."""
    contract = contract or subject.routes.read_runtime_contract()
    identity = {
        "toolkit_commit": subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=subject.routes.TOOLKIT_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip(),
        "runtime_execution_sha256": hashlib.sha256(contract.encode()).hexdigest(),
    }
    with patch.object(
        subject, "contract_identity", return_value=identity
    ), patch.object(
        subject.routes, "read_runtime_contract", return_value=contract
    ):
        return _signed_authorship(
            text,
            directory,
            head,
            contract=contract,
            current_calibration="claude-fable-5-2" in contract,
        )


def signed_authorship_with_fable(text, directory, contract):
    resolve_route = subject.resolve_route

    def stable_route(role, runtime, **kwargs):
        result = resolve_route(role, runtime, **kwargs)
        if role == "signer" and runtime == "claude-code":
            pair = {"model": "claude-fable-5-1", "effort": "high"}
            result["resolved"] = pair
            result["arguments"] = pair.copy()
        return result

    with (
        patch.object(subject, "resolve_route", side_effect=stable_route),
        patch.object(subject.routes, "read_runtime_contract", return_value=contract),
    ):
        return signed_authorship(text, directory, contract=contract)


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

    def test_signer_below_standard_default_is_refused(self):
        report = report_of("implemented", "implemented", "implemented")
        base = self.root / "three-cards"
        base.mkdir()
        three = signed_authorship(report, base)
        for tier, profile, model, effort in [
            ("economy", "default", "claude-haiku-5-5", "high"),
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
            {"model": "claude-fable-5-2", "effort": "low"},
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
        native.write_text(native.read_text().replace('"low"', '"high"'))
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
            r["reason"].startswith("Mateusz, 2026-10-08 chose Sonnet `medium`:")
        )

    def test_report_effort_is_calibrated_without_changing_the_card_alternative(self):
        from tools import launch_preconditions, wave_driver

        contract = launch_preconditions.read_runtime_contract()
        cache = write_cache(self.root / "catalogue.json", current_calibration=True)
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
        cache = write_cache(self.root / "catalogue.json", current_calibration=True)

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
            ("drafter", ("gpt-6.1-terra", "low")),
            ("signer", ("gpt-6.1-terra", "low")),
        ):
            route = subject.resolve_route(role, "codex", catalogue=catalogue)
            self.assertEqual(tuple(route["resolved"].values()), pair)
            if role == "signer":
                self.assertEqual((route["tier"], route["profile"]), ("high", "default"))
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
        # This resolution exceeds the standard/default floor for any readable map.
        three = report_of("implemented", "implemented", "implemented")
        digest = subject.content_digest(three)
        record["decisions"]["card_outcomes"] = subject.card_outcomes(three)
        record["decisions"]["report_sha256"] = digest
        record["admission"]["report_sha256"] = digest
        self.assertEqual([], subject.errors(subject.embed(three, record)))

    def test_multi_card_report_route_cli_resolves_codex_signer_to_luna(self):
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
            {"model": "gpt-6.1-terra", "reasoning_effort": "low"},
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
                    if signed:
                        if with_contract:
                            record = signed_authorship(wrong, natives)
                        else:
                            record = signed_authorship_with_fable(
                                wrong, natives, _committed_runtime_contract()
                            )
                        text = subject.embed(wrong, record)
                    else:
                        text = wrong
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
                    if with_contract:
                        with self.assertRaisesRegex(
                            AssertionError,
                            "REPORT_SIGNATURE_STALE"
                            if signed
                            else "REPORT_UNSIGNED_DRAFT",
                        ):
                            staged_reader(root)
                    else:
                        with patch.object(
                            subject.routes,
                            "read_runtime_contract",
                            return_value=_committed_runtime_contract(),
                        ):
                            with self.assertRaisesRegex(
                                AssertionError,
                                "REPORT_SIGNATURE_STALE"
                                if signed
                                else "REPORT_UNSIGNED_DRAFT",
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
        # A readable report keeps the class floor when the general final floor moves.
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
                None,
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
                errors = subject.errors(signed, root=history, artifact_path=staged_path)
                if refusal is None:
                    self.assertEqual([], errors)
                else:
                    self.assertIn(refusal, "; ".join(errors))

    def test_a_committed_promoted_signer_stays_above_the_single_author_floor(self):
        report_path = "docs/impl-guides/committed.md"
        three = report_of("implemented", "implemented", "implemented")
        base = self.root / "legacy-promoted-signer"
        base.mkdir()
        record = signed_authorship(three, base)
        resolution = record["signer"]["resolution"]
        resolution.update(
            tier="standard",
            profile="promoted",
            resolved={"model": "claude-fable-5-2", "effort": "high"},
            arguments={"model": "claude-fable-5-2", "effort": "high"},
            placement={"tier": "high", "profile": "promoted"},
        )
        record["signer"]["launch_receipt"].update(
            accepted_model="claude-fable-5-2", accepted_effort="high"
        )
        signed = subject.embed(three, record)
        history = self.root / "legacy-promoted-history"
        self._history_repository(history)
        artifact = history / report_path
        artifact.parent.mkdir(parents=True)
        artifact.write_text(signed)
        self._history_commit(history, report_path, "legacy promoted signer")

        self.assertEqual(
            [], subject.errors(signed, root=history, artifact_path=report_path)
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
                if with_contract:
                    record = signed_authorship(wrong, natives)
                else:
                    record = signed_authorship_with_fable(
                        wrong, natives, _committed_runtime_contract()
                    )
                (root / old).write_text(subject.embed(wrong, record))
                self._history_commit(root, "docs", "first attempt")
                round_close.correct_head(root=root, report=old, output=root / new)
                successor = (root / new).read_text()

                def preflight(text, root=root):
                    return report_preflight.draft_errors(
                        text, artifact_path=new, role="implementation", root=root
                    )

                self.assertEqual([], preflight(successor))
                changed = successor.replace("named test exit 0", "changed evidence")
                if with_contract:
                    error = preflight(changed)[0]
                else:
                    with patch.object(
                        subject.routes,
                        "read_runtime_contract",
                        return_value=_committed_runtime_contract(),
                    ):
                        error = preflight(changed)[0]
                self.assertEqual(
                    "REPORT_SIGNATURE_STALE: report differs from signed decisions",
                    error,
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
        live = _committed_runtime_contract()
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
        live = _committed_runtime_contract()
        signing_root = self.root / "recorded-contract-signer"
        signing_root.mkdir()
        with patch.object(subject.routes, "read_runtime_contract", return_value=live):
            record = signed_authorship(REPORT, signing_root)
        identity = record["contract"]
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
        legacy = {key: value for key, value in record.items() if key != "contract"}
        cases = (
            ("recorded identity", record, []),
            (
                "digest altered",
                {
                    **record,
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
                {**record, "contract": {"toolkit_commit": "HEAD"}},
                ["REPORT_CONTRACT_IDENTITY: malformed signing contract identity"],
            ),
            (
                "unresolvable commit",
                {**record, "contract": {**identity, "toolkit_commit": "0" * 40}},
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
        resolution["resolved"] = {"model": "claude-fable-5-2", "effort": "high"}
        resolution["arguments"] = {"model": "claude-fable-5-2", "effort": "high"}
        native = self.root / "signer-high.jsonl"
        native.write_text(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": "report-signer-high",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "model": "claude-fable-5-2",
                    "effort": "high",
                }
            )
            + "\n"
        )
        record["signer"] = subject.record_author("signer", resolution, native)
        record["decisions"]["signer_run_id"] = record["signer"]["launch_receipt"][
            "no_history_run_id"
        ]
        self.assertEqual(
            {"tier": "high", "profile": "promoted"},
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


class SingleAuthorReportTests(unittest.TestCase):
    """Every readable non-empty outcome map admits one standard/default author."""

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

    def sign_directly(self, report, signer):
        return subject.sign(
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

    def test_the_report_route_cli_reaches_the_class_through_its_report(self):
        """Integration repair of IMPL-5: `report-route --report` reads the draft's outcomes."""

        cache = write_cache(
            self.root / "catalogue.json", current_calibration=True
        )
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
                single["arguments"]["model"],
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

    def sign_alone(self, report, runtime="claude-code"):
        """One author resolved for *report* signs it; the report embeds no drafter."""
        signer, route = self.author("signer", runtime, report)
        with patch.object(
            subject, "contract_identity", return_value=_committed_contract_identity()
        ):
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

    def test_sign_refuses_an_altered_contract_before_returning_a_report(self):
        signer, _ = self.author("signer", "claude-code", REPORT)
        altered_contract = _committed_runtime_contract() + "\n"
        commit = _committed_contract_identity()["toolkit_commit"]
        signed = None
        with (
            patch.object(
                subject.routes, "read_runtime_contract", return_value=altered_contract
            ),
            self.assertRaises(subject.AuthorshipError) as error,
        ):
            signed = self.sign_directly(REPORT, signer)
        route = (
            "commit references/runtime-execution.md in the toolkit, then sign again "
            f"with {round_close.NEXT_REPORT_SIGNER}"
        )
        self.assertEqual(
            "REPORT_CONTRACT_IDENTITY: the toolkit's "
            "references/runtime-execution.md differs from the commit the identity "
            f"would record ({commit}); {next_step(route)}",
            str(error.exception),
        )
        self.assertEqual(None, signed)

    def test_committed_contract_signs_with_a_reader_admitted_identity(self):
        contract = _committed_runtime_contract()
        with patch.object(subject.routes, "read_runtime_contract", return_value=contract):
            signer, _ = self.author("signer", "claude-code", REPORT)
            signed = self.sign_directly(REPORT, signer)
        identity = subject.payload(signed)["contract"]
        contract = _committed_runtime_contract()
        self.assertEqual(_committed_contract_identity(), identity)
        self.assertEqual(contract, subject._identity_contract(identity))

    def test_uncommitted_toolkit_contract_refuses_until_it_is_committed(self):
        toolkit = self.root / "toolkit"
        toolkit.mkdir()
        for args in (
            ["init", "-q"],
            ["config", "user.name", "Fixture"],
            ["config", "user.email", "fixture@example.test"],
        ):
            subprocess.run(["git", *args], cwd=toolkit, check=True, capture_output=True)
        contract = _committed_runtime_contract()
        contract_path = toolkit / "references/runtime-execution.md"
        contract_path.parent.mkdir()
        contract_path.write_text(contract, encoding="utf-8")
        subprocess.run(
            ["git", "add", "references/runtime-execution.md"],
            cwd=toolkit,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["git", "commit", "-qm", "runtime contract"],
            cwd=toolkit,
            check=True,
            capture_output=True,
        )
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=toolkit,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        altered_contract = contract + "\n"
        contract_path.write_text(altered_contract, encoding="utf-8")
        signer, _ = self.author("signer", "claude-code", REPORT)
        with (
            patch.object(subject.routes, "TOOLKIT_ROOT", toolkit),
            patch.object(
                subject.routes,
                "read_runtime_contract",
                return_value=altered_contract,
            ),
        ):
            signed = None
            with self.assertRaises(subject.AuthorshipError) as error:
                signed = self.sign_directly(REPORT, signer)
            route = (
                "commit references/runtime-execution.md in the toolkit, then sign again "
                f"with {round_close.NEXT_REPORT_SIGNER}"
            )
            self.assertEqual(
                "REPORT_CONTRACT_IDENTITY: the toolkit's "
                "references/runtime-execution.md differs from the commit the identity "
                f"would record ({commit}); {next_step(route)}",
                str(error.exception),
            )
            self.assertEqual(None, signed)
            subprocess.run(
                ["git", "add", "references/runtime-execution.md"],
                cwd=toolkit,
                check=True,
                capture_output=True,
            )
            subprocess.run(
                ["git", "commit", "-qm", "commit runtime contract"],
                cwd=toolkit,
                check=True,
                capture_output=True,
            )
            signed = self.sign_directly(REPORT, signer)
            identity = subject.payload(signed)["contract"]
            self.assertEqual(altered_contract, subject._identity_contract(identity))

    def test_contract_identity_still_refuses_a_toolkit_without_a_commit(self):
        toolkit = self.root / "empty-toolkit"
        toolkit.mkdir()
        with (
            patch.object(subject.routes, "TOOLKIT_ROOT", toolkit),
            self.assertRaises(subject.AuthorshipError) as error,
        ):
            subject.contract_identity("contract")
        self.assertEqual(
            f"REPORT_CONTRACT_IDENTITY: the toolkit at {toolkit} has no commit",
            str(error.exception),
        )

    def test_a_report_of_any_size_or_outcome_admits_one_standard_author(self):
        cases = []
        for count in (1, 2, 3, 19):
            cases.append((f"{count} implemented", ("implemented",) * count))
            cases.extend(
                (f"{count} {outcome}", (outcome,) * count)
                for outcome in ("failed", "blocked", "skipped")
            )
            if count >= 3:
                cases.append(
                    (
                        f"{count} mixed",
                        ("implemented",) * (count - 3)
                        + ("failed", "blocked", "skipped"),
                    )
                )
        for runtime, pair in (
            ("claude-code", ("claude-sonnet-5-5", "high")),
            ("codex", ("gpt-6.1-terra", "low")),
        ):
            for name, outcomes in cases:
                with self.subTest(runtime=runtime, outcomes=name):
                    report = report_of(*outcomes)
                    self.assertTrue(
                        subject.single_author_class(subject.card_outcomes(report))
                    )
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
                    self.assertEqual(
                        (route["tier"], route["profile"], route["authority"]),
                        ("standard", "default", "final"),
                    )
                    self.assertEqual(tuple(route["resolved"].values()), pair)
                    self.assertEqual(subject.errors(signed, recheck_native=True), [])

        self.assertTrue(subject.single_author_class({"a": "partial"}))
        report = report_of("failed", "blocked", "skipped")
        signed, _route = self.sign_alone(report, "codex")
        record = subject.payload(signed)
        assert record is not None
        record["signer"]["resolution"].update(tier="economy", profile="default")
        self.assertIn(
            "REPORT_SIGNER_BELOW_FLOOR",
            "; ".join(subject.errors(subject.embed(report, record))),
        )

    def test_a_signer_without_a_drafter_is_refused_for_an_empty_outcome_map(self):
        report = report_of()
        refusal = "REPORT_DRAFTER_REQUIRED: no recorded evidence-only drafter"
        self.assertFalse(subject.single_author_class({}))
        self.assertEqual(subject.errors(report, require_signer=False), [refusal])
        catalogue = write_cache(
            self.root / "strict-catalogue.json", current_calibration=True
        )
        strict = subject.resolve_route("signer", "claude-code", catalogue=catalogue)
        self.assertEqual(("standard", "promoted"), (strict["tier"], strict["profile"]))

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
        cache = write_cache(self.root / "catalogue.json", current_calibration=True)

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

    def test_report_author_names_a_facts_file_passed_as_the_signer_draft(self):
        # v101 CR-01: the facts JSON given as --draft was refused as a signer below
        # its floor; the refusal names the --draft input instead.
        from tests.test_round_close import RoundCloseReportCommandTests

        fixture = RoundCloseReportCommandTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        facts = fixture.facts()
        draft = self.root / "draft.md"
        draft.write_text(
            round_close.render_report(fixture.template, fixture.guide, facts)
        )
        facts_path = self.root / "facts.json"
        facts_path.write_text(json.dumps(facts))
        cache = write_cache(self.root / "catalogue.json")
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            self.assertEqual(
                0,
                round_close.main(
                    [
                        "report-route",
                        "--role",
                        "signer",
                        "--runtime",
                        "claude-code",
                        "--catalogue",
                        str(cache),
                        "--report",
                        str(draft),
                    ]
                ),
            )
        route = self.root / "route.json"
        route.write_text(output.getvalue())
        native = self.root / "signer.jsonl"
        native.write_text(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": "report-signer",
                    "timestamp": datetime.now(UTC).isoformat(),
                    **json.loads(output.getvalue())["arguments"],
                }
            )
            + "\n"
        )
        errors = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(errors):
            code = round_close.main(
                [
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
                    str(facts_path),
                    "--artifact-path",
                    fixture.output.relative_to(fixture.root).as_posix(),
                    "--decisions",
                    str(self.root / "decisions.json"),
                    "--required-readings",
                    str(self.root / "readings.json"),
                ]
            )
        self.assertEqual(
            (code, errors.getvalue()),
            (
                1,
                f"round close blocked: report/preflight: {facts_path}: "
                "REPORT_SIGNER_DECISIONS: report needs valid, nonempty card outcomes; "
                + next_step(round_close.NEXT_REPORT_SIGNER)
                + "\n",
            ),
        )

    def test_codex_single_author_signer_accepts_legacy_max_and_refuses_low(
        self,
    ) -> None:
        from tests.test_launch_preconditions import model_catalogue_fixture

        report = report_of("implemented", "implemented")
        catalogue = self.root / "legacy-codex.json"
        catalogue.write_text(
            json.dumps(
                {
                    "status": "ready",
                    "version": "codex-cli 0.159.2",
                    "catalogue": model_catalogue_fixture(),
                }
            )
        )
        legacy_contract = _committed_runtime_contract()
        route = subject.resolve_route(
            "signer",
            "codex",
            catalogue=catalogue,
            contract=legacy_contract,
            report=report,
        )
        self.assertEqual(
            tuple(route["resolved"].values()), ("gpt-6-luna", "high")
        )
        native = self.root / "legacy-codex-signer.jsonl"

        def historical_author(effort):
            resolution = copy.deepcopy(route)
            resolution["resolved"]["effort"] = effort
            resolution["arguments"]["reasoning_effort"] = effort
            native.write_text(
                "\n".join(
                    json.dumps(row)
                    for row in (
                        {"type": "session_meta", "payload": {"id": "legacy-max"}},
                        {
                            "type": "turn_context",
                            "timestamp": datetime.now(UTC).isoformat(),
                            "payload": {"model": "gpt-6-luna", "effort": effort},
                        },
                    )
                )
                + "\n"
            )
            with patch.object(subject, "_validate_author", return_value=None):
                return subject.record_author(
                    "signer", resolution, native, report=report
                )

        outcomes = subject.card_outcomes(report)
        subject._validate_author(
            historical_author("max"),
            "signer",
            contract=legacy_contract,
            recheck_native=True,
            outcomes=outcomes,
        )
        with self.assertRaisesRegex(
            subject.AuthorshipError, "REPORT_AUTHORSHIP_ROUTE"
        ):
            subject._validate_author(
                historical_author("low"),
                "signer",
                contract=legacy_contract,
                recheck_native=True,
                outcomes=outcomes,
            )


if __name__ == "__main__":
    unittest.main()
