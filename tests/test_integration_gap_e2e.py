"""An orchestrator integration commit a final close adopts reaches the closing outcome.

v157 CR-01, measured on the toolkit's own G-408 item-1 cycle: the orchestrator
committed a repair between waves 1 and 2 and another after a failed final close, the
second final close adopted both with `--integration-path`/`--integration-repair`,
`launch-verify` admitted the attempt and its verification was clean, and
`launch-outcome` then refused the range between the waves. Every reader of a gap
between a round's collections now applies one rule, so `launch-verify` and the
outcome admit the same commits, in both artifact layouts.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

from tests import test_delivery_flow_e2e as base
from tools import wave_driver

if TYPE_CHECKING:
    _Fixture = base.DeliveryFlowFixture
else:
    _Fixture = object

GAP_REFUSAL = "lifecycle gap contains non-lifecycle paths: src/between.py"
VERIFY_REFUSAL = "change non-lifecycle paths no admission covers: src/between.py"


class _IntegrationGapChain(_Fixture):
    """Two waves with orchestrator integration commits, adopted at the final close."""

    def tool(self, script: str, *arguments: str) -> tuple[int, str, str]:
        """Run one toolkit CLI in the fixture repository; its exit is the caller's."""
        completed = subprocess.run(
            [sys.executable, str(base.ROOT / "tools" / script), *arguments],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        return completed.returncode, completed.stdout, completed.stderr

    def integration_commit(self, relative: str, message: str) -> str:
        """Commit an orchestrator repair through the P1 index-commit route."""
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("VALUE = 'integration'\n", encoding="utf-8")
        base.git(self.root, "add", "--", relative)
        message_file = self.directory / f"{Path(relative).stem}-message.txt"
        message_file.write_text(message + "\n", encoding="utf-8")
        code, out, err = self.tool(
            "lifecycle_gate_dispatch.py",
            "--root",
            str(self.root),
            "--commit-index",
            "--targeted-gate",
            "--message-file",
            str(message_file),
        )
        self.assertEqual(0, code, f"P1 commit of {relative} refused: {err or out}")
        return base.git(self.root, "rev-parse", "HEAD")

    def final_close(
        self, run_id: str, gate: str, extra: tuple[str, ...] = ()
    ) -> tuple[int, dict[str, Any]]:
        code, out, err = self.tool(
            "wave_driver.py",
            "close-round",
            "2",
            run_id,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(base.ROOT),
            "--skip",
            "retain=fixture writer did not launch a Workflow",
            "--final",
            "--gate-command",
            gate,
            "--no-context-budget",
            *extra,
        )
        try:
            return code, dict(json.loads(out))
        except ValueError:
            self.fail(f"close-round printed no JSON (exit {code}): {err or out}")

    def doctored(self, collection: Path, *, keep_reason: bool) -> Path:
        """A copy whose adoption of `src/between.py` names no commit, or is absent."""
        data = json.loads(collection.read_text(encoding="utf-8"))
        rows = data["integration_repair"]
        if keep_reason:
            for row in rows:
                if row["path"] == "src/between.py":
                    row["reason"] = "an orchestrator repair between the waves"
        else:
            data["integration_declaration"].remove("src/between.py")
            data["integration_repair"] = [
                row for row in rows if row["path"] != "src/between.py"
            ]
        label = "reason" if keep_reason else "undeclared"
        copy = self.directory / f"collect-{label}.json"
        copy.write_text(json.dumps(data), encoding="utf-8")
        return copy

    def test_an_adopted_integration_commit_between_waves_reaches_the_closing_outcome(
        self,
    ) -> None:
        path = "integration_gap"
        self.prepare(path, "gap-run-1", wave=1)
        self.writer_commits("gap-run-1")
        self.assertEqual("ok", self.close_round(path, "gap-run-1", 1)["status"])
        self.retain_final_writer_captures("gap-run-1")
        between = self.integration_commit(
            "src/between.py", "test: integration repair between waves [IMPL-1]"
        )
        self.prepare(path, "gap-run-2", wave=2)
        self.writer_commits("gap-run-2")
        code, failed = self.final_close("gap-run-2", "python3 -c 'raise SystemExit(1)'")
        self.assertNotEqual(0, code)
        self.assertEqual("failed", failed["status"])
        after = self.integration_commit(
            "src/after.py",
            "fix: integration repair after a failed final close [IMPL-2]",
        )
        adoption = (
            "--integration-path",
            "src/between.py",
            "--integration-repair",
            f"src/between.py=orchestrator integration commit {between[:8]}",
            "--integration-path",
            "src/after.py",
            "--integration-repair",
            f"src/after.py=orchestrator integration commit {after[:8]}",
        )
        code, closed = self.final_close(
            "gap-run-2", "python3 -c 'print(\"fixture gate\")'", adoption
        )
        self.assertEqual((0, "ok"), (code, closed["status"]))
        final_collection = self.records / "gap-run-2" / "collect.json"
        self.assertEqual(
            ["src/after.py", "src/between.py"],
            json.loads(final_collection.read_text(encoding="utf-8"))[
                "integration_declaration"
            ],
        )
        self.retain_final_writer_captures("gap-run-2")
        implementation = self.stub_implementation_report(
            path,
            ("gap-run-1", "gap-run-2"),
            wave_status=(
                "wave 1: blocked — the first wave closed before final integration; "
                "wave 2: 0 (marker present, log 13B)"
            ),
        )
        collections = (
            self.records / "gap-run-1" / "collect.json",
            final_collection,
        )
        readings = self.directory / "required-readings.json"
        readings.write_text("[]\n", encoding="utf-8")
        verified = self.step(
            path,
            "launch-verify",
            "wave_driver.py",
            "launch-verify",
            "--root",
            str(self.root),
            "--toolkit",
            str(base.ROOT),
            "--guide",
            self.guide,
            "--report",
            implementation,
            "--head",
            base.git(self.root, "rev-parse", "HEAD"),
            "--wave",
            "2",
            "--required-readings",
            str(readings),
            "--model",
            "opus",
            "--effort",
            "high",
            "--run-nonce",
            f"fixture-{path}",
            "--out",
            str(self.records / f"verify-{path}"),
            "--claude-catalogue",
            str(self.claude_catalogue),
            *(
                part
                for collection in collections
                for part in ("--collection", str(collection))
            ),
            "--cards",
            "IMPL-1",
            "--cards",
            "IMPL-2",
            *adoption,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        verification = self._verification_report(
            implementation,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "verified"},
            log_path=path,
        )
        observed = self.observe_verify(path)
        self.commit_observation(observed)
        self.assertEqual("verify clean", self.resume(path, verification)["phase"])
        outcome_collections = (
            *collections,
            self.records / f"verify-{path}" / "collect-final.json",
        )
        launched = self.launch_outcome(
            path, verification, outcome_collections, include_ledger=False
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launched["status"], launched["command"])
        )

        # The two gap derivers refuse together once the adoption names no commit,
        # or once the path is not adopted at all (the negative controls).
        head = base.git(self.root, "rev-parse", "HEAD")
        for keep_reason in (True, False):
            doctored = self.doctored(final_collection, keep_reason=keep_reason)
            label = "reason" if keep_reason else "undeclared"
            with self.subTest(control=label):
                with self.assertRaisesRegex(
                    wave_driver.WaveDriverError, VERIFY_REFUSAL
                ):
                    wave_driver._collect_between_collections(
                        root=self.root,
                        collections=(collections[0], doctored),
                        guide=self.guide,
                        wave=2,
                        admitted_head=head,
                        output=self.directory / f"verify-control-{label}",
                        toolkit=base.ROOT,
                    )
                with self.assertRaisesRegex(wave_driver.WaveDriverError, GAP_REFUSAL):
                    wave_driver._outcome_collections_with_gaps(
                        self.root,
                        (collections[0], doctored),
                        head,
                        "",
                        0,
                        self.directory / f"outcome-control-{label}",
                    )

        self.finish_closing_outcome(path, verification, outcome_collections, observed)


class LegacyIntegrationGapTests(_IntegrationGapChain, base.DeliveryFlowFixture):
    pass


class NewIntegrationGapTests(_IntegrationGapChain, base.DeliveryFlowFixture):
    artifact_root = base.LAYOUT_NEW_ROOT
