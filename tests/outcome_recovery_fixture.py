"""Committed recovery histories through the account-free protected native protocol.

Only readiness and actual measurement execution are substituted. Source capture,
native admission, owner checks, workspace broker, recovery policy and collection
use production code. The fixture never launches a model or a product test suite.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from unittest.mock import patch

from tests.test_codex_runtime import codex_runtime_fixture
from tests.test_round_close import git
from tests.test_round_close_effect_branch import EffectBranchFixture
from tools import codex_thread, context_packet, outcome_measurement_recovery
from tools.protected_runtime_record import canonical_json
from tools.protected_workspace import ProtectedWorkspace
from tools.worker_terminal_record import collect_receipts


TOOLKIT = Path(__file__).resolve().parents[1]


class RecoveryFixture(EffectBranchFixture):
    """Seven original roots plus a genuinely bound failed original measurement."""

    command = ["python3", "marker.py", "--strict"]
    old_owner = "original-outcome-reader"
    fresh_owner = "fresh-recovery-reader"
    failed_record = "docs/cycle-state/evidence/failed-measurement.json"
    recovered_report = "docs/audits/outcome-review-recovery-marker-20260102-1200.md"

    def __init__(self, root: Path, records: Path | None = None) -> None:
        self.records = (records or root.parent / (root.name + "-evidence")).resolve()
        self.records.mkdir(parents=True, exist_ok=True)
        self.original_directory = self.records / "original"
        self.original_directory.mkdir()
        self.original_context = self.original_directory / "context.json"
        super().__init__(root)
        self.outcomes = list(self.root_outcomes)
        self.context = self.records / "recovery-context.json"
        self.collection = self._collection(self.records / "current-writers.json")
        self._repair_fixture()
        self._consent_fixture()

    def guide_text(self, cards: dict[int, list[str]], *, effect: bool = False) -> str:
        if not effect and not (self.root / "marker.py").exists():
            self.write("src/product.py", "marker = 'present'\n")
            self.write(
                "marker.py",
                "from src.product import marker\nprint('marker=' + marker)\n",
            )
        return super().guide_text(cards, effect=effect)

    def _collection(self, path: Path) -> Path:
        head = git(self.root, "rev-parse", "HEAD")
        owner = "fixture-orchestrator"
        receipt = collect_receipts(
            [{"owner": owner, "cards": [], "owned_paths": [], "role": "integration"}],
            head,
            "isolated",
            [
                {
                    "owner": owner,
                    "final_head": head,
                    "actual_changed_paths": [],
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "collector_status": "no-op",
                }
            ],
            [],
            root=self.root,
        )[0]
        path.write_text(
            json.dumps(
                {
                    "receipts": [receipt],
                    "writers": [
                        {
                            "owner": owner,
                            "final_head": head,
                            "joined_at": "2026-01-01T03:00:00Z",
                            "workspace_closeout": "clean",
                            "terminal_receipt": receipt,
                        }
                    ],
                }
            )
        )
        return path

    @staticmethod
    def _runtime(directory: Path, owner: str, *, old: bool = False) -> Path:
        binary = codex_runtime_fixture(directory)
        text = binary.read_text().replace("thread-fixture", owner)
        if old:
            text = text.replace("2099-01-01", "2098-01-01")
        start = '    elif method == "turn/start":\n'
        start_event = """        with rollout.open("a") as stream:
            stream.write(json.dumps({"type":"event_msg", "timestamp":"2098-01-01T00:00:00Z" if os.environ.get("RECOVERY_FIXTURE_OLD") else "2099-01-01T00:00:00Z", "payload":{"type":"task_started", "turn_id":"turn-fixture", "root_turn_id":"turn-fixture", "model_context_window":258400, "collaboration_mode_kind":"default"}})+"\\n")
"""
        if text.count(start) != 1:
            raise AssertionError("native fixture turn-start seam changed")
        text = text.replace(start, start + start_event)
        needle = '            with trace.open("a") as stream: stream.write(json.dumps(response)+"\\n")'
        addition = """
            reply = response.get("result", {})
            event = {"type":"event_msg", "timestamp":"2098-01-01T00:00:01Z" if os.environ.get("RECOVERY_FIXTURE_OLD") else "2099-01-01T00:00:01Z", "payload":{"type":"item_completed", "thread_id":thread["id"], "turn_id":"turn-fixture", "item":{"type":"DynamicToolCall", "id":tool_params["callId"], "tool":tool_params["tool"], "arguments":tool_params.get("arguments", {}), "status":"completed", "success":reply.get("success", False), "content_items":reply.get("contentItems", [])}}}
            with rollout.open("a") as stream: stream.write(json.dumps(event)+"\\n")"""
        if text.count(needle) != 1:
            raise AssertionError("native fixture response seam changed")
        binary.write_text(text.replace(needle, needle + addition))
        return binary

    def measurement_arguments(self) -> dict:
        return {
            "action": "run-measurement",
            "kind": "reading",
            "command": list(self.command),
            "timeout": 30,
            "max_output_bytes": 1_000_000,
            "max_live_owners": 1,
            "max_managed_bytes": 1_000_000_000,
            "min_free_bytes": 100_000_000,
        }

    @staticmethod
    def measurement_result(*, valid: bool, positive: bool = True, **kw) -> dict:
        return {
            "schema": "protected-measurement-v1",
            "kind": kw["kind"],
            "source": str(kw["root"]),
            "expected_base": kw["expected_base"],
            "owner": kw["owner"],
            "measurement_owner": kw["measurement_owner"],
            "command": kw["command"],
            "native_command": kw["command"] if valid else None,
            "duration_seconds": 0.25,
            "child_start_count": 1,
            "measurement_result": {
                "returncode": (0 if positive else 1) if valid else None,
                "stdout": ("marker=present\n" if positive else "marker=absent\n")
                if valid
                else "",
                "stderr": "",
                "timed_out": False,
                "interrupted": False,
                "output_limit_exceeded": False,
                "primary_error": None,
                "cleanup_errors": [],
            },
            "snapshot_integrity": {
                "unchanged": valid,
                "head": kw["expected_base"] if valid else None,
                "tracked_changes": [] if valid else None,
            },
            "owner_closeout": {
                "clean": True,
                "lease_absent": True,
                "registration_absent": True,
                "path_absent": True,
                "resource_path_absent": True,
            },
            "measurement_valid": valid,
            "source_unchanged": True,
            "errors": []
            if valid
            else [
                "ScratchWorkspaceSafetyError: measurement process group could not be stopped"
            ],
        }

    def _dispatch(
        self,
        context: Path,
        directory: Path,
        owner: str,
        requests: list[dict],
        result: dict,
        *,
        old: bool = False,
        valid: bool = True,
        positive: bool = True,
    ) -> int:
        binary = self._runtime(directory / "runtime", owner, old=old)
        tools_file, result_file = directory / "tools.json", directory / "result.json"
        tools_file.write_text(json.dumps(requests))
        result_file.write_text(json.dumps(result))
        environment = {
            "CODEX_HOME": str(directory),
            "PLUMBRULE_CODEX_BINARY": str(binary),
            "CODEX_FIXTURE_TOOLS": str(tools_file),
            "TERMINAL_FIXTURE_RESULT": str(result_file),
            "RECOVERY_FIXTURE_OLD": "yes" if old else "",
        }
        with (
            patch.dict(os.environ, environment),
            patch.object(
                ProtectedWorkspace, "readiness", return_value={"fixture": True}
            ),
            patch(
                "tools.managed_measurement.run_measurement",
                side_effect=lambda **kw: self.measurement_result(
                    valid=valid, positive=positive, **kw
                ),
            ),
        ):
            status = codex_thread.main(
                [
                    "--cd",
                    str(self.root),
                    "--sandbox",
                    "read-only",
                    "--task-class",
                    "verification",
                    "--orchestrator-runtime",
                    "codex",
                    "--launch-context",
                    str(context),
                    "--log",
                    str(context.with_suffix(".log.jsonl")),
                    "--timeout",
                    "180",
                ]
            )
        return status

    def add_root_outcome(self, index: int) -> None:
        if index != 5:
            super().add_root_outcome(index)
            return
        collection = self._collection(self.original_directory / "writers.json")
        self.original_context.write_text(
            json.dumps(
                {
                    "task_class": "verification",
                    "orchestrator_runtime": "codex",
                    "execution_runtime": "codex",
                    "record": str(self.original_directory / "native.json"),
                    "calls": str(self.original_directory / "calls.json"),
                    "protected_dispatch": {
                        "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                        "root": str(self.root),
                        "toolkit_root": str(TOOLKIT),
                        "expected_base": git(self.root, "rev-parse", "HEAD"),
                        "source_paths": [
                            self.guide,
                            self.verification,
                            self.sources[5],
                        ],
                        "instruction": "Independently read the original fixture marker after protected admission.",
                        "envelope": {
                            "collections": [str(collection)],
                            "reasoning_tier": "high",
                            "start_profile": "default",
                        },
                    },
                }
            )
        )
        status = self._dispatch(
            self.original_context,
            self.original_directory,
            self.old_owner,
            [
                {"tool": "plumbrule_admission", "arguments": {}},
                {
                    "tool": "plumbrule_workspace",
                    "arguments": self.measurement_arguments(),
                },
            ],
            {"fixture_original": "not read"},
            old=True,
            valid=False,
        )
        if status:
            raise AssertionError(f"original protected fixture launch failed: {status}")
        metadata = json.loads(self.original_context.read_text())
        evidence = Path(
            metadata["protected_dispatch"]["envelope"]["protected_execution"][
                "evidence_directory"
            ]
        )
        admission = json.loads((evidence / "admission.json").read_text())
        failed = evidence / "measurement-1.json"
        self.write(self.failed_record, failed.read_text())
        text = self.outcome_text(
            self.sources[5],
            self.outcome,
            self.verification,
            [self.ref(5, number) for number in (1, 2)],
            unavailable=self.ref(5, 2),
        )
        old_admission = self.admission(Path(self.outcome).stem)
        text = text.replace(
            old_admission,
            "\n## Protected independent admission\n\n```json\n"
            + canonical_json(admission)
            + "\n```\n",
        )
        cited = sorted(
            str(p.relative_to(self.root))
            for p in self.root.glob("docs/cycle-state/evidence/**/*.json")
        )
        text += (
            "\n## Original retained readings\n\n"
            + "\n".join(f"- `{path}`" for path in cited)
            + "\n"
        )
        text += (
            "\nFailed measurement SHA256: `"
            + hashlib.sha256(failed.read_bytes()).hexdigest()
            + "`\n"
        )
        self.write(self.outcome, text)
        self.commit(
            "publish original unavailable outcome with actual bound native failure"
        )
        self.original_native = str(
            json.loads((self.original_directory / "native.json").read_text())["path"]
        )

    def _repair_fixture(self) -> None:
        root = self.records / "infrastructure"
        root.mkdir()
        git(root, "init", "--quiet")
        git(root, "config", "user.email", "fixture@example.invalid")
        git(root, "config", "user.name", "Recovery infrastructure fixture")
        path = root / "measurement.py"
        path.write_text("capture_before_cleanup = False\n")
        git(root, "add", ".")
        git(root, "commit", "-qm", "original infrastructure")
        path.write_text("capture_before_cleanup = True\n")
        git(root, "add", ".")
        git(root, "commit", "-qm", "retain output before cleanup failure")
        self.repair = {
            "root": str(root),
            "commit": git(root, "rev-parse", "HEAD"),
            "files": {"measurement.py": hashlib.sha256(path.read_bytes()).hexdigest()},
        }

    def _consent_fixture(self) -> None:
        path = self.records / "operator-native.jsonl"
        rows = [
            {
                "type": "session_meta",
                "timestamp": "2098-02-01T00:00:00Z",
                "payload": {"id": "fixture-operator"},
            },
            {
                "type": "response_item",
                "timestamp": "2098-02-01T00:00:01Z",
                "payload": {
                    "type": "message",
                    "id": "question",
                    "role": "assistant",
                    "content": [
                        {
                            "type": "output_text",
                            "text": "The external measurement broker is repaired. A further original marker reading remains separately authorized.",
                        }
                    ],
                },
            },
            {
                "type": "response_item",
                "timestamp": "2098-02-01T00:00:02Z",
                "payload": {
                    "type": "message",
                    "id": "consent",
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": "zgoda na kolejny sweep jeśli potrzeba\n",
                        }
                    ],
                },
            },
        ]
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        self.authorization = {"native": str(path), "message_id": "consent"}

    def prepare(self) -> dict:
        directory = self.records / "recovery"
        directory.mkdir(exist_ok=True)
        metadata = outcome_measurement_recovery.prepare(
            root=self.root,
            guide=self.guide,
            verification=self.verification,
            ledger=self.ledger,
            outcomes=self.outcomes,
            outcome_accounting=self.accounting,
            original_outcome=self.outcome,
            effect_refs=[self.effect],
            original_context=str(self.original_context),
            original_measurement={
                "measurement": self.failed_record,
                "native": self.original_native,
                "call_id": "call-1",
            },
            repair=self.repair,
            authorization=self.authorization,
            collections=[str(self.collection)],
            output=self.recovered_report,
            directory=directory,
            orchestrator_owner="fixture-orchestrator",
        )
        self.context.write_text(json.dumps(metadata))
        return metadata

    def dispatch(
        self,
        *,
        classification: str = "achieved",
        valid: bool = True,
        positive: bool = True,
        owner: str | None = None,
        requests: list[dict] | None = None,
    ) -> int:
        if not self.context.exists():
            self.prepare()
        metadata = json.loads(self.context.read_text())
        authority_sha256 = outcome_measurement_recovery._digest(
            metadata["outcome_measurement_recovery"]["authorized_capture"]
        )
        result = {
            "schema": outcome_measurement_recovery.RESULT_SCHEMA,
            "rows": [
                {
                    "ref": metadata["outcome_measurement_recovery"]["effect_refs"][0],
                    "classification": classification,
                    "value_now": "present" if positive else "absent",
                    "assessment": "Fresh account-free fixture measurement, all original controls retained.",
                }
            ],
        }
        calls = (
            requests
            if requests is not None
            else [
                {"tool": "plumbrule_admission", "arguments": {}},
                {
                    "tool": outcome_measurement_recovery.AUTHORIZE_TOOL,
                    "arguments": {
                        "consent_in_scope": True,
                        "repair_relevant": True,
                        "no_product_work": True,
                        "permission_unused": True,
                        "authority_sha256": authority_sha256,
                        "reason": "Original native broker failure, exact conditional consent and unchanged product scope independently read.",
                    },
                },
                {
                    "tool": "plumbrule_workspace",
                    "arguments": self.measurement_arguments(),
                },
            ]
        )
        return self._dispatch(
            self.context,
            self.records / "recovery",
            owner or self.fresh_owner,
            calls,
            result,
            valid=valid,
            positive=positive,
        )

    def collect(self) -> dict:
        return outcome_measurement_recovery.collect(self.context)

    def report_draft(self, **dispatch_options) -> tuple[dict, Path]:
        status = self.dispatch(**dispatch_options)
        if status:
            raise AssertionError(f"fresh protected recovery launch failed: {status}")
        result = self.collect()
        return result, Path(result["draft"])

    def publish_recovery(self, **dispatch_options) -> dict:
        """Mechanically commit the real collector's exact report for replay tests."""
        result, draft = self.report_draft(**dispatch_options)
        self.write(self.recovered_report, draft.read_text())
        result["publication_commit"] = self.commit(
            "publish independent fresh outcome reading without implementation"
        )
        return result


class PartialSourceFixture(RecoveryFixture):
    """Roots 2, 3 and 7 are only partially selected by the First guide's cards.

    Root 2 (index 1) keeps `OP-01`/`OP-03` selected and excludes `OP-02`. Root 3
    (index 2) and root 7 (index 6) each gain a second finding so the root keeps
    one selected finding while its original one is excluded — OP-01 requires
    every Goal root to have at least one finding the First guide selects. Root
    7's own outcome also carries one noise row naming root 2's excluded
    finding, which must change neither verdict.
    """

    root_counts = (2, 3, 2, 2, 5, 2, 2)
    unselected = {1: (2,), 2: (1,), 6: (1,)}

    def build_card_sources(self) -> dict[int, list[str]]:
        # Root 3's and root 7's original (now excluded) finding stays sourced
        # by the same card as before; each card also sources that root's new
        # second finding so the root itself stays selected.
        sources = super().build_card_sources()
        sources[5] = [*sources[5], self.ref(2, 2)]
        sources[4] = [*sources[4], self.ref(6, 2)]
        return sources

    def foreign_excluded_rows(self, index: int) -> dict[str, tuple[str, str]]:
        if index == 6:
            return {
                self.ref(1, 2): (
                    "Noise: this finding belongs to another Goal root and is "
                    "that root's own accounting.",
                    "docs/audits/root-2.md",
                )
            }
        return {}
