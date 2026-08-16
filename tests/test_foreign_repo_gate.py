"""The toolkit exercised against a repository that is not itself.

Every other suite in this repository measures the toolkit against the toolkit's
own corpus. That corpus is large, self-consistent, and written by the same hands
as the checker — so a defect that only shows on a *foreign* repository has no
gate here at all, and the record bears that out: `IV-02` (a `## Card verification`
table inside an HTML comment closing a card from text no reader is shown) reached
`ok` and exit 0 on this suite's own corpus and was found by an adversarial audit
instead.

So these cases build a small repository from scratch, commit it, and run the
shipped `check` against it the way an operator meets it. The fixtures are
deliberately naive — one report, one guide, one verification — because the point
is the path an outsider walks, not coverage of the graph.

This module was written against a tree where case 3 FAILED, which is what makes
it a gate rather than a description: at `d9b177e` the hidden table closed `CR-01`
and `check` printed `ok (1 findings, 1 cards, 0 open)`.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "references" / "finding_guard.py"

REPORT = """# Code review report v1

## Findings

| ID | Severity | Location | Problem | Recommendation |
|----|----------|----------|---------|----------------|
| CR-01 | critical | src/billing.py | charge() does not validate its input | reject negatives |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/code-review-report-v1.md#CR-01` | a test rejecting a negative amount | run the suite | no such test |

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `open`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/code-review-report-v1.md`
"""

GUIDE = """# Guide

### IMPL-1: Validate the charge amount

**Source:** `docs/audits/code-review-report-v1.md#CR-01`

#### Definition of Done
- [ ] negatives rejected

## Handoff
- Source: `docs/audits/code-review-report-v1.md`
- Scope: `docs/audits/code-review-report-v1.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide-20260101-0900.md`
"""

# The verification whose entire table sits inside an HTML comment. A reader is
# shown nothing; the retired allowlist showed the guard a closure.
HIDDEN_VERIFICATION = """# Verification

<!--
## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/guide-20260101-0900.md#IMPL-1` | verified | hidden from every reader |
-->

## Handoff
- Source: `docs/impl-guides/guide-20260101-0900.md`
- Scope: `docs/impl-guides/guide-20260101-0900.md#IMPL-1`
- State: `verified`
- Evidence: `none`
- Next: `none`
"""

POLISH_REPORT = """# Raport

## Findings

| ID | Severity | Location | Problem | Recommendation |
|----|----------|----------|---------|----------------|
| OP-01 | medium | src/billing.py | brak testu | dodac test |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/{name}#OP-01` | a test | run it | absent |

## Handoff
- Source: `operator`
- Scope: `OP-01`
- State: `open`
- Evidence: `uncommitted`
- Next: `none`
"""


class ForeignRepositoryGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the foreign-repo gate needs git")

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.repo = Path(self.scratch.name) / "foreign"
        (self.repo / "src").mkdir(parents=True)
        (self.repo / "docs" / "audits").mkdir(parents=True)
        (self.repo / "docs" / "impl-guides").mkdir(parents=True)
        (self.repo / "src" / "billing.py").write_text(
            "def charge(amount):\n    return amount\n", encoding="utf-8"
        )
        self.git("init", ".")
        self.git("config", "user.email", "gate@example.com")
        self.git("config", "user.name", "Gate")
        self.write("docs/audits/code-review-report-v1.md", REPORT)
        self.commit("a foreign repo with one open finding")

    def git(self, *args: str) -> None:
        subprocess.run(
            ["git", *args],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        )

    def write(self, relative: str, text: str) -> None:
        (self.repo / relative).write_text(text, encoding="utf-8")

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-m", message)

    def check(self) -> subprocess.CompletedProcess[str]:
        # `sys.executable`, never a bare `python3`: the guard has a runtime
        # dependency, and a `python3` on PATH without it collapses in the loader
        # so every case below would pass or fail for a reason that has nothing to
        # do with what it asserts.
        return subprocess.run(
            [
                sys.executable,
                str(GUARD),
                "check",
                "--root",
                str(self.repo),
                "--base",
                "HEAD",
            ],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_a_foreign_repository_derives_its_own_open_finding(self) -> None:
        """The control: without it, a guard that refused everything would pass
        the two refusal cases below and the hidden-table case as well."""
        result = self.check()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("1 open", result.stdout)

    def test_a_card_verification_no_reader_is_shown_closes_nothing(self) -> None:
        """`IV-02`, measured where it matters — someone else's repository.

        Either answer is correct: quote the comment so the table mints no
        closure, or refuse the artifact by name. What is not correct is the
        behaviour this test was written against, where `check` printed
        `ok (1 findings, 1 cards, 0 open)` and exited 0.
        """
        self.write("docs/impl-guides/guide-20260101-0900.md", GUIDE)
        self.write(
            "docs/impl-guides/guide-20260101-0900-verify-report-20260101-1000.md",
            HIDDEN_VERIFICATION,
        )
        self.commit("a verification whose table no reader is shown")

        result = self.check()
        if result.returncode == 0:
            self.assertIn(
                "1 open",
                result.stdout,
                "a table inside an HTML comment closed a card from text no reader "
                f"is shown: {result.stdout.strip()}",
            )
        else:
            self.assertIn(
                "verify-report-20260101-1000.md",
                result.stdout + result.stderr,
                "a refusal must name the artifact it refuses",
            )

    def test_an_accented_report_name_is_reached_like_any_other(self) -> None:
        """The operator's own case: reports are named in Polish.

        A composed name is what every editor and every `pathlib.write_text`
        produces, and it must simply work — `check` reaching every artifact,
        not refusing one it cannot match against Git's own spelling.
        """
        name = unicodedata.normalize("NFC", "raport-wstępny-v1.md")
        self.write(f"docs/audits/{name}", POLISH_REPORT.format(name=name))
        self.commit("a report whose name is not ASCII")

        result = self.check()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("compared 2 of 2", result.stdout)

    def test_a_source_ref_to_a_report_that_does_not_exist_is_refused(self) -> None:
        self.write(
            "docs/impl-guides/dangling-20260101-1100.md",
            GUIDE.replace("code-review-report-v1.md", "code-review-report-v9.md")
            .replace("CR-01", "CR-99")
            .replace("guide-20260101-0900.md", "dangling-20260101-1100.md"),
        )
        self.commit("a guide citing a report nobody wrote")

        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("code-review-report-v9.md", result.stdout + result.stderr)

    def test_a_repository_configured_fsmonitor_never_executes(self) -> None:
        """CR-01: a target-controlled `core.fsmonitor` program must not run.

        `git status`/`diff`/`ls-files` all honour a repository's own
        `core.fsmonitor`, and this guard's mandated flow runs *inside* the
        audited project — so a hostile checkout could make `check` execute a
        program of the target's choosing as the operator, silently, with exit
        0. Follows the marker shape `tests/test_scratch_workspace_contract.py`
        already uses for the identical class in the managed-probe module: a
        marker program the fsmonitor writes to, asserted absent afterwards.
        """
        marker = Path(self.scratch.name) / "fsmonitor-ran"
        fsmonitor = Path(self.scratch.name) / "fsmonitor.sh"
        fsmonitor.write_text(f"#!/bin/sh\ntouch {marker}\nexit 1\n", encoding="utf-8")
        fsmonitor.chmod(0o755)
        self.git("config", "core.fsmonitor", str(fsmonitor))

        result = self.check()

        self.assertFalse(
            marker.exists(),
            "a repository-configured fsmonitor executed during a guard run",
        )
        self.assertEqual(0, result.returncode, result.stderr)

    def test_rewriting_a_committed_report_is_refused(self) -> None:
        path = self.repo / "docs" / "audits" / "code-review-report-v1.md"
        path.write_text(
            path.read_text(encoding="utf-8") + "\nrewritten\n", encoding="utf-8"
        )

        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("code-review-report-v1.md", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
