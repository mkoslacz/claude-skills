"""Account-free guard/order regressions; no runtime or sandbox qualification claims."""

from __future__ import annotations

import argparse
import copy
import io
import json
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from tools import codex_thread, protected_codex, protected_workspace, round_evidence


class ProtectedCodexGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="protected-codex-guards-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name).resolve()
        self.root = self.directory / "source"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Protected guard fixture")
        self.git("config", "user.email", "guards@example.invalid")
        self.guide = "docs/impl-guides/guide.md"
        self.report = "implementation-report.md"
        self.cards = ["IMPL-122", "IMPL-126", "IMPL-127"]
        (self.root / self.guide).parent.mkdir(parents=True)
        (self.root / self.guide).write_text(
            "# Guide\n\n" + "\n".join(f"## IMPL-{n}: card" for n in range(120, 128))
        )
        (self.root / self.report).write_text(
            "# Implementation Report\n\n"
            f"**Source:** `{self.guide}`, `none`\n\n"
            f"## Summary\n- **Source guide:** `{self.guide}`\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "\n".join(
                f"| `{self.guide}#{card}` | implemented | fixture |"
                for card in self.cards
            )
            + f"\n\n## Handoff\n- Source: `{self.guide}`\n"
        )
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        self.head = self.git("rev-parse", "HEAD")
        self.context = self.directory / "context.json"
        self.metadata = {
            "orchestrator_runtime": "codex",
            "execution_runtime": "codex",
            "task_class": "verification",
            "calls": str(self.directory / "calls.json"),
            "record": str(self.directory / "native.json"),
            "protected_dispatch": {
                "root": str(self.root),
                "expected_base": self.head,
                "instruction": f"/impl-verify {self.guide} {self.report}",
                "envelope": {"model": "gpt-6.1-sol", "effort": "ultra"},
            },
        }
        self.context.write_text(json.dumps(self.metadata))

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def args(self) -> argparse.Namespace:
        return argparse.Namespace(
            socket=None,
            launch_context=self.context,
            orchestrator_runtime="codex",
            cd=self.root,
            log=self.directory / "log.jsonl",
            sandbox="read-only",
            enable=[],
            config=[],
            prompt=None,
            prompt_file=None,
            payload_binding=None,
            timeout=10,
            model="gpt-6.1-sol",
            effort="ultra",
        )

    def broker(
        self, workspace: mock.Mock, metadata=None
    ) -> protected_codex.AdmissionBroker:
        with (
            mock.patch.object(
                protected_codex, "_collections", return_value=[{"fixture": True}]
            ),
            mock.patch.object(round_evidence, "admitted_probe"),
        ):
            return protected_codex.AdmissionBroker(metadata or self.metadata, workspace)

    def test_outputs_under_source_shared_git_or_toolkit_refuse_before_runtime(
        self,
    ) -> None:
        linked = self.directory / "linked"
        self.git("worktree", "add", "--detach", str(linked), self.head)
        self.addCleanup(lambda: self.git("worktree", "remove", str(linked)))
        locations = {
            "source": linked,
            "shared-git": self.root / ".git",
            "toolkit": Path(protected_codex.__file__).resolve().parents[1],
        }
        for location_name, location in locations.items():
            for output in ("context", "log", "calls", "native"):
                with self.subTest(location=location_name, output=output):
                    metadata = copy.deepcopy(self.metadata)
                    metadata["protected_dispatch"]["root"] = str(linked)
                    args = self.args()
                    args.cd = linked
                    path = location / "must-not-be-written.json"
                    if output == "context":
                        args.launch_context = path
                    elif output == "log":
                        args.log = path
                    else:
                        metadata["record" if output == "native" else output] = str(path)
                    with (
                        mock.patch.object(
                            protected_codex,
                            "require_protected_launch_context",
                            return_value=metadata,
                        ),
                        mock.patch.object(
                            protected_codex, "FreshThreadServer"
                        ) as runtime,
                        mock.patch.object(
                            protected_workspace, "ProtectedWorkspace"
                        ) as workspace,
                        self.assertRaisesRegex(ValueError, "PROTECTED_OUTPUT_PATH"),
                    ):
                        protected_codex.launch(args, [])
                    runtime.assert_not_called()
                    workspace.assert_not_called()
                    self.assertFalse(path.exists())

    def test_output_aliases_and_symlinks_refuse(self) -> None:
        metadata = copy.deepcopy(self.metadata)
        metadata["record"] = metadata["calls"]
        with self.assertRaisesRegex(ValueError, "distinct"):
            protected_codex.require_external_outputs(
                metadata, self.context, self.directory / "log"
            )
        target = self.directory / "destination"
        target.write_text("untouched")
        alias = self.directory / "log-alias"
        alias.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "symlink"):
            protected_codex.require_external_outputs(self.metadata, self.context, alias)
        self.assertEqual(target.read_text(), "untouched")

    def test_context_symlink_is_refused_before_resolution_erases_its_identity(
        self,
    ) -> None:
        args = self.args()
        alias = self.directory / "context-alias.json"
        alias.symlink_to(self.context)
        args.launch_context = alias
        original = self.context.read_bytes()
        with (
            mock.patch.object(
                protected_codex,
                "require_protected_launch_context",
                return_value=self.metadata,
            ),
            mock.patch.object(protected_workspace, "ProtectedWorkspace") as workspace,
            mock.patch.object(protected_codex, "FreshThreadServer") as runtime,
            self.assertRaisesRegex(ValueError, "symlink"),
        ):
            protected_codex.launch(args, [])
        workspace.assert_not_called()
        runtime.assert_not_called()
        self.assertEqual(self.context.read_bytes(), original)

    def test_canonical_invocation_derives_exact_report_subset_not_every_guide_card(
        self,
    ) -> None:
        with (
            mock.patch.object(
                protected_codex, "_collections", return_value=[{"fixture": True}]
            ),
            mock.patch.object(round_evidence, "admitted_probe") as admitted,
            mock.patch.object(
                round_evidence,
                "admission_cards",
                side_effect=AssertionError("whole guide read"),
            ),
        ):
            broker = protected_codex.AdmissionBroker(self.metadata, mock.Mock())
        self.assertEqual(broker.cards, self.cards)
        self.assertEqual(admitted.call_args.kwargs["required_cards"], self.cards)
        self.assertNotIn("IMPL-120", broker.cards)

    def test_attempted_subset_mismatch_or_missing_card_results_refuses(self) -> None:
        metadata = copy.deepcopy(self.metadata)
        metadata["protected_dispatch"]["envelope"]["attempted_cards"] = [
            *self.cards,
            "IMPL-123",
        ]
        with self.assertRaisesRegex(ValueError, "CARD_SUBSET_DISAGREES"):
            self.broker(mock.Mock(), metadata)
        metadata["protected_dispatch"]["envelope"]["attempted_cards"] = list(
            reversed(self.cards)
        )
        self.assertEqual(self.broker(mock.Mock(), metadata).cards, self.cards)
        (self.root / self.report).write_text("# Implementation Report\n")
        with self.assertRaisesRegex(ValueError, "CARD_EVIDENCE_REQUIRED"):
            self.broker(mock.Mock())

    def native_state(self) -> dict[str, str]:
        return {
            "no_history_run_id": "fresh-verifier",
            "expected_base": self.head,
            "verifier_resolved_model": "gpt-6.1-sol",
            "verifier_resolved_effort": "ultra",
        }

    def test_admission_is_saved_only_after_source_check_and_never_when_check_fails(
        self,
    ) -> None:
        for fail in (False, True):
            with self.subTest(source_check_fails=fail):
                calls = []
                workspace = mock.Mock()

                def mark(*, execution_owner, calls=calls, fail=fail):
                    calls.append("source-check")
                    if fail:
                        raise ValueError("PROTECTED_SOURCE_DIRTY")

                workspace.mark_admitted.side_effect = mark
                workspace.save_evidence.side_effect = lambda *a, calls=calls: (
                    calls.append("save")
                )
                broker = self.broker(workspace)
                broker.started("fresh-verifier", str(self.directory / "native-rollout"))
                with (
                    mock.patch.object(
                        round_evidence,
                        "admitted_state",
                        return_value=self.native_state(),
                    ),
                    mock.patch.object(
                        protected_codex,
                        "produce_record",
                        return_value='{"fixture":true}\n',
                    ),
                    mock.patch(
                        "tools.report_preflight.protected_envelope_value",
                        return_value="fixture metadata; native rendering tested by flow",
                    ),
                ):
                    if fail:
                        with self.assertRaisesRegex(ValueError, "SOURCE_DIRTY"):
                            broker.admit()
                    else:
                        result = broker.admit()
                        self.assertIs(result, broker.admit())
                self.assertEqual(
                    calls, ["source-check"] if fail else ["source-check", "save"]
                )
                workspace.mark_admitted.assert_called_once_with(
                    execution_owner="fresh-verifier"
                )
                self.assertEqual(workspace.save_evidence.call_count, 0 if fail else 1)
                if fail:
                    self.assertIsNone(broker.admission)

    def test_native_model_or_effort_mismatch_blocks_before_probe_or_evidence(
        self,
    ) -> None:
        for key, value in (
            ("verifier_resolved_model", "gpt-6-luna"),
            ("verifier_resolved_effort", "high"),
        ):
            with self.subTest(key=key):
                workspace = mock.Mock()
                broker = self.broker(workspace)
                broker.started("fresh-verifier", str(self.directory / "native-rollout"))
                state = {**self.native_state(), key: value}
                with (
                    mock.patch.object(
                        round_evidence, "admitted_state", return_value=state
                    ),
                    mock.patch.object(protected_codex, "produce_record") as produce,
                ):
                    response = broker.request(
                        "item/tool/call",
                        {
                            "threadId": "fresh-verifier",
                            "tool": "plumbrule_admission",
                            "arguments": {},
                        },
                    )
                self.assertFalse(response["success"])
                self.assertIn("PAIR_MISMATCH", response["contentItems"][0]["text"])
                probe = broker.request(
                    "item/tool/call",
                    {
                        "threadId": "fresh-verifier",
                        "tool": "plumbrule_workspace",
                        "arguments": {"action": "run-probes"},
                    },
                )
                self.assertFalse(probe["success"])
                self.assertIn("ADMISSION_REQUIRED", probe["contentItems"][0]["text"])
                produce.assert_not_called()
                self.assertEqual(workspace.mock_calls, [])

    def test_generated_and_supplied_routes_reserve_once_after_workspace_readiness(
        self,
    ) -> None:
        for supplied in (False, True):
            with self.subTest(supplied=supplied), ExitStack() as stack:
                events = []
                metadata = copy.deepcopy(self.metadata)
                args = self.args()
                args.log = self.directory / f"log-{supplied}.jsonl"
                evidence = self.directory / f"evidence-{supplied}"
                evidence.mkdir()
                workspace = mock.Mock(evidence_dir=evidence)
                workspace.readiness.side_effect = lambda binary, events=events: (
                    events.append("workspace-ready") or {}
                )
                workspace.capacity_readiness.return_value = {
                    "estimate_bytes": 1,
                    "free_bytes": 2,
                }
                broker = mock.Mock(admission=None)
                runtime = mock.Mock()
                runtime.runtime_identity.return_value = {
                    "binary": "/fixture/codex",
                    "version": "codex-cli 0.157.1",
                }
                runtime.collect_catalogue.return_value = {"fixture": True}
                readiness = stack.enter_context(
                    mock.patch.object(
                        protected_codex,
                        "assert_verifier_readiness",
                        side_effect=lambda metadata, events=events, **kw: events.append(
                            "reserve" if kw.get("reserve_hunt") else "preflight"
                        ),
                    )
                )

                def supplied_payload(metadata=metadata, **kwargs):
                    self.assertIs(kwargs["reserve_hunt"], False)
                    protected_codex.assert_verifier_readiness(
                        metadata, reserve_hunt=False
                    )
                    return "supplied fixture", {}

                prompt_check = stack.enter_context(
                    mock.patch.object(
                        codex_thread,
                        "protected_dispatch_prompt",
                        side_effect=supplied_payload,
                    )
                )
                if supplied:
                    args.prompt = "fixture"
                    args.payload_binding = self.directory / "binding.json"
                for module, name, value in (
                    (protected_codex, "require_protected_launch_context", metadata),
                    (protected_workspace, "ProtectedWorkspace", workspace),
                    (protected_codex, "AdmissionBroker", broker),
                    (protected_codex, "FreshThreadServer", runtime),
                    (protected_codex, "require_catalogue_runtime", None),
                    (protected_codex, "protected_pair", ("gpt-6.1-sol", "ultra")),
                    (protected_codex, "codex_preflight", None),
                    (protected_codex, "record_launch", None),
                    (protected_codex, "bind_verifier_native", None),
                ):
                    stack.enter_context(
                        mock.patch.object(module, name, return_value=value)
                    )
                stack.enter_context(
                    mock.patch.object(
                        protected_codex.context_packet,
                        "protected_payload",
                        return_value=(b"generated fixture", {"fixture": True}),
                    )
                )
                stack.enter_context(
                    mock.patch.object(
                        protected_codex,
                        "run_thread",
                        side_effect=lambda *a, events=events, **k: (
                            events.append("dispatch") or {},
                            0,
                        ),
                    )
                )
                stack.enter_context(redirect_stdout(io.StringIO()))
                self.assertEqual(protected_codex.launch(args, []), 0)
                self.assertEqual(
                    events, ["preflight", "workspace-ready", "reserve", "dispatch"]
                )
                self.assertEqual(
                    sum(
                        call.kwargs.get("reserve_hunt") is True
                        for call in readiness.call_args_list
                    ),
                    1,
                )
                self.assertEqual(prompt_check.call_count, int(supplied))


if __name__ == "__main__":
    unittest.main()
