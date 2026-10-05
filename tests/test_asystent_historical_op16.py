"""Exact legacy OP-16 history through public acquisition and bounded admission.

The transport owner/report is synthetic; the closure and acceptance are exact.
This test grants no product success and never writes the evidence repository.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests.test_asystent_round16_flow import GUIDE, LEDGER, PIN, REPORT
from tests.test_asystent_round14_flow import SOURCE_ROOT, TOOLKIT
from tests.test_codex_runtime import codex_runtime_fixture
from tests.test_launch_preconditions import launch_fixture
from tools import (
    codex_thread,
    context_packet,
    reader_adjudications,
    round_close,
    round_evidence,
)
from tools.launch_preconditions import resolve_codex_pair, resolve_judgment_route
from tools.protected_runtime_record import ADAPTERS
from tools.protected_workspace import ProtectedWorkspace
from tools.worker_terminal_record import collect_receipts

ORIGINAL = "docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md"
SOURCE = "docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md"
CLOSURE = "docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260917-1338.md"
READER = "acceptance/probes/op_16_identical_revision_reuse.py"
ADJUDICATION = "docs/plumbrule/audits/historical-reader-adjudication-20260923-1800.md"
SUPPLEMENT = "docs/plumbrule/impl-guides/historical-reader-supplement-20260923-1801.md"


@unittest.skipUnless((SOURCE_ROOT / ".git").exists(), "Asystent history unavailable")
class AsystentHistoricalOP16Tests(unittest.TestCase):
    def command(self, *args, expected=0):
        result = subprocess.run(
            [str(value) for value in args], capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def git(self, root, *args):
        return self.command(
            "git", "-c", f"core.hooksPath={os.devnull}", "-C", root, *args
        ).stdout.strip()

    def prepare(self, root, *extra, expected=0):
        return self.command(
            sys.executable,
            TOOLKIT / "tools/round_evidence.py",
            "historical-adjudication",
            "--root",
            root,
            "--guide",
            GUIDE,
            "--source",
            SOURCE + "#OP-16",
            "--card",
            ORIGINAL + "#IMPL-16",
            "--closure",
            CLOSURE,
            "--reader-scope",
            f"`{READER}::probe`",
            *extra,
            expected=expected,
        )

    def test_original_reader_timing_correction_preserves_exact_target_and_negative_controls(
        self,
    ):
        reader_bytes = subprocess.check_output(
            ["git", "-C", str(SOURCE_ROOT), "show", f"{PIN}:{READER}"]
        )
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "reader.py"
            copy.write_bytes(reader_bytes)
            original = {}
            exec(compile(copy.read_bytes(), str(copy), "exec"), original)
            # Only the isolated copied reader's polling count changes. The target
            # function and all product assertions remain byte-identical.
            corrected_bytes = reader_bytes.replace(
                b"POLL_ROUNDS = 10", b"POLL_ROUNDS = 30"
            )
            copy.write_bytes(corrected_bytes)
            corrected = {}
            exec(compile(copy.read_bytes(), str(copy), "exec"), corrected)
            self.assertEqual(
                reader_bytes.split(b"def at_target", 1)[1],
                corrected_bytes.split(b"def at_target", 1)[1],
            )

            def measured(namespace, visible_after):
                clock = [0.0]

                def sleep(seconds):
                    clock[0] += seconds

                namespace["time"] = SimpleNamespace(sleep=sleep)

                def read_cli(*_args):
                    return SimpleNamespace(
                        available=True,
                        envelope=lambda: (
                            {"source_id": "same-source", "source_revision": 1}
                            if clock[0] >= visible_after
                            else {}
                        ),
                    )

                return namespace["_search_identity"](SimpleNamespace(read_cli=read_cli))

            self.assertEqual(measured(original, 25), (set(), set()))
            self.assertEqual(measured(corrected, 25), ({"same-source"}, {1}))
            self.assertEqual(measured(corrected, 61), (set(), set()))
            positive = "backfill_refused=4/4 source_ids=1 source_revisions=1 start_counters=1 starts_delta=0"
            self.assertTrue(corrected["at_target"](positive))
            for value in (
                positive.replace("source_ids=1", "source_ids=2"),
                positive.replace("starts_delta=0", "starts_delta=1"),
                positive.replace("start_counters=1", "start_counters=0"),
                positive.replace("backfill_refused=4/4", "backfill_refused=3/4"),
            ):
                self.assertFalse(corrected["at_target"](value))

    def test_exact_legacy_closure_acquires_fresh_bound_proof_without_new_implementation(
        self,
    ):
        original_head = self.git(SOURCE_ROOT, "rev-parse", "HEAD")
        original_status = self.git(
            SOURCE_ROOT, "status", "--porcelain=v1", "--untracked-files=all"
        )
        with tempfile.TemporaryDirectory(prefix="historical-op16-") as directory:
            records = Path(directory)
            root = records / "fixture"
            self.command("git", "clone", "--shared", "--quiet", SOURCE_ROOT, root)
            self.git(root, "checkout", "--quiet", "--detach", PIN)
            self.git(root, "config", "user.name", "synthetic historical adjudication")
            self.git(root, "config", "user.email", "fixture@example.invalid")
            closure_bytes = (root / CLOSURE).read_bytes()
            from tools.report_preflight import admission_payload

            self.assertIsNone(
                admission_payload(closure_bytes.decode(), allow_legacy_prose=True)[0]
            )
            previous_refs = round_close.open_refs(root)
            previous_snapshot = records / "previous-open-refs.json"
            previous_snapshot.write_text(json.dumps({"refs": previous_refs}))
            prepared = json.loads(self.prepare(root).stdout)
            subject = prepared["subject"]
            self.assertEqual(
                subject["closure_sha256"], hashlib.sha256(closure_bytes).hexdigest()
            )
            self.assertEqual(prepared["expected_base"], PIN)
            _, context = launch_fixture(records)
            receipt = collect_receipts(
                [
                    {
                        "owner": "fixture-exporter",
                        "cards": [],
                        "owned_paths": [],
                        "role": "integration",
                    }
                ],
                PIN,
                "isolated",
                [
                    {
                        "owner": "fixture-exporter",
                        "final_head": PIN,
                        "actual_changed_paths": [],
                        "terminal_state": "complete",
                        "workspace_closeout": "clean",
                        "collector_status": "no-op",
                    }
                ],
                [],
                root=root,
            )[0]
            collected = {
                "receipts": [receipt],
                "writers": [
                    {
                        "owner": "fixture-exporter",
                        "final_head": PIN,
                        "joined_at": "2026-01-01T00:00:00Z",
                        "workspace_closeout": "clean",
                        "terminal_receipt": receipt,
                    }
                ],
            }
            collection = records / "collection.json"
            collection.write_text(json.dumps(collected))
            request = {
                "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                "root": str(root),
                "toolkit_root": str(TOOLKIT),
                "expected_base": PIN,
                "source_paths": prepared["source_paths"],
                "instruction": prepared["instruction"],
                "envelope": {
                    "task_class": "verification",
                    "authority": "final",
                    "capability": "independent verification",
                    "reasoning_tier": "high",
                    "start_profile": "default",
                    "sandbox": "read-only",
                    "collection": str(collection),
                },
            }
            metadata = {
                "task_class": "verification",
                "orchestrator_runtime": "codex",
                "execution_runtime": "codex",
                "record": str(records / "native.json"),
                "catalogue": str(records / "models.json"),
                "calls": str(records / "calls.json"),
                "protected_dispatch": request,
                "historical_reader_adjudication": {
                    "guide": GUIDE,
                    "source": SOURCE + "#OP-16",
                    "card": ORIGINAL + "#IMPL-16",
                    "closure": CLOSURE,
                    "reader_scope": f"`{READER}::probe`",
                },
            }
            context.write_text(json.dumps(metadata))
            payload, binding = context_packet.protected_payload(request)
            prompt, bound = records / "prompt.txt", records / "binding.json"
            prompt.write_bytes(payload)
            bound.write_text(json.dumps(binding))
            report = f"""# Synthetic historical reader adjudication

## Verification moment
- **Impl guide:** `{ORIGINAL}`
- **Commit:** `{PIN}`
- **Source reports:** `{SOURCE}`

## Findings
| ID | Type | Severity | Card | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| IV-01 | Probe defect | medium | IMPL-16 | `{READER}::probe` | The reader gives capture only 20 seconds against its 60-second contract. | Correct only polling to the unchanged 60-second intake bound; preserve identity, revision, backfill and starts checks and at_target. |

## Reader adjudications
| Finding | Source | Card | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `{ADJUDICATION}#IV-01` | `{SOURCE}#OP-16` | `{ORIGINAL}#IMPL-16` | `{READER}::probe` | {subject["preserved_acceptance"]} |

## Historical closure attestation
| Source | Original card | Closure | Closure SHA256 | Reader scope | Preserved acceptance | Evidence |
|---|---|---|---|---|---|---|
| `{subject["source"]}` | `{subject["card"]}` | `{subject["closure"]}` | `{subject["closure_sha256"]}` | `{READER}::probe` | {subject["preserved_acceptance"]} | Synthetic independent reader adjudication: original verified row is history only; current bounded reader mismatch measured. Positive: valid capture at 25s is inside 60s; Negative: capture after 60s is refused. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `{ADJUDICATION}#IV-01` | OP-16 unchanged identity and backfill acceptance | `python3 acceptance/run.py --op OP-16` | reader timeout 20s versus contract 60s |

## Handoff
- Source: `{SOURCE}`, `{ORIGINAL}`, `{CLOSURE}`
- Scope: IV-01
- State: open
- Evidence: synthetic controlled native runtime; exact original closure preserved
- Next: same-delivery bounded reader correction, subject to existing round bound
"""
            previous = Path.cwd()
            os.chdir(records)
            try:
                binary = codex_runtime_fixture(records / "fresh-runtime")
                returned_path = records / "returned.json"
                returned_path.write_text(json.dumps({"report": report}))
                tool_requests = records / "native-tools.json"
                tool_requests.write_text(
                    json.dumps([{"tool": "plumbrule_admission", "arguments": {}}])
                )
                # Account-free native protocol fixture. Actual sandbox boundaries
                # are independently exercised by the protected-workspace tests.
                with (
                    patch.dict(
                        os.environ,
                        {
                            "CODEX_HOME": str(records),
                            "PLUMBRULE_CODEX_BINARY": str(binary),
                            "TERMINAL_FIXTURE_RESULT": str(returned_path),
                            "CODEX_FIXTURE_TOOLS": str(tool_requests),
                        },
                    ),
                    patch.object(
                        ProtectedWorkspace, "readiness", return_value={"fixture": True}
                    ),
                ):
                    # No pair is typed: `protected_pair` resolves it through the
                    # shipped judgment floor over the runtime's live catalogue.
                    argv = [
                        "--cd",
                        str(root),
                        "--sandbox",
                        "read-only",
                        "--task-class",
                        "verification",
                        "--orchestrator-runtime",
                        "codex",
                        "--launch-context",
                        str(context),
                        "--prompt-file",
                        str(prompt),
                        "--payload-binding",
                        str(bound),
                        "--log",
                        str(records / "transport.jsonl"),
                        "--timeout",
                        "30",
                    ]
                    self.assertEqual(codex_thread.main(argv), 0)
                messages = [
                    json.loads(line)
                    for line in (binary.parent / "fresh-messages.jsonl")
                    .read_text()
                    .splitlines()
                ]
                admission = next(row for row in messages if row.get("id") == "tool-0")
                self.assertTrue(admission["result"]["success"], admission)
            finally:
                os.chdir(previous)
            native_path = records / "native.json"
            native = ADAPTERS["codex"].read_verifier(native_path)
            # The pair that ran is the one the shipped floor resolves for this request's
            # tier and profile over the launch's own live catalogue, never one read
            # back from the context's envelope, which `launch` fills with its result.
            live = json.loads(
                Path(json.loads(context.read_text())["catalogue"]).read_text()
            )
            self.assertEqual(
                (native["accepted_model"], native["accepted_effort"]),
                resolve_codex_pair(
                    *resolve_judgment_route(
                        "codex",
                        request["envelope"]["reasoning_tier"],
                        request["envelope"]["start_profile"],
                    ),
                    live,
                ),
            )
            state = {
                "canonical_cwd": str(root),
                "expected_base": PIN,
                "admission_started_at": native["issued_at"],
                "execution_owner": native["no_history_run_id"],
                "verdict_owner": native["no_history_run_id"],
                "verifier_resolved_model": native["accepted_model"],
                "verifier_resolved_effort": native["accepted_effort"],
                "no_history_run_id": native["no_history_run_id"],
                "writers": [
                    {
                        "owner": "fixture-exporter",
                        "final_head": PIN,
                        "joined_at": "2026-01-01T00:00:00Z",
                        "workspace_closeout": "clean",
                        "terminal_receipt": receipt,
                    }
                ],
            }
            state_path = records / "state.json"
            state_path.write_text(json.dumps(state))
            produced = self.command(
                sys.executable,
                TOOLKIT / "tools/protected_runtime_record.py",
                "--runtime",
                "codex",
                "--native",
                native_path,
                "--state",
                state_path,
                "--dispatch-calls",
                records / "calls.json",
            ).stdout
            returned = json.loads(
                next(
                    json.loads(line)["payload"]["last_agent_message"]
                    for line in (binary.parent / "rollout.jsonl")
                    .read_text()
                    .splitlines()
                    if json.loads(line).get("payload", {}).get("type")
                    == "task_complete"
                )
            )["report"]
            draft = root / ADJUDICATION
            draft.write_text(
                returned
                + "\n## Protected independent admission\n\n```json\n"
                + produced
                + "```\n"
            )
            self.assertTrue(
                json.loads(self.prepare(root, "--draft", draft).stdout)["checked"]
            )
            for old, new in (
                (subject["closure_sha256"], "0" * 64),
                ("60-second intake bound", "accept every identity"),
            ):
                # The second control substitutes the bound task digest, not semantic
                # prose (whose judgment belongs to the independent owner).
                candidate = draft.read_text()
                if old == "60-second intake bound":
                    candidate = candidate.replace(
                        binding["instruction_sha256"], "0" * 64
                    )
                else:
                    candidate = candidate.replace(old, new)
                saved = draft.read_text()
                draft.write_text(candidate)
                self.prepare(root, "--draft", draft, expected=1)
                draft.write_text(saved)
            supplement = root / SUPPLEMENT
            supplement.write_text(
                "## Historical measurement corrections\n| Source | Original card | Closure | Adjudication | Owner | Reader scope | Preserved acceptance |\n|---|---|---|---|---|---|---|\n"
                f"| `{SOURCE}#OP-16` | `{ORIGINAL}#IMPL-16` | `{CLOSURE}` | `{ADJUDICATION}#IV-01` | Agent 1 | `{READER}::probe` | {subject['preserved_acceptance']} |\n"
            )
            self.git(root, "add", "--", ADJUDICATION, SUPPLEMENT)
            self.git(
                root,
                "commit",
                "-qm",
                "Synthetic fresh adjudication only; original closure unchanged",
            )
            admitted = self.command(
                sys.executable,
                TOOLKIT / "tools/round_evidence.py",
                "measurement-repair",
                "--root",
                root,
                "--guide",
                GUIDE,
                "--verification",
                REPORT,
                "--supplement",
                SUPPLEMENT,
            )
            rows = json.loads(admitted.stdout)["measurement_corrections"]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["historical_closure"], subject["closure"])
            self.assertEqual(rows[0]["card"], subject["card"])
            self.assertEqual(rows[0]["execution_owner"], "Agent 1")
            self.assertEqual((root / CLOSURE).read_bytes(), closure_bytes)
            new_ledger = (
                root
                / "docs/plumbrule/impl-guides/review-cycle-delivery-20260920-1531-ledger-20260923-1802.md"
            )
            new_ledger.write_bytes((root / LEDGER).read_bytes())
            # `observe` reads only a lifecycle corpus identical to HEAD, as production
            # commits the ledger between observations; the copy carries no finding row.
            self.git(root, "add", "--", new_ledger.relative_to(root))
            self.git(
                root,
                "commit",
                "-qm",
                "Synthetic ledger copy committed before the observation",
            )
            observed = self.command(
                sys.executable,
                TOOLKIT / "tools/round_close.py",
                "observe",
                "--root",
                root,
                "--ledger",
                new_ledger,
                "--iter",
                "6",
                "--delivery-round",
                "16",
                "--phase",
                "historical-reader-adjudication",
                "--guide",
                GUIDE,
                "--previous",
                previous_snapshot,
                "--round-cost",
                "one synthetic independent adjudication; no delivery attempt",
                "--progress",
                "**ELI5:** same 16 of 16 delivery attempts; reader correction remains blocked",
                "--gate",
                "BOUND",
                "--terminator",
                "bound",
                *[
                    argument
                    for ref in (
                        *previous_refs,
                        subject["source"]
                        .rpartition("#")[0]
                        .replace(
                            "operator-findings-20260916-2205-i1-alpha.md",
                            "historical-reader-adjudication-20260923-1800.md",
                        )
                        + "#IV-01",
                    )
                    for argument in ("--target-subset", ref)
                ],
            )
            observed_value = json.loads(observed.stdout)
            self.assertEqual(observed_value["left"], [])
            self.assertEqual(len(observed_value["entered"]), 1)
            self.git(
                root,
                "add",
                "--",
                new_ledger.relative_to(root),
                Path(observed_value["snapshot"]).relative_to(root.resolve()),
            )
            self.git(
                root,
                "commit",
                "-qm",
                "Synthetic ledger observation for fresh reader IV; same round cost",
            )
            refused = self.command(
                sys.executable,
                TOOLKIT / "tools/round_evidence.py",
                "repair-preflight",
                "--root",
                root,
                "--guide",
                GUIDE,
                "--verification",
                REPORT,
                "--ledger",
                new_ledger,
                "--supplement",
                SUPPLEMENT,
                "--cards",
                "IMPL-108",
                expected=1,
            )
            self.assertTrue(refused.stdout, refused.stderr)
            self.assertEqual(json.loads(refused.stdout)["reason"], "BOUND")
            (root / READER).write_text(
                (root / READER).read_text() + "\n# stale reader\n"
            )
            self.command(
                sys.executable,
                TOOLKIT / "tools/round_evidence.py",
                "measurement-repair",
                "--root",
                root,
                "--guide",
                GUIDE,
                "--verification",
                REPORT,
                "--supplement",
                SUPPLEMENT,
                expected=1,
            )
            # Existing post-execution collection/replay reads the admitted permission,
            # not a new launch. Its own authorized reader edit must not erase scope.
            historical_rows = round_evidence.repair_measurement_corrections(
                root, GUIDE, REPORT, SUPPLEMENT, recheck_readers=False
            )
            self.assertEqual(historical_rows, tuple(rows))
            projected = round_evidence.repair_guide_text(
                root, root / GUIDE, SUPPLEMENT, REPORT, recheck_readers=False
            )
            original_plan = (root / GUIDE).read_text()
            self.assertEqual(
                round_evidence.tier.read_plan(projected),
                round_evidence.tier.read_plan(original_plan),
            )
            before_owned = round_evidence.plan_ownership(original_plan, 1)
            after_owned = round_evidence.plan_ownership(projected, 1)
            self.assertEqual(
                set(after_owned["Agent 1"]) - set(before_owned["Agent 1"]), {READER}
            )
            with self.assertRaises(round_evidence.RoundEvidenceError):
                round_evidence.repair_guide_text(root, root / GUIDE, SUPPLEMENT, REPORT)
            goal_file = root / subject["goal_doc"].replace(
                "docs/", "docs/plumbrule/", 1
            )
            goal_path = goal_file.relative_to(root)
            attestation = (root / ADJUDICATION).read_text()

            def commit_goal(text, message):
                goal_file.write_text(text)
                self.git(root, "commit", "-qm", message, "--", goal_path)

            def corrections():
                return round_evidence.repair_measurement_corrections(
                    root, GUIDE, REPORT, SUPPLEMENT, recheck_readers=False
                )

            # An operator budget amendment replaces only the bound's integer, so the
            # legacy attestation keeps binding every source and the delivery.
            budget = goal_file.read_text()
            self.assertEqual(budget.count("\n**Round bound:** 16\n"), 1)
            amendment = budget.replace(
                "\n**Round bound:** 16\n", "\n**Round bound:** 18\n"
            )
            commit_goal(amendment, "Synthetic budget amendment")
            amended = corrections()
            self.assertEqual(
                [{**row, "goal_sha256": None} for row in amended],
                [{**row, "goal_sha256": None} for row in rows],
            )
            self.assertEqual(
                {row["goal_sha256"] for row in amended},
                {hashlib.sha256(goal_file.read_bytes()).hexdigest()},
            )
            # Any other committed Goal byte is not a budget amendment: a CR tail a
            # Markdown reader opens as new lines, a non-integer bound, a Budget state
            # change, prose quoting the field, and a note the precedent route appended.
            quoted = "`**Round bound:** 14` jest"
            self.assertEqual(amendment.count(quoted), 1)
            for index, changed in enumerate(
                (
                    amendment.replace(
                        "\n**Round bound:** 18\n",
                        "\n**Round bound:** 18\r\r- BC-8 off\n",
                    ),
                    amendment.replace(
                        "\n**Round bound:** 18\n", "\n**Round bound:** unlimited\n"
                    ),
                    amendment.replace(
                        "\n**Budget state:** approved\n",
                        "\n**Budget state:** pending\n",
                    ),
                    amendment.replace(quoted, "`**Round bound:** 18` jest"),
                    amendment + "- Poprawka budżetu: `**Round bound:** 18`.\n",
                )
            ):
                with self.subTest(changed=index):
                    self.assertNotEqual(changed, amendment)
                    commit_goal(changed, f"Synthetic Goal change {index}")
                    with self.assertRaisesRegex(
                        round_evidence.RoundEvidenceError, "source or Goal changed"
                    ):
                        corrections()
                    commit_goal(amendment, f"Restore the amended Goal {index}")
            self.assertEqual(corrections(), amended)
            # An uncommitted Goal byte refuses in the attestation itself, not only in
            # the committed-text loader that normally runs first.
            goal_file.write_text(amendment + "\nChanged acceptance\n")
            with self.assertRaisesRegex(
                round_evidence.RoundEvidenceError, "uncommitted"
            ):
                corrections()
            with self.assertRaisesRegex(
                reader_adjudications.ReaderAdjudicationError, "source or Goal changed"
            ):
                reader_adjudications.validate_historical_attestation(
                    root, attestation, subject, recheck_readers=False
                )
        self.assertEqual(self.git(SOURCE_ROOT, "rev-parse", "HEAD"), original_head)
        self.assertEqual(
            self.git(SOURCE_ROOT, "status", "--porcelain=v1", "--untracked-files=all"),
            original_status,
        )


if __name__ == "__main__":
    unittest.main()
