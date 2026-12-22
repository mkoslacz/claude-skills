"""Real cache parsing and recorded-probe admission, including the stale-alias incident."""

from __future__ import annotations

import copy
import json
import io
from contextlib import redirect_stdout, redirect_stderr
import tempfile
import subprocess
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.claude_model_fixture import evidence, write_cache
from tools import claude_models as subject
from tools import tier_honouring, wave_driver


class ClaudeModelResolutionTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.now = 1_000_000.0
        self.cache = write_cache(self.root / "catalogue.json", now=self.now)
        self.proof = subject.capture(self.cache, now=self.now)

    def test_alias_haiku_as_resolved_model_is_refused(self) -> None:
        for alias in ("haiku", "sonnet", "opus"):
            with (
                self.subTest(alias=alias),
                self.assertRaisesRegex(
                    subject.ModelRefusal, "CLAUDE_MODEL_ALIAS_REFUSED"
                ),
            ):
                subject.require_pair(alias, "low", self.proof)

    def test_old_haiku_is_refused_when_55_is_enumerated(self) -> None:
        with self.assertRaisesRegex(subject.ModelRefusal, "CLAUDE_MODEL_NOT_NEWEST"):
            subject.require_pair("claude-haiku-4-5-20251001", None, self.proof)
        self.assertEqual(
            subject.newest("claude-haiku-4-5-20251001", self.proof), "claude-haiku-5-5"
        )

    def test_haiku_55_with_explicit_measured_effort_is_admitted(self) -> None:
        for effort in ("low", "medium", "high", "xhigh", "max"):
            with self.subTest(effort=effort):
                self.assertIsNone(
                    subject.require_pair("claude-haiku-5-5", effort, self.proof)
                )
        for effort in (None, "ultra"):
            with (
                self.subTest(effort=effort),
                self.assertRaisesRegex(
                    subject.ModelRefusal, "CLAUDE_EFFORT_NOT_ENUMERATED"
                ),
            ):
                subject.require_pair("claude-haiku-5-5", effort, self.proof)

    def test_sonnet_alias_resolving_to_5_is_refused_when_55_is_enumerated(self) -> None:
        for model, reason in (
            ("sonnet", "CLAUDE_MODEL_ALIAS_REFUSED"),
            ("claude-sonnet-5", "CLAUDE_MODEL_NOT_NEWEST"),
        ):
            with (
                self.subTest(model=model),
                self.assertRaisesRegex(subject.ModelRefusal, reason),
            ):
                subject.require_pair(model, "xhigh", self.proof)
        self.assertEqual(
            subject.resolve("claude-sonnet-5", "xhigh", self.proof),
            ("claude-sonnet-5-6", "xhigh"),
        )

    def test_newer_family_release_uses_its_own_efforts(self) -> None:
        proof = evidence(now=self.now, extra={"claude-haiku-6": ["medium"]})
        with self.assertRaisesRegex(
            subject.ModelRefusal, "CLAUDE_EFFORT_NOT_ENUMERATED"
        ):
            subject.resolve("claude-haiku-5-5", "low", proof)
        self.assertEqual(
            subject.resolve("claude-haiku-5-5", "medium", proof),
            ("claude-haiku-6", "medium"),
        )
        with self.assertRaisesRegex(subject.ModelRefusal, "CLAUDE_MODEL_UNAVAILABLE"):
            subject.newest("claude-opus-7", proof)
        with self.assertRaisesRegex(subject.ModelRefusal, "CLAUDE_MODEL_UNAVAILABLE"):
            subject.newest("claude-unknown-5", proof)

    def probes(self, **changes: object) -> Path:
        row = {
            "model": "claude-haiku-5-5",
            "recorded_model": "claude-haiku-5-5",
            "effort": "low",
            "recorded_effort": "low",
            "observed_at": self.now,
            "accepted": True,
            "output": "agent recorded claude-haiku-5-5 effort=low",
            **changes,
        }
        path = self.root / "probes.jsonl"
        path.write_text(json.dumps(row) + "\n")
        return path

    def expire(self) -> None:
        cache = json.loads(self.cache.read_text())
        cache["staleAt"] = self.now
        self.cache.write_text(json.dumps(cache))

    def test_fresh_cache_precedes_probes_and_is_retained_with_digest(self) -> None:
        proof = subject.capture(self.cache, self.probes(accepted=False), now=self.now)
        self.assertEqual(proof["kind"], "cache")
        proof["payload"]["staleAt"] += 1
        with self.assertRaisesRegex(
            subject.ModelRefusal, "CLAUDE_MODEL_EVIDENCE_CHANGED"
        ):
            subject.models(proof)
        with patch.dict(
            "os.environ", {"CLAUDE_CONFIG_DIR": str(self.root / ".claude")}
        ):
            path = write_cache(
                self.root / ".claude/cache/model-catalog/fresh.json", now=self.now
            )
            self.assertEqual(
                subject.capture(now=self.now)["source"], str(path.resolve())
            )

    def test_stale_cache_requires_fresh_recorded_candidate_probes(self) -> None:
        self.expire()
        with self.assertRaisesRegex(
            subject.ModelRefusal, "CLAUDE_MODEL_EVIDENCE_REQUIRED"
        ):
            subject.capture(self.cache, now=self.now)
        proof = subject.capture(self.cache, self.probes(), now=self.now)
        self.assertEqual(proof["kind"], "probes")
        self.assertIsNone(subject.require_pair("claude-haiku-5-5", "low", proof))
        with self.assertRaisesRegex(subject.ModelRefusal, "CLAUDE_PROBE_STALE"):
            subject.models(proof, at=self.now + subject.PROBE_LIFETIME_MS)
        self.assertIsNone(subject.require_pair("claude-haiku-5-5", "low", proof))

    def test_old_only_probe_cannot_hide_newer_candidate_in_stale_cache(self) -> None:
        self.expire()
        proof = subject.capture(
            self.cache,
            self.probes(
                model="claude-haiku-4-5-20251001",
                recorded_model="claude-haiku-4-5-20251001",
                effort=None,
                recorded_effort=None,
                no_effort=True,
            ),
            now=self.now,
        )
        with self.assertRaisesRegex(subject.ModelRefusal, "CLAUDE_MODEL_NOT_NEWEST"):
            subject.require_pair("claude-haiku-4-5-20251001", None, proof)
        with self.assertRaisesRegex(
            subject.ModelRefusal, "CLAUDE_EFFORT_NOT_ENUMERATED"
        ):
            subject.require_pair("claude-haiku-5-5", "low", proof)

    def test_rejected_or_mismatching_probe_never_admits_the_pair(self) -> None:
        self.expire()
        proof = subject.capture(self.cache, self.probes(accepted=False), now=self.now)
        with self.assertRaisesRegex(
            subject.ModelRefusal, "CLAUDE_EFFORT_NOT_ENUMERATED"
        ):
            subject.require_pair("claude-haiku-5-5", "low", proof)
        with self.assertRaisesRegex(
            subject.ModelRefusal, "CLAUDE_PROBE_MODEL_MISMATCH"
        ):
            subject.capture(
                self.cache,
                self.probes(recorded_model="claude-haiku-4-5-20251001"),
                now=self.now,
            )
        for change in (
            {"effort": ""},
            {"output": "line\nline"},
            {"accepted": "yes"},
            {"observed_at": True},
        ):
            with (
                self.subTest(change=change),
                self.assertRaisesRegex(
                    subject.ModelRefusal, "CLAUDE_MODEL_EVIDENCE_INVALID"
                ),
            ):
                subject.capture(self.cache, self.probes(**change), now=self.now)

    def test_a_probe_only_rejected_candidate_never_blocks_its_family(self) -> None:
        def probe(model: str, accepted: bool) -> str:
            return json.dumps(
                {
                    "model": model,
                    "recorded_model": model,
                    "effort": "low",
                    "recorded_effort": "low",
                    "observed_at": self.now,
                    "accepted": accepted,
                    "output": f"agent recorded {model} effort=low",
                }
            )

        path = self.root / "probes.jsonl"
        path.write_text(
            probe("claude-haiku-5-5", True) + "\n" + probe("claude-haiku-6", False)
        )
        self.expire()
        proof = subject.capture(self.cache, path, now=self.now)
        self.assertEqual(proof["kind"], "probes")
        self.assertEqual(subject.newest("claude-haiku-5-5", proof), "claude-haiku-5-5")
        self.assertIsNone(subject.require_pair("claude-haiku-5-5", "low", proof))
        self.assertEqual(
            subject.resolve("claude-haiku-5-5", "low", proof),
            ("claude-haiku-5-5", "low"),
        )
        write_cache(self.cache, now=self.now, extra={"claude-haiku-6": ["low"]})
        self.expire()
        listed = subject.capture(self.cache, path, now=self.now)
        with self.assertRaisesRegex(
            subject.ModelRefusal,
            "CLAUDE_MODEL_NOT_NEWEST: claude-haiku-5-5 is older than catalogue-listed "
            "claude-haiku-6, which its probe rejected",
        ):
            subject.require_pair("claude-haiku-5-5", "low", listed)
        with self.assertRaisesRegex(
            subject.ModelRefusal, "CLAUDE_EFFORT_NOT_ENUMERATED: claude-haiku-6"
        ):
            subject.resolve("claude-haiku-5-5", "low", listed)

    def test_alias_in_tier_resolution_is_refused(self) -> None:
        path = self.root / "tier-resolution.json"
        payload = {
            "schema": "tier-resolution-v1",
            "runtime": "claude",
            "declared_at": "2026-10-08T08:00:00Z",
            "agents": [
                {
                    "agent": "Agent 1",
                    "record": "a.jsonl",
                    "assigned_tier": "economy",
                    "start_profile": "default",
                    "declared_model": "haiku",
                    "declared_effort": "low",
                }
            ],
        }
        path.write_text(json.dumps(payload))
        with self.assertRaisesRegex(
            tier_honouring.TierHonouringError, "CLAUDE_MODEL_ALIAS_REFUSED"
        ):
            tier_honouring.read_declaration(path)

    def test_probe_requires_the_measured_effort_and_no_effort_is_not_inheritance(
        self,
    ) -> None:
        self.expire()
        for changes, reason in (
            ({"recorded_effort": "high"}, "CLAUDE_PROBE_EFFORT_MISMATCH"),
            ({"effort": None, "recorded_effort": None}, "CLAUDE_PROBE_EFFORT_UNPROVEN"),
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(subject.ModelRefusal, reason),
            ):
                subject.capture(self.cache, self.probes(**changes), now=self.now)

    def test_cli_emits_retained_evidence_or_a_named_refusal(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        with (
            patch.object(subject.time, "time", return_value=self.now / 1000),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            self.assertEqual(subject.main(["--catalogue", str(self.cache)]), 0)
            self.assertEqual(json.loads(out.getvalue())["schema"], subject.SCHEMA)
            self.expire()
            self.assertEqual(subject.main(["--catalogue", str(self.cache)]), 1)
        self.assertTrue(err.getvalue().startswith("CLAUDE_MODEL_EVIDENCE_REQUIRED:"))

    def test_workflow_refuses_expired_evidence_before_calling_agent(self) -> None:
        node = shutil.which("node")
        if node is None:
            self.skipTest("Workflow script needs Node")
        script = wave_driver.render_launch_script(
            guide=Path("guide.md"),
            wave=1,
            agents=[
                {
                    "label": "Agent 1",
                    "brief": "brief.md",
                    "prompt": "read brief.md",
                    "model": "claude-haiku-5-5",
                    "effort": "low",
                    "model_evidence": self.proof,
                }
            ],
        ).replace("export const meta", "const meta")
        for at, expected in (
            (self.now, {"model": "claude-haiku-5-5", "effort": "low"}),
            (
                subject.expires_at(self.proof),
                "CLAUDE_MODEL_EVIDENCE_STALE: run wave_driver.py resume <run-id>, "
                "or prepare it again under the same run id if it never launched",
            ),
        ):
            program = (
                f"const args = {{launchedAt: {at}}}; let calls = []; const phase = () => {{}}; "
                "const parallel = fs => Promise.all(fs.map(f => f())); "
                "const agent = (prompt, options) => { calls.push({model:options.model, effort:options.effort}); }; "
                "try { await (async () => {"
                + script
                + "})(); console.log(JSON.stringify(calls[0])); } "
                "catch(e) { console.log(JSON.stringify(e.message)); if(calls.length) process.exit(2); }"
            )
            result = subprocess.run(
                [node, "--input-type=module"],
                input=program,
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertEqual(json.loads(result.stdout), expected)

    def test_malformed_and_expired_evidence_are_named_refusals(self) -> None:
        with self.assertRaisesRegex(
            subject.ModelRefusal, "CLAUDE_MODEL_EVIDENCE_REQUIRED"
        ):
            subject.models(None)
        for change, reason in (
            ({"resolved_at": self.now + 1}, "CLAUDE_MODEL_EVIDENCE_INVALID"),
            ({"kind": "unknown"}, "CLAUDE_MODEL_EVIDENCE_INVALID"),
        ):
            with (
                self.subTest(change=change),
                self.assertRaisesRegex(subject.ModelRefusal, reason),
            ):
                subject.models({**self.proof, **change}, at=self.now)
        with self.assertRaisesRegex(subject.ModelRefusal, "CLAUDE_CATALOGUE_STALE"):
            subject.models(self.proof, at=self.now + 3_600_000)
        for change in ({"version": 3}, {"catalog": {}}, {"fetchedAt": "yesterday"}):
            payload = {**copy.deepcopy(self.proof["payload"]), **change}
            self.cache.write_text(json.dumps(payload))
            with (
                self.subTest(change=change),
                self.assertRaisesRegex(
                    subject.ModelRefusal, "CLAUDE_MODEL_EVIDENCE_REQUIRED"
                ),
            ):
                subject.capture(self.cache, now=self.now)


class ClaudeModelEvidenceRefreshTests(unittest.TestCase):
    """IMPL-11: refresh the cache and derive fallback evidence from transcripts."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="claude-model-refresh-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.cache = write_cache(self.root / "catalogue.json")

    def test_every_toolkit_route_names_the_resolved_toolkit(self) -> None:
        routes = {
            name: value
            for name, value in vars(subject).items()
            if name.endswith("_COMMAND") and isinstance(value, str)
        }
        self.assertEqual(
            {
                "REFRESH_COMMAND": "python3 <resolved-toolkit>/tools/claude_models.py refresh",
                "RECORD_PROBES_COMMAND": (
                    "python3 <resolved-toolkit>/tools/claude_models.py record-probes "
                    "--workflow-dir <dir>"
                ),
            },
            routes,
        )

    def test_refresh_returns_fresh_cache_without_spawning_claude(self) -> None:
        fresh = evidence()
        with (
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(subject.subprocess, "run") as run,
            patch.object(subject, "capture", return_value=fresh) as capture,
        ):
            result = subject.refresh(timeout=12)
        self.assertEqual(fresh, result)
        run.assert_not_called()
        self.assertEqual(1, capture.call_count)

    def test_refresh_starts_one_headless_claude_and_captures_the_fresh_cache(
        self,
    ) -> None:
        completed = subprocess.CompletedProcess(["claude"], 0, stdout="OK\n", stderr="")
        fresh = evidence()
        no_cache = subject.ModelRefusal("no cache")
        with (
            patch.dict(
                "os.environ",
                {"CLAUDE_CODE_EFFORT_LEVEL": "low", "CLAUDE_EFFORT": "max"},
            ),
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(subject.subprocess, "run", return_value=completed) as run,
            patch.object(subject, "capture", side_effect=[no_cache, fresh]) as capture,
        ):
            result = subject.refresh(timeout=12)
        self.assertEqual(fresh, result)
        self.assertEqual(1, run.call_count)
        argv = run.call_args.args[0]
        # The advisory table's economy arm, read the way a launch reads it.
        economy, _effort = wave_driver.resolve_launch_pair(
            "economy", "default", toolkit=wave_driver.TOOLKIT_ROOT
        )
        self.assertEqual(argv[:4], ["/usr/bin/claude", "-p", "--model", economy])
        self.assertIn("--max-turns", argv)
        self.assertEqual(run.call_args.kwargs["timeout"], 12)
        self.assertNotIn("CLAUDE_CODE_EFFORT_LEVEL", run.call_args.kwargs["env"])
        self.assertNotIn("CLAUDE_EFFORT", run.call_args.kwargs["env"])
        self.assertEqual(2, capture.call_count)

    def test_refresh_force_spawns_headless_claude_even_when_cache_is_fresh(
        self,
    ) -> None:
        completed = subprocess.CompletedProcess(["claude"], 0, stdout="OK\n", stderr="")
        fresh = evidence()
        with (
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(subject.subprocess, "run", return_value=completed) as run,
            patch.object(subject, "capture", return_value=fresh) as capture,
        ):
            result = subject.refresh(timeout=12, force=True)
        self.assertEqual(fresh, result)
        self.assertEqual(1, run.call_count)
        self.assertEqual(2, capture.call_count)

    def test_refresh_waits_for_short_cache_before_one_headless_call(self) -> None:
        now = 1_800_000_000.0
        now_ms = now * 1000
        near_expiry = evidence(now=now_ms)
        near_expiry["payload"]["staleAt"] = now_ms + 300_000
        near_expiry["sha256"] = subject._digest(near_expiry["payload"])
        fresh = evidence(now=now_ms + 300_000)
        completed = subprocess.CompletedProcess(["claude"], 0, stdout="OK\n", stderr="")
        with (
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(subject.subprocess, "run", return_value=completed) as run,
            patch.object(
                subject, "capture", side_effect=[near_expiry, fresh]
            ) as capture,
            patch.object(subject.time, "time", return_value=now),
            patch.object(subject.time, "sleep") as sleep,
        ):
            self.assertEqual(fresh, subject.refresh())
        sleep.assert_called_once_with(300.0)
        self.assertEqual(1, run.call_count)
        self.assertEqual(2, capture.call_count)

    def test_refresh_names_its_wait_before_it_sleeps(self) -> None:
        now = 1_800_000_000.0
        now_ms = now * 1000
        near_expiry = evidence(now=now_ms)
        near_expiry["payload"]["staleAt"] = now_ms + 510_000
        near_expiry["sha256"] = subject._digest(near_expiry["payload"])
        fresh = evidence(now=now_ms + 510_000)
        completed = subprocess.CompletedProcess(["claude"], 0, stdout="OK\n", stderr="")
        expected = (
            "CLAUDE_MODEL_REFRESH_WAIT: the cache goes stale at 2027-01-15T08:08:30Z, "
            "inside the 600 s launch margin; waiting 510 s for it, then one headless call\n"
        )
        stderr = io.StringIO()
        with (
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(subject.subprocess, "run", return_value=completed) as run,
            patch.object(
                subject, "capture", side_effect=[near_expiry, fresh]
            ) as capture,
            patch.object(subject.time, "time", return_value=now),
            patch.object(subject.time, "sleep") as sleep,
            redirect_stderr(stderr),
        ):
            sleep.side_effect = lambda _seconds: self.assertEqual(
                expected, stderr.getvalue()
            )
            self.assertEqual(fresh, subject.refresh())
        sleep.assert_called_once_with(510.0)
        self.assertEqual(expected, stderr.getvalue())
        self.assertEqual(1, run.call_count)
        self.assertEqual(2, capture.call_count)

    def test_a_refresh_that_does_not_wait_prints_nothing(self) -> None:
        now = 1_800_000_000.0
        now_ms = now * 1000
        fresh = evidence(now=now_ms)
        completed = subprocess.CompletedProcess(["claude"], 0, stdout="OK\n", stderr="")
        no_cache = subject.ModelRefusal("no cache")
        for label, capture_results in (
            ("fresh cache", [fresh, fresh]),
            ("no cache", [no_cache, fresh]),
        ):
            with self.subTest(cache=label):
                stderr = io.StringIO()
                with (
                    patch.object(
                        subject.shutil, "which", return_value="/usr/bin/claude"
                    ),
                    patch.object(subject.subprocess, "run", return_value=completed),
                    patch.object(subject, "capture", side_effect=capture_results),
                    patch.object(subject.time, "time", return_value=now),
                    patch.object(subject.time, "sleep") as sleep,
                    redirect_stderr(stderr),
                ):
                    self.assertEqual(fresh, subject.refresh())
                    self.assertEqual((sleep.call_count, stderr.getvalue()), (0, ""))

    def test_a_refresh_without_a_fresh_catalogue_does_not_ask_for_another_refresh(
        self,
    ) -> None:
        completed = subprocess.CompletedProcess(["claude"], 0, stdout="OK\n", stderr="")
        capture_error = subject.ModelRefusal(
            "CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run "
            "`python3 <resolved-toolkit>/tools/claude_models.py refresh` or "
            "`python3 <resolved-toolkit>/tools/claude_models.py record-probes "
            "--workflow-dir <dir>`"
        )
        with (
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(subject.subprocess, "run", return_value=completed) as run,
            patch.object(subject, "capture", side_effect=capture_error) as capture,
            self.assertRaises(subject.ModelRefusal) as error,
        ):
            subject.refresh(timeout=1)
        self.assertEqual(
            "CLAUDE_MODEL_REFRESH_CAPTURE_FAILED: claude exited 0 but no fresh catalogue "
            "appeared under ~/.claude/cache/model-catalog; this is not a timeout, retry later",
            str(error.exception),
        )
        self.assertIs(error.exception.__cause__, capture_error)
        self.assertEqual(1, run.call_count)
        self.assertEqual(2, capture.call_count)

    def test_refresh_cli_reports_the_fixed_post_capture_refusal(self) -> None:
        completed = subprocess.CompletedProcess(["claude"], 0, stdout="OK\n", stderr="")
        capture_error = subject.ModelRefusal(
            "CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run "
            "`python3 <resolved-toolkit>/tools/claude_models.py refresh`"
        )
        stderr = io.StringIO()
        with (
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(subject.subprocess, "run", return_value=completed) as run,
            patch.object(subject, "capture", side_effect=capture_error),
            redirect_stderr(stderr),
        ):
            result = subject.main(["refresh"])
        message = (
            "CLAUDE_MODEL_REFRESH_CAPTURE_FAILED: claude exited 0 but no fresh catalogue "
            "appeared under ~/.claude/cache/model-catalog; this is not a timeout, retry later"
        )
        self.assertEqual(1, result)
        self.assertEqual(f"{message}\n", stderr.getvalue())
        self.assertEqual(45.0, run.call_args.kwargs["timeout"])

    def test_refresh_timeout_retains_timeout_refusal(self) -> None:
        capture_error = subject.ModelRefusal("no starting catalogue")
        with (
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(
                subject.subprocess,
                "run",
                side_effect=subprocess.TimeoutExpired(["claude"], timeout=1),
            ),
            patch.object(subject, "capture", side_effect=capture_error),
            self.assertRaises(subject.ModelRefusal) as error,
        ):
            subject.refresh(timeout=1)
        self.assertEqual(
            "CLAUDE_MODEL_REFRESH_TIMEOUT: headless Claude exceeded 1s",
            str(error.exception),
        )

    def test_refresh_nonzero_exit_retains_failure_refusal(self) -> None:
        completed = subprocess.CompletedProcess(
            ["claude"], 2, stdout="", stderr="catalogue fetch failed\n"
        )
        capture_error = subject.ModelRefusal("no starting catalogue")
        with (
            patch.object(subject.shutil, "which", return_value="/usr/bin/claude"),
            patch.object(subject.subprocess, "run", return_value=completed),
            patch.object(subject, "capture", side_effect=capture_error),
            self.assertRaises(subject.ModelRefusal) as error,
        ):
            subject.refresh(timeout=1)
        self.assertEqual(
            "CLAUDE_MODEL_REFRESH_FAILED: claude exited 2: catalogue fetch failed",
            str(error.exception),
        )

    def test_recorded_probe_lines_are_derived_from_native_transcripts(self) -> None:
        path = self.root / "agent-native.jsonl"
        timestamp = "2026-10-09T10:00:00.125Z"
        path.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "timestamp": timestamp,
                    "effort": "xhigh",
                    "message": {
                        "model": "claude-haiku-5-5",
                        "content": [{"type": "text", "text": "done"}],
                        "stop_reason": "end_turn",
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )
        probes = subject.record_probes(transcripts=[path])
        self.assertEqual(1, len(probes))
        self.assertEqual(probes[0]["model"], "claude-haiku-5-5")
        self.assertEqual(probes[0]["effort"], "xhigh")
        self.assertEqual(probes[0]["observed_at"], 1_791_540_000_125)
        self.assertEqual(probes[0]["recorded_model"], "claude-haiku-5-5")
        self.assertEqual(probes[0]["recorded_effort"], "xhigh")

    def test_stale_cache_refusal_names_the_refresh_command(self) -> None:
        stale = json.loads(self.cache.read_text(encoding="utf-8"))
        stale["staleAt"] = 1
        self.cache.write_text(json.dumps(stale), encoding="utf-8")
        with self.assertRaises(subject.ModelRefusal) as error:
            subject.capture(self.cache, now=10)
        self.assertEqual(
            "CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run "
            "`python3 <resolved-toolkit>/tools/claude_models.py refresh` or "
            "`python3 <resolved-toolkit>/tools/claude_models.py record-probes "
            "--workflow-dir <dir>`",
            str(error.exception),
        )

    def write_transcript(self, name: str, *rows: dict[str, object]) -> Path:
        path = self.root / "workflow" / f"agent-{name}.jsonl"
        path.parent.mkdir(exist_ok=True)
        path.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        return path

    @staticmethod
    def returned(model: str, timestamp: str, **effort: object) -> dict[str, object]:
        return {
            "type": "assistant",
            "timestamp": timestamp,
            **effort,
            "message": {
                "model": model,
                "content": [{"type": "text", "text": "done"}],
                "stop_reason": "end_turn",
            },
        }

    def test_a_workflow_directory_skips_transcripts_that_observe_no_model(
        self,
    ) -> None:
        aborted = self.write_transcript(
            "aborted",
            {"type": "user", "message": {"content": "task"}},
            {
                "type": "assistant",
                "timestamp": "2026-10-09T10:00:00.000Z",
                "effort": "max",
                "message": {
                    "model": "claude-opus-5-5",
                    "content": [{"type": "tool_use", "name": "Bash"}],
                    "stop_reason": "tool_use",
                },
            },
        )
        # A spend-limit notice the harness writes after the model's own rows.
        self.write_transcript(
            "limited",
            self.returned("claude-opus-5-5", "2026-10-09T10:05:00.000Z", effort="max"),
            self.returned("<synthetic>", "2026-10-09T10:06:00.000Z"),
        )
        self.write_transcript(
            "finished",
            self.returned("claude-opus-5-5", "2026-10-09T10:07:00.000Z", effort="max"),
        )
        skipped: list[str] = []
        probes = subject.record_probes(
            workflow_dir=self.root / "workflow", skipped=skipped
        )
        self.assertEqual(
            [("claude-opus-5-5", "max", 1_791_540_420_000.0)],
            [(p["model"], p["effort"], p["observed_at"]) for p in probes],
        )
        self.assertEqual(
            [
                f"CLAUDE_PROBE_TRANSCRIPT_INVALID: {aborted} has no returned "
                "assistant record of a canonical model"
            ],
            skipped,
        )

    def test_a_named_transcript_without_an_effort_proves_no_effort(self) -> None:
        bare = self.write_transcript(
            "bare", self.returned("claude-haiku-5-5", "2026-10-09T10:00:00.000Z")
        )
        with self.assertRaises(subject.ModelRefusal) as refused:
            subject.record_probes(transcripts=[bare])
        self.assertEqual(
            f"CLAUDE_PROBE_TRANSCRIPT_INVALID: {bare} records no effort",
            str(refused.exception),
        )
        with self.assertRaises(subject.ModelRefusal) as empty:
            subject.record_probes(workflow_dir=self.root / "workflow")
        self.assertEqual(
            "CLAUDE_PROBE_TRANSCRIPT_REQUIRED: no transcript under "
            f"{self.root / 'workflow'} records a native observation: "
            f"CLAUDE_PROBE_TRANSCRIPT_INVALID: {bare} records no effort",
            str(empty.exception),
        )

    def test_refresh_without_a_claude_binary_leaves_the_cache_untouched(self) -> None:
        before = self.cache.read_bytes()
        with (
            patch.object(subject.shutil, "which", return_value=None),
            patch.object(subject, "capture") as capture,
            self.assertRaisesRegex(
                subject.ModelRefusal, "CLAUDE_MODEL_REFRESH_BINARY_MISSING"
            ),
        ):
            subject.refresh()
        capture.assert_not_called()
        self.assertEqual(before, self.cache.read_bytes())


if __name__ == "__main__":
    unittest.main()
