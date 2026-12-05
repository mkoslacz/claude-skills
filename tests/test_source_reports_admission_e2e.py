"""Every admission point before a report's commit reads `Source reports` as resume does.

`docs/audits/pragmatic-review-report-v159.md#CR-01`. A consumer's target-IV replan
(cycle 5, toolkit 16.12.57) verified its two cards and declared `Source reports` as
the guide's own Source plus the two IV originals. Draft preflight, `--staged-gate`
and the dispatcher's verification gate admitted it, the verifier payload named no
tuple, and once committed `observe` and `resume` refused it with no correction.

Each cell drives that shape through the public CLIs: the payload names the value
resume reads, and draft rendering, draft preflight with its staged gate, and the
dispatcher's own commit refuse the three-entry value, naming it; the report written
with the named value publishes, and `observe` and `resume` read both cards verified
and the new below-floor IV open. The fixture is reached through
`tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import json
import subprocess
import sys
from typing import Any
from unittest.mock import patch

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tools.refusal_route import next_step

#: The replan's cards, each re-reading the IV of the head that its own row names.
REPLAN_CARDS = {"IMPL-1": ("src/b.py", "IV-01"), "IMPL-2": ("src/c.py", "IV-02")}


def iv_rows(report: str, rows: tuple[tuple[str, str, str], ...]) -> dict[str, Any]:
    """`## Findings` rows `(ID, card or holistic, severity)` with their effects."""
    return {
        "Findings": {
            "columns": [
                "ID",
                "Type",
                "Severity",
                "Source",
                "Location",
                "Problem",
                "Recommendation",
            ],
            "rows": [
                [
                    identifier,
                    "Fixture drift",
                    severity,
                    card,
                    "`src/a.py`",
                    f"The fixture reading {identifier} is stale. First found by: review — "
                    "verifier. Class: singular — "
                    "one named fixture reading; Reach: pipeline; trigger: fixture "
                    "reading; evidence: fixture",
                    "Refresh the fixture reading.",
                ]
                for identifier, card, severity in rows
            ],
        },
        "Expected effects": {
            "columns": ["Finding", "Observable", "Read how", "Value at emission"],
            "rows": [
                [
                    f"`{report}#{identifier}`",
                    "fixture output",
                    "`python3 -c \"print('fixture')\"`",
                    "stale",
                ]
                for identifier, _card, _severity in rows
            ],
        },
    }


class ReplanVerificationFixture(base.DeliveryFlowFixture):
    """A first round with two target IVs, then a two-card target-IV replan's attempt."""

    def tool(self, script: str, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(base.ROOT / "tools" / script), *arguments],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )

    def replan_guide(self, head: str) -> str:
        """`impl-guide`'s direct target-IV replan of ``head``, committed by the dispatcher."""
        replan = head.removesuffix(".md") + "-impl-guide-20261024-0400.md"
        sections = "".join(
            f"""### {card}: Refresh fixture product file `{file}`

**Source:** `{head}#{iv}`
**Severity/Priority:** medium
**Wave:** 1
**Reasoning tier:** standard

#### What to do

Refresh the stale fixture product file.

#### Scope
- Files: `{file}`
- New files: none
- Dependencies: none

#### Reading at guide time

`{head}#{iv}` — From the repository root: `python3 -c "print('fixture')"`

Value at emission: stale

#### Definition of Done
- [ ] The fixture reading prints `fixture`.
  reading: `python3 -c "print('fixture')"`

"""
            for card, (file, iv) in REPLAN_CARDS.items()
        )
        agents = "".join(
            f"- **Agent {index + 1} — Workstream {chr(ord('A') + index)}: fixture "
            f"refresh {index + 1}** — {card} — files: `{file}` — complexity: S "
            "— reasoning: standard\n"
            for index, (card, (file, _iv)) in enumerate(REPLAN_CARDS.items())
        )
        version = (base.ROOT / "version.txt").read_text(encoding="utf-8").strip()
        scope = ", ".join(f"`{head}#{iv}`" for _file, iv in REPLAN_CARDS.values())
        base._write(
            self.root / replan,
            f"""# Implementation guide — fixture target-IV replan

**Toolkit version:** {version}
**Source:** {base.alias(self.artifact_root, head)}
**Generated:** 2026-10-24 04:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `{self.goal}`
**First guide:** `{self.guide}`
**Parent cycle:** `{self.plan}`
**Acceptance sweep:** none

{sections}## Execution plan

### Guide execution wave 1 (parallel)
{agents}
| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | S | standard | default | none | `fixture repository` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 -c "print('fixture gate')"` |

## Handoff
- Source: `{head}`
- Scope: {scope}
- State: `planned`
- Evidence: `fixture replan`
- Next: `/start-impl {replan}`
""",
        )
        self.dispatcher_commit(replan, "fixture target-IV replan guide")
        return replan

    def replan_attempt(self, path: str) -> dict[str, Any]:
        """Round 1 dirty on two target IVs, the replan's first attempt, its launch."""
        head = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        _impl, _verification, _collections, observed, resumed = self.first_chain_round(
            path,
            findings=iv_rows(
                head,
                (("IV-01", "IMPL-1", "⚠️ med."), ("IV-02", "IMPL-2", "⚠️ med.")),
            ),
        )
        assert observed is not None and resumed is not None
        self.assertEqual("verify dirty", resumed["phase"])
        replan = self.replan_guide(head)
        replan_path, run_id = f"{path}-replan", f"{path}-replan-run"
        self.prepare(replan_path, run_id, guide=replan)
        self.writer_commits(run_id)
        self.assertEqual(
            "ok", self.close_round(replan_path, run_id, 1, final=True)["status"]
        )
        self.retain_final_writer_captures(run_id)
        stem = replan.removesuffix(".md")
        implementation = self.stub_implementation_report(
            replan_path,
            (run_id,),
            cards=tuple(REPLAN_CARDS),
            wave_status="wave 1: 0 (marker present, log 13B)",
            guide=replan,
            report=f"{stem}-impl-report-20261130-1300.md",
            delivery_round="2 of 2",
            summary={"Verification feedback": f"`{head}`"},
            step="replan-report-publish",
        )
        launched = self.launch_verify(
            replan_path,
            implementation,
            collections=(self.records / run_id / "collect.json",),
            cards=tuple(REPLAN_CARDS),
            wave=1,
            guide=replan,
        )
        self.assertEqual("ok", launched["status"])
        return {
            "head": head,
            "replan": replan,
            "replan_path": replan_path,
            "implementation": implementation,
            "verification": f"{stem}-verify-report-20261130-1310.md",
            "snapshot": observed["snapshot"],
            "prompt": self.records / f"verify-{replan_path}" / "prompt.txt",
        }

    def verification_facts(self, state: dict[str, Any]) -> dict[str, Any]:
        """The verifier's facts: both cards verified, one new below-floor IV-01."""
        captured: dict[str, Any] = {}

        def capture(
            _log: str, _report: str, facts: dict[str, Any], **_kwargs: Any
        ) -> dict[str, Any]:
            captured["facts"] = facts
            return {}

        with patch.object(self, "_report_publish", capture):
            self._verification_report(
                state["implementation"],
                card_outcomes=dict.fromkeys(REPLAN_CARDS, "verified"),
                path=state["verification"],
                log_path=state["replan_path"],
                guide=state["replan"],
                delivery_round="2 of 2",
                findings=iv_rows(
                    state["verification"], (("IV-01", "holistic", "💡 low"),)
                ),
            )
        return dict(captured["facts"])

    def consumer_source_reports(self, head: str) -> list[str]:
        """The consumer's value: the guide's own Source plus the two IV originals."""
        return [head, *(f"{head}#{iv}" for _file, iv in REPLAN_CARDS.values())]

    def observe_and_resume(self, state: dict[str, Any], verification: str) -> Any:
        """O(2) after the replan's verification, committed, then public resume."""
        chain.LayoutNewChainTests.observe_round(
            self, state["replan_path"], state["replan"], 2, state["snapshot"]
        )
        return self.resume(state["replan_path"], verification, guide=state["replan"])


class SourceReportsAdmissionCell(ReplanVerificationFixture):
    def exercise(self, path: str) -> None:
        state = self.replan_attempt(path)
        head, report = state["head"], state["verification"]
        named = f"`{head}`"
        refusal = (
            f"{report}: resume: report Source reports differ from Goal roots; a "
            f"report of `{state['replan']}` declares {named} or `{self.source}`"
        )
        prompt = state["prompt"].read_text(encoding="utf-8").splitlines()
        self.assertEqual(
            [
                "Source reports: write the Verification moment's `Source reports` "
                f"field as exactly {named}; it is the value resume reads for this guide."
            ],
            [line for line in prompt if line.startswith("Source reports:")],
        )
        facts = self.verification_facts(state)
        wrong = dict(facts, source_reports=self.consumer_source_reports(head))
        wrong_facts = self.directory / "wrong-facts.json"
        wrong_facts.write_text(json.dumps(wrong), encoding="utf-8")
        drafted = self.tool(
            "round_close.py",
            "draft",
            "--root",
            str(self.root),
            "--facts",
            str(wrong_facts),
            "--artifact-path",
            report,
        )
        self.assertEqual(
            (
                1,
                f"round close blocked: {refusal}; "
                + next_step(base.report_preflight.DRAFT_COMMAND),
            ),
            (drafted.returncode, drafted.stderr.strip().splitlines()[-1]),
        )
        # The verifier's raw draft: the payload's value replaced by the consumer's.
        right = dict(facts, source_reports=[head])
        right_facts = self.directory / "right-facts.json"
        right_facts.write_text(json.dumps(right), encoding="utf-8")
        rendered = self.tool(
            "round_close.py",
            "draft",
            "--root",
            str(self.root),
            "--facts",
            str(right_facts),
            "--artifact-path",
            report,
        )
        self.assertEqual(0, rendered.returncode, rendered.stderr)
        line = f"- **Source reports:** {named}"
        consumer_line = "- **Source reports:** " + ", ".join(
            f"`{ref}`" for ref in self.consumer_source_reports(head)
        )
        self.assertEqual(1, rendered.stdout.count(line + "\n"))
        draft = self.directory / "wrong-draft.md"
        draft.write_text(rendered.stdout.replace(line, consumer_line), encoding="utf-8")
        checked = self.tool(
            "round_close.py",
            "preflight",
            "--root",
            str(self.root),
            "--draft",
            str(draft),
            "--artifact-path",
            report,
            "--role",
            "verification",
            "--staged-gate",
            *(
                part
                for ref in self.consumer_source_reports(head)
                for part in ("--source-report", ref)
            ),
        )
        errors = json.loads(checked.stdout)["errors"]
        self.assertEqual(
            (1, refusal, True),
            (
                checked.returncode,
                errors[0],
                any(
                    "test_every_staged_delivery_report_names_source_reports_resume_accepts"
                    in error
                    for error in errors[1:]
                ),
            ),
        )
        # The dispatcher's own commit of that report refuses and commits nothing.
        before = base.git(self.root, "rev-parse", "HEAD")
        (self.root / report).write_text(
            draft.read_text(encoding="utf-8"), encoding="utf-8"
        )
        base.git(self.root, "add", "--", report)
        message = self.directory / "wrong-message.txt"
        message.write_text("fixture wrong verification\n", encoding="utf-8")
        dispatched = self.tool(
            "lifecycle_gate_dispatch.py",
            "--root",
            str(self.root),
            "--path",
            report,
            "--execute",
            "--then-commit",
            "--message-file",
            str(message),
            "--capture-base",
            before,
            "--capture-output",
            str(self.directory / "wrong-capture.json"),
            "--capture-owner",
            "fixture:dispatch-wrong",
        )
        failing = sorted(
            {
                line.partition(": ")[2].partition(" ")[0]
                for line in (dispatched.stderr + dispatched.stdout).splitlines()
                if line.startswith(("FAIL: ", "ERROR: "))
            }
        )
        self.assertEqual(
            (
                True,
                before,
                [
                    "test_every_staged_delivery_report_names_source_reports_resume_accepts"
                ],
            ),
            (
                dispatched.returncode != 0,
                base.git(self.root, "rev-parse", "HEAD"),
                failing,
            ),
            (dispatched.stderr + dispatched.stdout)[-4000:],
        )
        base.git(self.root, "reset", "--quiet", "--", report)
        (self.root / report).unlink()
        # The value the payload named publishes, and the cycle reads it.
        self._report_publish(state["replan_path"], report, right, guide=state["replan"])
        resumed = self.observe_and_resume(state, report)
        self.assertEqual(
            (
                "verify clean",
                [],
                [],
                [f"{base.alias(self.artifact_root, report)}#IV-01"],
            ),
            (
                resumed["phase"],
                resumed["dirty"],
                resumed["open_target_ivs"],
                resumed["open_below_floor_ivs"],
            ),
        )


class LegacySourceReportsAdmissionTests(SourceReportsAdmissionCell):
    def test_every_admission_point_refuses_the_consumer_source_reports(self) -> None:
        self.exercise("legacy_source_reports_admission")


class NewSourceReportsAdmissionTests(SourceReportsAdmissionCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_every_admission_point_refuses_the_consumer_source_reports(self) -> None:
        self.exercise("new_source_reports_admission")
