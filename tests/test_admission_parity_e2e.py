"""Admission parity cells: a lifecycle step is admitted exactly as the phase oracle admits it.

`docs/audits/pragmatic-review-report-v154.md#CR-01`. Each cell drives one
admission point and the oracle's own admission of that step,
`round_evidence.py repair-preflight` (resume's replay plus
`begin_implementation_attempt`), on the same input and asserts one verdict.

This module holds the same-guide repair shape: both first-round cards are
dirty and a context-free repair attempt holds one of them. Before the fix its
dispatch read only that the card exists, so prepare, close-round, the report,
launch-verify and the verification's publication ran a whole round that
`observe` then refused. A dispatch may be one wave of its attempt, so the
oracle bounds its cards at prepare and admits the whole attempt at its final
close, before any gate, report or verifier. `tests.test_admission_parity_e2e_2`
holds the EFF replan shape and `_e2e_3` a repair dispatch's card bound. The fixture
is reached through `tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from tests import test_delivery_flow_e2e as base
from tools import context_packet, report_preflight, round_close
from tools.round_evidence import ORACLE_ATTEMPT_REFUSAL
from tools.refusal_route import next_step


class AdmissionParityFixture(base.DeliveryFlowFixture):
    """Two one-card waves; each point is read beside the oracle's admission."""

    package_cards = base.TWO_CARD_PACKAGE

    def tool(self, script: str, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(base.ROOT / "tools" / script), *arguments],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )

    @staticmethod
    def reason(completed: subprocess.CompletedProcess[str], prefix: str) -> str:
        """The last stderr line with its tool's own prefix removed."""
        lines = (completed.stderr or "").strip().splitlines()
        last = lines[-1] if lines else ""
        assert last.startswith(prefix), last
        return last.removeprefix(prefix)

    def oracle(
        self,
        guide: str,
        verification: str,
        cards: str,
        *extra: str,
    ) -> subprocess.CompletedProcess[str]:
        """The oracle's admission of one attempt: `repair-preflight`."""
        return self.tool(
            "round_evidence.py",
            "repair-preflight",
            "--root",
            str(self.root),
            "--guide",
            guide,
            "--verification",
            verification,
            "--ledger",
            str(self.root / self.ledger),
            "--cards",
            cards,
            *extra,
        )

    def dispatch(
        self,
        run_id: str,
        guide: str,
        budget: dict[str, Any],
        *extra: str,
        wave: str = "1",
    ) -> subprocess.CompletedProcess[str]:
        """`wave_driver.py prepare` for one wave of ``guide``: the dispatch admission."""
        request = self.directory / f"{run_id}-budget.json"
        request.write_text(
            json.dumps({"record": self.ledger, **budget, "dispatch": run_id}),
            encoding="utf-8",
        )
        return self.tool(
            "wave_driver.py",
            "prepare",
            guide,
            wave,
            base.git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--run-id",
            run_id,
            "--toolkit",
            str(base.ROOT),
            "--execution-budget",
            str(request),
            "--claude-catalogue",
            str(self.claude_catalogue),
            "--install-command",
            "none",
            "--json",
            *extra,
        )

    # The EFF shape's helpers live here so its module reaches them by attribute.

    def publish_effect_outcome(self, path: str, verification: str) -> str:
        """A protected closing outcome emitting `EFF-01` and `EFF-02`."""
        report = base.rooted(
            self.artifact_root, f"docs/audits/outcome-review-{path}-20261130-1200.md"
        )
        findings = tuple(
            f"{base.alias(self.artifact_root, self.source)}#{card.finding}"
            for card in self.package_cards
        )
        head = base.git(self.root, "rev-parse", "HEAD")
        started = datetime.now(UTC)
        model, owner = "claude-opus-5-5", f"fixture-outcome-{path}"
        envelope = {
            "resolved_model": model,
            "resolved_effort": "high",
            "expected_base": head,
            "no_history_run_id": f"{owner}-run",
            "execution_owner": f"{owner}-execution",
            "verdict_owner": f"{owner}-verdict",
        }
        _payload, binding = context_packet.protected_payload(
            {
                "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                "root": str(self.root),
                "toolkit_root": str(base.ROOT),
                "expected_base": head,
                "source_paths": [self.source, verification, self.guide, self.goal],
                "envelope": envelope,
                "instruction": f"/outcome-review {self.source} {verification}",
            }
        )
        admission = {
            "admission_started_at": started.isoformat(),
            "admitted_writer_rows": [
                {
                    "owner": "fixture-writer",
                    "final_head": head,
                    "joined_at": (started - timedelta(seconds=1)).isoformat(),
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
            "direct_launch_receipt": {
                "accepted_effort": "high",
                "accepted_model": model,
                "admitted_writer_owners": ["fixture-writer"],
                "execution_owner": envelope["execution_owner"],
                "expected_base": head,
                "issued_at": started.isoformat(),
                "no_history_run_id": envelope["no_history_run_id"],
                "verdict_owner": envelope["verdict_owner"],
            },
            "dispatch_payload_binding": binding,
            "schema": "direct-protected-admission-v2",
            "verifier_resolved_effort": "high",
            "verifier_resolved_model": model,
        }
        numbered = list(enumerate(zip(findings, self.package_cards, strict=True), 1))
        sections: dict[str, Any] = {
            "Review moment": {
                "fields": {
                    "Commit": f"`{head}`",
                    "Mode": "closing",
                    "Guide": f"`{self.guide}`",
                    "Closing report": f"`{verification}`",
                    "Scoped findings": "none — closing",
                    "Scoped card evidence": "none — closing",
                }
            },
            "Business criteria": {
                "columns": ["Criterion", "Judgment", "Evidence"],
                "rows": [["BC-1", "met", f"Read {self.source} at {head}"]],
            },
            "Measurements": {
                "columns": [
                    "Finding",
                    "Class",
                    "Observable",
                    "Value at emission",
                    "Value now",
                    "Read how",
                ],
                "rows": [
                    [ref, "A", "fixture output", "absent", "absent", "fixture reading"]
                    for ref in findings
                ],
            },
            "Findings": {
                "columns": [
                    "ID",
                    "Class",
                    "Severity",
                    "Closed finding",
                    "Card",
                    "Problem",
                    "Recommendation",
                ],
                "rows": [
                    [
                        f"EFF-0{index}",
                        "A",
                        "⚠️ med.",
                        f"`{ref}`",
                        f"`{self.guide}#{card.card}`",
                        "DoD met; the observable has not moved",
                        "Move the fixture observable.",
                    ]
                    for index, (ref, card) in numbered
                ],
            },
            "Expected effects": {
                "columns": ["Finding", "Observable", "Read how", "Value at emission"],
                "rows": [
                    [
                        f"`{report}#EFF-0{index}`",
                        "fixture output",
                        "`python3 -c \"print('fixture')\"`",
                        "absent",
                    ]
                    for index, _pair in numbered
                ],
            },
        }
        self._report_publish(
            path,
            report,
            {
                "schema": report_preflight.SCHEMA,
                "role": "outcome",
                "title": "Fixture outcome",
                "sources": [self.source, verification],
                "admission": admission,
                "sections": sections,
                "handoff": {
                    "State": "reviewed",
                    "Evidence": "protected fixture measurement",
                    "Next": f"/impl-guide {report}",
                },
            },
            step="outcome-publication",
        )
        return report

    def effect_accounting(
        self, outcome: str, verification: str, refs: tuple[str, ...]
    ) -> Path:
        """`outcome-entering-ref-accounting-v1` for every emitted EFF ref."""

        def digest(path: str) -> str:
            raw = subprocess.run(
                ["git", "-C", str(self.root), "show", f"HEAD:{path}"],
                capture_output=True,
                check=True,
            ).stdout
            return hashlib.sha256(raw).hexdigest()

        proofs = (
            (outcome, "subject", "The outcome measured the fixture output unmoved."),
            (self.guide, "prior_cycle_count", "No earlier cycle carried it."),
            (verification, "current_cycle_cost", "One verified delivery round."),
        )
        accounting = self.directory / "effect-accounting.json"
        accounting.write_text(
            json.dumps(
                {
                    "schema": "outcome-entering-ref-accounting-v1",
                    "rows": [
                        {
                            "ref": ref,
                            "subject": "fixture output",
                            "prior_cycle_count": 0,
                            "current_cycle_cost": 1,
                            "provenance": [
                                {
                                    "path": path,
                                    "sha256": digest(path),
                                    "supports": [field],
                                    "reason": reason,
                                }
                                for path, field, reason in proofs
                            ],
                        }
                        for ref in refs
                    ],
                }
            ),
            encoding="utf-8",
        )
        return accounting

    def effect_guide(self, outcome: str, refs: tuple[str, ...]) -> str:
        """An EFF replan guide sourcing ``outcome``, one card citing ``refs``."""
        guide = base.rooted(
            self.artifact_root,
            f"docs/impl-guides/{Path(outcome).stem}-impl-guide-20261130-1300.md",
        )
        version = (base.ROOT / "version.txt").read_text(encoding="utf-8").strip()
        cited = ", ".join(f"`{ref}`" for ref in refs)
        readings = "\n\n".join(
            f"`{ref}` — From the repository root: `python3 -c \"print('fixture')\"`"
            for ref in refs
        )
        base._write(
            self.root / guide,
            f"""# Implementation guide — fixture EFF replan

**Toolkit version:** {version}
**Source:** `{outcome}`
**Generated:** 2026-11-30 13:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `{self.goal}`
**First guide:** `{self.guide}`
**Parent cycle:** `{self.plan}`
**Severity floor:** medium
**Acceptance sweep:** none

### IMPL-1: Move the fixture observable in `src/e.py`

**Source:** {cited}
**Severity/Priority:** medium
**Wave:** 1
**Reasoning tier:** standard

#### What to do

Move the fixture observable.

#### Scope
- Files: `src/e.py`
- New files: none
- Dependencies: none

#### Reading at guide time

{readings}

Value at emission: absent

#### Definition of Done
- [ ] The fixture reading prints `fixture`.

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: effect** — IMPL-1 — files: `src/e.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `fixture repository` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 -c "print('fixture gate')"` |

## Handoff
- Source: `{outcome}`
- Scope: {cited}
- State: `planned`
- Evidence: `fixture EFF replan`
- Next: `/start-impl {guide}`
""",
        )
        base.git(self.root, "add", "--", guide)
        base.git(self.root, "commit", "--quiet", "--message", "fixture EFF guide")
        return guide


class SelectiveRepairCell(AdmissionParityFixture):
    """Both cards dirty; a context-free repair attempt holds only IMPL-1."""

    def exercise_selective_repair(self, path: str) -> None:
        _impl, head, _collections, _observed, resumed = self.first_chain_round(
            path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "partial"}
        )
        assert resumed is not None
        self.assertEqual(("verify dirty", 2), (resumed["phase"], len(resumed["dirty"])))
        old, previous = round_close.resume_machine(
            root=self.root,
            guide=self.guide,
            verification=head,
            ledger=self.root / self.ledger,
        )
        selected = sorted(old.required_implementation_cards())
        identifiers = ",".join(card.rpartition("#")[2] for card in selected)
        admitted = self.oracle(self.guide, head, identifiers)
        self.assertEqual(0, admitted.returncode, admitted.stderr)
        new = json.loads(admitted.stdout)
        self.assertEqual(
            (True, selected, head, previous["next_attempt"], None),
            (
                new["launch_admitted"],
                new["attempted_cards"],
                new["inputs"]["verification"],
                new["delivery_round"],
                new["reason"],
            ),
        )
        self.assertEqual(selected, resumed["repair_selection"])
        self.assertEqual(previous["next_attempt"], resumed["next_attempt"])
        oracle = self.oracle(self.guide, head, "IMPL-1")
        refused = self.reason(oracle, "round evidence blocked: ")
        self.assertEqual(1, oracle.returncode)
        with self.assertRaises(
            round_close._phase_contract().ScopeViolation
        ) as old_refusal:
            old.begin_implementation_attempt(
                guide=base.alias(self.artifact_root, self.guide),
                attempted_cards=frozenset({selected[0]}),
            )
        self.assertEqual(str(old_refusal.exception), refused)
        # One wave of an attempt may hold one card: the oracle bounds it here.
        repair = {"feedback": head, "kind": "repair", "cycle": 1}
        prepared = self.dispatch(
            "selective-1",
            self.guide,
            repair,
            "--cards",
            "IMPL-1",
            "--verification",
            head,
        )
        self.assertEqual(0, prepared.returncode, prepared.stderr)
        launch = json.loads(
            (self.records / "selective-1" / "launch-input.json").read_text()
        )
        self.assertEqual((head, ["IMPL-1"]), (launch["verification"], launch["cards"]))
        self.writer_commits("selective-1", suffix="-repair")
        # The final close knows the whole attempt and reads the oracle's admission.
        closed = self.tool(
            "wave_driver.py",
            "close-round",
            "1",
            "selective-1",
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
            "python3 -c 'print(\"fixture gate\")'",
        )
        self.assertEqual(
            (
                2,
                f"WAVE_DRIVER_ATTEMPT: {ORACLE_ATTEMPT_REFUSAL}{refused}; {next_step()}",
            ),
            (closed.returncode, self.reason(closed, "wave driver: ")),
        )
        self.assertFalse((self.records / "selective-1" / "close-round").exists())
        wave_base = launch["base"]
        codex_records = self.records / "selective-codex"
        codex = self.tool(
            "codex_wave.py",
            "close",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--wave",
            "1",
            "--base",
            wave_base,
            "--verification",
            head,
            "--cards",
            "IMPL-1",
            "--records",
            str(codex_records),
            "--worktrees",
            str(self.directory / "codex-worktrees"),
            "--integration",
            "--integration-base",
            wave_base,
            "--final",
            "--gate-command",
            "python3",
            "-V",
        )
        self.assertEqual(
            (1, f"CODEX_WAVE_ATTEMPT: {ORACLE_ATTEMPT_REFUSAL}{refused}"),
            (codex.returncode, self.reason(codex, "codex wave close blocked: ")),
        )
        self.assertFalse(codex_records.exists())


class LegacySelectiveRepairTests(SelectiveRepairCell):
    def test_a_selective_repair_dispatch_is_admitted_only_as_the_oracle_admits(
        self,
    ) -> None:
        self.exercise_selective_repair("legacy_selective_repair")


class NewSelectiveRepairTests(SelectiveRepairCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_selective_repair_dispatch_is_admitted_only_as_the_oracle_admits(
        self,
    ) -> None:
        self.exercise_selective_repair("new_selective_repair")
