"""Exercise the two-run `--with-run` chain through its terminal outcome."""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests import test_delegated_pipeline_integrity as integrity
from tests.artifact_layout import identity
from tools import wave_driver, workflow_codex

PROVENANCE = tuple(
    identity(f"docs/audits/pragmatic-review-report-v165.md#{finding}")
    for finding in ("CR-03", "CR-05", "CR-06")
) + tuple(
    identity(f"docs/audits/pragmatic-review-report-v164.md#{finding}")
    for finding in ("CR-05", "CR-06")
)
PACKAGE = (
    base.FixtureCard("IMPL-1", "OP-01", 1, "tests/test_lightweight_contract.py"),
    base.FixtureCard("IMPL-2", "OP-02", 1, "tests/test_with_run_chain_e2e.py"),
)


class WithRunChainCell(base.DeliveryFlowFixture):
    fixture_runtime: Path
    class_step_log: Path

    package_cards = PACKAGE

    def _executor_decision(self) -> None:
        path = self.root / "docs/cycle-state/fixture-executor-decisions.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "# Fixture executor decision\n\n"
            "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            "| E-01 | claude-code:00000000-0000-4000-8000-000000000001 | codex | all | fixture Workflow pipeline | operator fixture | approved |\n",
            encoding="utf-8",
        )
        base.git(
            self.root, "add", "--", "docs/cycle-state/fixture-executor-decisions.md"
        )
        base.git(
            self.root,
            "commit",
            "--quiet",
            "--message",
            "docs: approve fixture executor [IMPL-1]",
        )

    def _prepare_delegated(self, run_id: str) -> dict[str, Any]:
        self._executor_decision()
        self._workflow_prepare = True
        environment = dict(os.environ)
        environment["PLUMBRULE_CODEX_BINARY"] = str(self.fixture_runtime)
        try:
            return self.prepare(
                "with_run",
                run_id,
                cards="IMPL-1",
                environment=environment,
            )
        finally:
            del self._workflow_prepare

    @staticmethod
    def _test_modules_by_layout(
        launch: dict[str, Any], agent: str
    ) -> dict[str, list[str]]:
        call = next(
            row
            for row in json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
            if row["agent"] == agent
        )
        scope: dict[str, list[str]] = call["writer_dispatch"]["test_scope"][
            "test_modules_by_layout"
        ]
        return scope

    def _delegated_delivery(self, run_id: str) -> tuple[str, Path, str, str]:
        launcher_prompt, _returned, _stage_model, _stage_effort = (
            self._delegated_measure_only_return(run_id)
        )
        launch = json.loads(
            (self.records / run_id / "launch-input.json").read_text(encoding="utf-8")
        )
        call = next(
            row
            for row in json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
            if row["agent"] == "Agent 1"
        )
        spec = json.loads(Path(call["workflow_executor"]).read_text(encoding="utf-8"))
        model, effort = spec["model"], spec["effort"]
        worktree = Path(spec["worktree"])
        delivered = "tests/test_lightweight_contract.py"
        target = worktree / delivered
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            "import unittest\n\n\n"
            "class LightweightContractTests(unittest.TestCase):\n"
            "    def test_fixture_contract(self) -> None:\n"
            "        self.assertEqual(2, 1 + 1)\n",
            encoding="utf-8",
        )
        base.git(worktree, "add", "--", delivered)
        base.git(
            worktree,
            "commit",
            "--quiet",
            "--message",
            "test: add lightweight contract [IMPL-1]",
            "--message",
            f"Executed-by: codex {model} {effort} (delegated)",
        )
        commit = base.git(worktree, "rev-parse", "HEAD")
        temporary = self.directory / "delegated-tmp"
        temporary.mkdir(exist_ok=True)
        command = (
            f"env TMPDIR={shlex.quote(str(temporary))} python3 -m unittest "
            "tests.test_lightweight_contract"
        )
        measured = subprocess.run(
            shlex.split(command),
            cwd=worktree,
            env={**base.child_environment(None), "PYTHONDONTWRITEBYTECODE": "1"},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, measured.returncode, measured.stdout + measured.stderr)
        integrity.record_corpus_check(
            spec, command=shlex.split(command), commit=commit, cwd=str(worktree)
        )

        body = (
            "Agent 1 — Workstream A: fixture first — complete\n"
            "IMPL-1: OK\nTerminal state: complete"
        )
        delivery = json.dumps([delivered], separators=(",", ":"))
        output = (
            "CODEX-EXIT=0\n"
            f"CODEX-MODEL={model}\n"
            f"CODEX-EFFORT={effort}\n"
            "CODEX-SANDBOX=workspace-write\n"
            'CODEX-USAGE={"type":"turn.completed","usage":{}}\n'
            f"CODEX-DELIVERY={delivery}\nWRAPPER-EXIT=0\n"
            f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
        )
        prefix = Path(spec["prefix"])
        Path(str(prefix) + ".out").write_text(output, encoding="utf-8")
        digest = hashlib.sha256(output.encode()).hexdigest()
        Path(str(prefix) + ".done").write_text(digest + "\n", encoding="utf-8")
        returned = (
            f"CODEX-OUT-SHA256={digest}\nCODEX-EXIT=0\nWRAPPER-EXIT=0\n"
            f"CODEX-DELIVERY={delivery}\n"
            f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
        )
        Path(str(prefix) + ".launcher-return.txt").write_text(
            returned, encoding="utf-8"
        )
        Path(str(prefix) + ".integration.md").write_text(
            "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| IMPL-1 | test | {command} | 0 | PASS: one test | {commit} | {commit} |\n",
            encoding="utf-8",
        )
        record = Path(call["record"])
        rows = [
            json.loads(line)
            for line in record.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        for row in rows:
            if row.get("payload", {}).get("type") == "task_complete":
                row["payload"]["last_agent_message"] = body
        record.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        stages = call["workflow_stages"]
        launcher = next(stage for stage in stages if stage["role"] == "launcher")
        integration = next(stage for stage in stages if stage["role"] == "integrator")
        launcher_dir = self.directory / "workflow-delegated-launcher"
        integrator_dir = self.directory / "workflow-delegated-integrator"
        self._workflow_transcript(
            launcher_prompt,
            launcher_dir,
            "with-run-launcher",
            assistant_text=returned,
            model=launcher["model"],
            effort=launcher["effort"],
            session_id="00000000-0000-4000-8000-000000000001",
        )
        self._workflow_transcript(
            integration["prompt"],
            integrator_dir,
            "with-run-integrator",
            assistant_text="fixture integrator\nREMEASUREMENT=PASS",
            model=integration["model"],
            effort=integration["effort"],
        )

        valid = Path(str(prefix) + ".integration.md")
        valid_text = valid.read_text(encoding="utf-8")
        integrity.corpus_ledger_path(spec).unlink()
        table_only = workflow_codex.close_receipts({"agents": [launch["agents"][0]]})
        self.assertEqual(len(table_only), 0)
        self.assertIn("writer_checks.py ledger", table_only.refusals[0]["reason"])
        integrity.record_corpus_check(
            spec, command=shlex.split(command), commit=commit, cwd=str(worktree)
        )
        for command_variant in (
            command.replace(
                "tests.test_lightweight_contract",
                "tests.test_lightweight_contract.LightweightContractTests",
            ),
            command.replace(
                "env TMPDIR=",
                "env LIFECYCLE_GATE_SCOPE=staged-artifact TMPDIR=",
            ),
        ):
            integrity.record_corpus_check(
                spec,
                command=shlex.split(command_variant),
                commit=commit,
                cwd=str(worktree),
            )
            valid.write_text(
                valid_text.replace(command, command_variant, 1), encoding="utf-8"
            )
            receipts = workflow_codex.close_receipts({"agents": [launch["agents"][0]]})
            self.assertEqual(1, len(receipts.refusals))
            self.assertEqual(
                True,
                receipts.refusals[0]["reason"].startswith(
                    "DELEGATED_REMEASUREMENT_REQUIRED:"
                ),
                receipts.refusals[0]["reason"],
            )
        valid.write_text(valid_text, encoding="utf-8")
        integrity.record_corpus_check(
            spec, command=shlex.split(command), commit=commit, cwd=str(worktree)
        )
        return commit, launcher_dir, command, digest

    def _writer_delivery(self, run_id: str) -> tuple[Path, str]:
        """Commit the sibling writer's module and its `_2` shard, retain its transcript."""
        launch = json.loads(
            (self.records / run_id / "launch-input.json").read_text(encoding="utf-8")
        )
        agent = launch["agents"][0]
        worktree = Path(agent["worktree"])
        for target, text in (
            ("tests/test_with_run_chain_e2e.py", "VALUE = 'writer module'\n"),
            ("tests/test_with_run_chain_e2e_2.py", "VALUE = 'writer shard'\n"),
        ):
            (worktree / target).parent.mkdir(parents=True, exist_ok=True)
            (worktree / target).write_text(text, encoding="utf-8")
            base.git(worktree, "add", "--", target)
        base.git(
            worktree,
            "commit",
            "--quiet",
            "--message",
            "test: update chain module and its shard [IMPL-2]",
        )
        directory = self.directory / "workflow-writer"
        self._workflow_transcript(
            agent["prompt"],
            directory,
            "with-run-writer",
            assistant_text="fixture writer complete",
            model=agent["model"],
            effort=agent["effort"],
        )
        transcript = directory / "agent-with-run-writer.jsonl"
        rows = [
            json.loads(line)
            for line in transcript.read_text(encoding="utf-8").splitlines()
        ]
        rows[-1]["agentId"] = f"{agent['name'].lower().replace(' ', '-')}/writer"
        rows[-1]["timestamp"] = datetime.now(UTC).isoformat()
        transcript.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        return directory, str(launch["base"])

    def _assert_unowned_collect_refusal(self, guide: str, wave: int) -> None:
        negative = self.directory / "unowned-collect"
        negative.mkdir()
        root = negative / "repository"
        subprocess.run(
            ["git", "clone", "--shared", "--quiet", str(self.root), str(root)],
            env=base.child_environment(None),
            check=True,
            capture_output=True,
            text=True,
        )
        base.git(root, "config", "user.email", "fixture@example.com")
        base.git(root, "config", "user.name", "Fixture")
        expected = base.git(root, "rev-parse", "HEAD")
        unowned = root / "src/unowned.py"
        unowned.parent.mkdir(parents=True, exist_ok=True)
        unowned.write_text("VALUE = 'unowned'\n", encoding="utf-8")
        base.git(root, "add", "--", "src/unowned.py")
        base.git(
            root,
            "commit",
            "--quiet",
            "--message",
            "chore: add unowned fixture byte [IMPL-1]",
        )
        capture_path = negative / "capture.json"
        captured = base.run_toolkit_step(
            self,
            "unowned_collect",
            "capture",
            "round_evidence.py",
            [
                "capture",
                "--root",
                str(root),
                "--expected-base",
                expected,
                "--integration-owner",
                "orchestrator:integration",
            ],
            cwd=root,
        )
        capture_path.write_text(json.dumps(captured), encoding="utf-8")
        refused = base.run_toolkit_step(
            self,
            "unowned_collect",
            "collect",
            "round_evidence.py",
            [
                "collect",
                "--root",
                str(root),
                "--guide",
                guide,
                "--wave",
                str(wave),
                "--capture",
                str(capture_path),
                "--admitted-head",
                base.git(root, "rev-parse", "HEAD"),
                "--integration-only",
                "--cards",
                "IMPL-1",
            ],
            cwd=root,
            refusal=(1, "outside guide ownership"),
        )
        self.assertEqual(True, "refusal" in refused)

    def exercise_with_run(self, path: str) -> None:
        layout = "new" if self.artifact_root == base.LAYOUT_NEW_ROOT else "legacy"
        cell = next(
            candidate
            for candidate in chain.CHAIN_MATRIX
            if (candidate.layout, candidate.shape) == (layout, "with-run")
        )
        self.assertEqual((PROVENANCE, "terminal"), (cell.provenance, cell.steps[-1]))
        delegated_id, native_id = f"{path}-delegated", f"{path}-native"
        self._prepare_delegated(delegated_id)
        delegated_commit, launcher_dir, _command, _digest = self._delegated_delivery(
            delegated_id
        )
        delegated_launch = json.loads(
            (self.records / delegated_id / "launch-input.json").read_text(
                encoding="utf-8"
            )
        )
        delegated_scope = self._test_modules_by_layout(delegated_launch, "Agent 1")
        self.assertEqual(
            ["tests/test_lightweight_contract.py"], delegated_scope["default"]
        )
        self.assertEqual(
            ["tests/test_lightweight_contract.py"],
            delegated_scope["PLUMBRULE_TEST_ARTIFACT_LAYOUT=new"],
        )
        delegated_base = delegated_launch["base"]

        self.prepare(path, native_id, cards="IMPL-2")
        native_launch = json.loads(
            (self.records / native_id / "launch-input.json").read_text(encoding="utf-8")
        )
        native_scope = self._test_modules_by_layout(native_launch, "Agent 2")
        self.assertEqual(["tests/test_with_run_chain_e2e.py"], native_scope["default"])
        self.assertEqual(
            ["tests/test_with_run_chain_e2e.py"],
            native_scope["PLUMBRULE_TEST_ARTIFACT_LAYOUT=new"],
        )
        native_base = native_launch["base"]
        reservations = base.git(
            self.root, "rev-list", "--reverse", f"{delegated_base}..{native_base}"
        ).splitlines()
        self.assertEqual(1, len(reservations))
        writer_dir, captured_base = self._writer_delivery(native_id)
        self.assertEqual(native_base, captured_base)
        self.assertEqual(False, delegated_base == native_base)

        unowned = self.root / "src/unowned.py"
        unowned.parent.mkdir(parents=True, exist_ok=True)
        unowned.write_text("VALUE = 'unowned'\n", encoding="utf-8")
        close_extra = (
            "--with-run",
            delegated_id,
            "--workflow-dir",
            str(launcher_dir),
            "--workflow-dir",
            str(self.directory / "workflow-delegated-integrator"),
            "--workflow-dir",
            str(writer_dir),
        )
        refused = subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "tools/wave_driver.py"),
                "close-round",
                "1",
                native_id,
                "--root",
                str(self.root),
                "--records-root",
                str(self.records),
                "--toolkit",
                str(base.ROOT),
                *close_extra,
            ],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            (1, "failed", True),
            (
                refused.returncode,
                json.loads(refused.stdout)["status"],
                "integrate/dirty:" in refused.stdout,
            ),
            refused.stdout + refused.stderr,
        )
        unowned.unlink()

        integration_path = "src/integrator.py"
        (self.root / integration_path).write_text(
            "VALUE = 'declared integration'\n", encoding="utf-8"
        )
        message = self.directory / "with-run-integration-message.txt"
        message.write_text(
            "chore: integrate with-run fixture [IMPL-1, IMPL-2]\n",
            encoding="utf-8",
        )
        closed = self.close_round(
            path,
            native_id,
            1,
            final=True,
            retain=True,
            extra=(
                *close_extra,
                "--message-file",
                str(message),
                "--integration-path",
                integration_path,
                "--integration-repair",
                f"{integration_path}=approved fixture integration without a gap commit",
            ),
        )
        self.assertEqual("ok", closed["status"])
        collection = self.records / native_id / "collect.json"
        self.assertEqual(
            sorted((delegated_base, native_base)),
            sorted(wave_driver._collection_bases(collection)),
        )
        self.assertEqual(
            "VALUE = 'declared integration'",
            base.git(self.root, "show", f"HEAD:{integration_path}").strip(),
        )
        self.assertEqual(
            True,
            "[IMPL-1, IMPL-2]"
            in base.git(self.root, "show", "-s", "--format=%s", "HEAD"),
        )
        self._assert_unowned_collect_refusal(self.guide, 1)

        report = self.stub_implementation_report(
            path,
            (native_id,),
            cards=("IMPL-1", "IMPL-2"),
            wave_status="wave 1: 0 (marker present, log 13B)",
        )
        report_kit = self.records / f"{path}-{native_id}-report-kit"
        card_section = (
            (report_kit / "signer-brief.md")
            .read_text(encoding="utf-8")
            .split("## Card IDs\n\n", 1)[1]
            .split("\n\n", 1)[0]
        )
        basis = json.loads(
            (report_kit / "signer-run/signer-route.json").read_text(encoding="utf-8")
        )["basis"]["outcomes"]
        self.assertEqual(
            [identity(f"{self.guide}#IMPL-1"), identity(f"{self.guide}#IMPL-2")],
            [identity(item) for item in basis],
        )
        self.assertEqual(
            [identity(item) for item in basis],
            [identity(line[3:-1]) for line in card_section.splitlines()],
        )

        verified = self.launch_verify(
            path,
            report,
            collections=(collection,),
            cards=("IMPL-1", "IMPL-2"),
            wave=1,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        verify_dir = self.records / f"verify-{path}"
        self.assertEqual(
            True,
            "orchestrator:integration"
            in (verify_dir / "merged-collection.json").read_text(encoding="utf-8"),
        )
        within = list(
            (verify_dir / "integration-collections").glob(
                "collection-within-collection-*.json"
            )
        )
        self.assertEqual(1, len(within))
        within_collection = json.loads(within[0].read_text(encoding="utf-8"))
        within_record = within_collection["terminal_records"][0]
        self.assertEqual(
            (delegated_base, native_base),
            (within_record["expected_base"], within_record["final_head"]),
        )
        gap_owner = within_record["owner"]
        self.assertEqual(
            True,
            gap_owner in (verify_dir / "readiness.json").read_text(encoding="utf-8"),
        )
        verifier_report = self._verification_report(
            report,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "verified"},
            log_path=path,
        )
        observed = self.observe_verify(path)
        self.commit_observation(observed)
        resumed = self.resume(path, verifier_report)
        self.assertEqual("verify clean", resumed["phase"])
        launched = self.launch_outcome(
            path,
            verifier_report,
            collections=(collection, verify_dir / "collect-final.json"),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"),
            (launched["status"], launched["command"]),
        )
        outcome_collection = json.loads(
            (self.records / f"outcome-{path}" / "merged-collection.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(
            sorted((delegated_base, native_base)),
            sorted(
                writer["terminal_receipt"]["expected_base"]
                for writer in outcome_collection["writers"]
                if writer["owner"] in {"agent-2/writer", "fixture-executor"}
            ),
        )
        self.finish_closing_outcome(
            path,
            verifier_report,
            (collection,),
            observed,
        )
        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(
            list(chain.THROUGH_TERMINAL), chain.logged_chain_steps(records)
        )


class LegacyWithRunChainTests(WithRunChainCell):
    artifact_root = base.LEGACY_ROOT

    def test_with_run(self) -> None:
        self.exercise_with_run("legacy_with_run_chain")


if __name__ == "__main__":
    import unittest

    unittest.main()
