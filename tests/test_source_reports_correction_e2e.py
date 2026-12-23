"""A committed verification whose `Source reports` resume refuses is corrected, not lost.

`docs/audits/pragmatic-review-report-v159.md#CR-02`. The consumer's round-4
verification of a target-IV replan (cycle 5, toolkit 16.12.57) verified both cards
and emitted one below-floor IV-01, then named its guide's Source plus the two IV
originals as `Source reports`. Committed, `observe` and `resume` refused it, an edit
is refused as a rewrite, and a second verification of the same attempt cannot drop
it from the walked chain.

Each cell commits that report as 16.12.57 history, its IV row without the
`First found by:` clause that release never wrote, writes its correction with
`round_close.py correct-source`, commits the correction through the dispatcher's
staged gate, which reads it as the original's history (G-424-Q4), and reruns the
refused commands unchanged: `observe` records O(2) and
`resume` from the original reads both cards verified, IV-01 open below the floor
under the original report's identity and the original's round. The fixture is reached through
`tests.test_source_reports_admission_e2e` by attribute.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

from tests import test_delivery_flow_e2e as base
from tests import test_source_reports_admission_e2e as admission
from tools.refusal_route import next_step
from tools import round_close

#: The verifier fixture's origin clause, which no report before 16.12.59 carried.
ORIGIN_CLAUSE = "First found by: review — verifier. "


class SourceReportsCorrectionCell(admission.ReplanVerificationFixture):
    def open_refs(self) -> list[str]:
        opened = subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "references" / "finding_guard.py"),
                "open",
                "--root",
                str(self.root),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        return sorted(set(re.findall(r"docs/[^\s|`]+\.md#IV-\d+", opened.stdout)))

    def exercise(self, path: str) -> None:
        state = self.replan_attempt(path)
        head, report = state["head"], state["verification"]
        corrected = report.replace("20261130-1310", "20261130-1311")
        facts = dict(self.verification_facts(state), source_reports=[head])
        facts_path = self.directory / "facts.json"
        facts_path.write_text(json.dumps(facts), encoding="utf-8")
        rendered = self.tool(
            "round_close.py",
            "draft",
            "--root",
            str(self.root),
            "--facts",
            str(facts_path),
            "--artifact-path",
            report,
        )
        self.assertEqual(0, rendered.returncode, rendered.stderr)
        named = f"- **Source reports:** `{head}`"
        self.assertEqual(1, rendered.stdout.count(named + "\n"))
        self.assertEqual(1, rendered.stdout.count(ORIGIN_CLAUSE))
        consumer = "- **Source reports:** " + ", ".join(
            f"`{ref}`" for ref in self.consumer_source_reports(head)
        )
        # The consumer's report, committed under 16.12.57, whose gates admitted it.
        (self.root / report).write_text(
            rendered.stdout.replace(named, consumer).replace(ORIGIN_CLAUSE, ""),
            encoding="utf-8",
        )
        base.git(self.root, "add", "--", report)
        base.git(self.root, "commit", "--quiet", "--message", "fixture 16.12.57 report")
        observe = (
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--guide",
            state["replan"],
            "--iter",
            "2",
            "--delivery-round",
            "2",
            "--phase",
            "verify",
            "--round-cost",
            "1",
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            state["snapshot"],
        )
        resume = (
            "resume",
            "--root",
            str(self.root),
            "--guide",
            state["replan"],
            "--ledger",
            str(self.root / self.ledger),
            "--verification",
        )
        refusal = (
            "round close blocked: resume: report Source reports differ from Goal roots; "
            + next_step(
                round_close.NEXT_CORRECT_SOURCE.replace("<verification report>", report)
            )
        )
        refused = self.tool("round_close.py", *observe)
        self.assertEqual(
            (1, refusal), (refused.returncode, refused.stderr.strip().splitlines()[-1])
        )
        # `resume` reads the committed report as it stands and asks for its row.
        read = self.tool("round_close.py", *resume, report)
        state_read = json.loads(read.stdout)
        self.assertEqual(
            (0, [], "write O(2)"),
            (
                read.returncode,
                state_read["contradictions"],
                state_read["next_action"].partition(":")[0],
            ),
        )
        written = self.tool(
            "round_close.py",
            "correct-source",
            "--root",
            str(self.root),
            "--report",
            report,
            "--output",
            str(self.root / corrected),
        )
        self.assertEqual(
            (0, report, corrected, [head], False),
            (
                written.returncode,
                *(
                    json.loads(written.stdout or "{}").get(key)
                    for key in ("supersedes", "report", "source_reports", "committed")
                ),
            ),
            written.stderr,
        )
        again = self.tool(
            "round_close.py",
            "correct-source",
            "--root",
            str(self.root),
            "--report",
            report,
            "--output",
            str(self.root / report.replace("20261130-1310", "20261130-1312")),
        )
        self.assertEqual(
            (
                1,
                f"round close blocked: correct-source: {corrected} already supersedes {report}; "
                + next_step(round_close.NEXT_RESUME),
            ),
            (again.returncode, again.stderr.strip().splitlines()[-1]),
        )
        self.dispatcher_commit(corrected, "fixture Source reports correction")
        # The consumer reruns its refused commands unchanged: the original stays
        # the attempt's verification, its IV-01 keeps its identity.
        resumed = self.observe_and_resume(state, report)
        original = f"{base.alias(self.artifact_root, report)}#IV-01"
        from_correction = self.tool("round_close.py", *resume, corrected)
        self.assertEqual(
            (
                "verify clean",
                [],
                [],
                [original],
                [original],
                [2],
                (
                    0,
                    f"round close: --verification names {corrected}; the chain ends "
                    f"at {report}",
                ),
            ),
            (
                resumed["phase"],
                resumed["dirty"],
                resumed["open_target_ivs"],
                resumed["open_below_floor_ivs"],
                [ref for ref in self.open_refs() if "-1310" in ref or "-1311" in ref],
                resumed["guide_chain"][-1]["rounds"],
                (
                    from_correction.returncode,
                    from_correction.stderr.strip().splitlines()[-1],
                ),
            ),
        )


class LegacySourceReportsCorrectionTests(SourceReportsCorrectionCell):
    def test_a_committed_source_reports_defect_is_corrected_and_resumes(self) -> None:
        self.exercise("legacy_source_reports_correction")


class NewSourceReportsCorrectionTests(SourceReportsCorrectionCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_committed_source_reports_defect_is_corrected_and_resumes(self) -> None:
        self.exercise("new_source_reports_correction")
