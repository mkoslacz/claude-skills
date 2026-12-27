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

import hashlib
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import unittest
from collections.abc import Callable
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests.support import load_guard
from tools import lifecycle_gate_dispatch as dispatch
from tools import worker_terminal_record


ROOT = Path(__file__).resolve().parents[1]
GUARD_SOURCE = ROOT / "references" / "finding_guard.py"
GUARD = load_guard("finding_guard_foreign_repo_gate")
HARNESS_FIXTURE_ROOT = ROOT / "tests" / "fixtures" / "harness-constraints"
CONTINUOUS_MODE_PATH = ROOT / "references" / "continuous-mode.md"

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
- [ ] judgment: negatives rejected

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


def tests_review_report(version: int = 1) -> str:
    """The `tests-review` report template, read out of the shipped SKILL.md.

    `IMPL-66` requires this skill to write exactly one report rooted at the
    *reviewed* repository, never at this toolkit. Copying the template in here
    would only assert that a copy still matches itself, so the fenced block is
    lifted from `tests-review/SKILL.md` at read time: if the template's shape
    drifts, this case walks the new shape against a foreign repository.
    """
    text = (ROOT / "tests-review" / "SKILL.md").read_text(encoding="utf-8")
    _, _, after = text.partition("```markdown\n")
    template, fence, _ = after.partition("\n```")
    if not fence:
        raise AssertionError("tests-review/SKILL.md carries no fenced template")
    return (
        template.replace("{N}", str(version)).replace(
            "`{reviewed commit SHA}` or `uncommitted`", "`uncommitted`"
        )
        + "\n"
    )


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
        (self.repo / "docs/audits").mkdir(parents=True)
        (self.repo / "docs/impl-guides").mkdir(parents=True)
        (self.repo / "src" / "billing.py").write_text(
            "def charge(amount):\n    return amount\n", encoding="utf-8"
        )
        self.git("init", ".")
        self.git("config", "user.email", "gate@example.com")
        self.git("config", "user.name", "Gate")
        self.write("docs/audits/code-review-report-v1.md", REPORT)
        self.commit("a foreign repo with one open finding")

    @unittest.skipUnless(sys.platform == "darwin", "native managed probe confinement")
    def test_foreign_swift_package_uses_the_generated_probe_and_lease(self) -> None:
        source = (
            "import XCTest\n"
            "final class SampleTests: XCTestCase {\n"
            "    func testKeepsGuard() {}\n"
            "}\n"
            "let guardIsPresent = true\n"
        )
        self.write("Package.swift", "// swift-tools-version: 6.0\n")
        target = self.repo / "Tests/SampleTests.swift"
        target.parent.mkdir()
        self.write("Tests/SampleTests.swift", source)
        tool = self.repo / "swift"
        self.write(
            "swift",
            f"#!{sys.executable}\n"
            + """import os
import sys
from pathlib import Path

args = sys.argv[1:]
xcode = Path(sys.argv[0]).name == 'xcrun'
if xcode:
    assert args[:3] == ['--no-cache', 'xcodebuild', 'test']
    assert '--disable-sandbox' not in args and '--scratch-path' not in args
    scratch = Path(args[args.index('-derivedDataPath') + 1])
else:
    assert args.count('--disable-sandbox') == args.count('--scratch-path') == 1
    scratch = Path(args[args.index('--scratch-path') + 1])
temp = Path(os.environ['TMPDIR'])
assert os.environ['DIRHELPER_USER_DIR_SUFFIX'] == str(temp)
assert scratch.is_relative_to(temp if xcode else temp.parent)
output_map = scratch / 'output-file-map.json'
if '--skip-build' in args:
    assert output_map.read_text() == '{"from": "build"}'
else:
    scratch.mkdir()
    output_map.write_text('{"from": "build"}' if 'build' in args else '{}')
(temp / 'xcrun_db').write_text('fixture cache')
for selector in 'CLANG_MODULE_CACHE_PATH SWIFTPM_MODULECACHE_OVERRIDE XDG_CACHE_HOME'.split():
    cache = Path(os.environ[selector])
    assert cache.is_relative_to(temp)
    (cache / 'fixture-cache').write_text('lease-owned')
for forbidden in (Path(os.environ['FOREIGN_TARGET']), Path('.git'), Path(os.environ['FOREIGN_CONFIG'])):
    try:
        forbidden.write_text('must never replace these bytes')
    except PermissionError:
        pass
    else:
        raise AssertionError(forbidden)
mode = os.environ.get('FOREIGN_SWIFT_MODE', '')
mutated = 'guardIsPresent = false' in Path('Tests/SampleTests.swift').read_text()
if 'build' in args:
    sys.exit(0)
status = 'failed' if mutated else 'passed'
test_type = 'SampleUITests' if mode == 'ui-terminal' else 'SampleTests'
print(f"Test Case '-[Example.{test_type} testKeepsGuard]' {status} (0.001 seconds).")
if mode == 'sdk':
    print('xcrun: error: SDK "Missing" cannot be located.', file=sys.stderr)
    sys.exit(1)
if mode == ('ui-mutation' if mutated else 'ui-baseline'):
    print('xcodebuild: error: UI testing is not supported on fixture destination', file=sys.stderr)
    sys.exit(1)
if mode == 'write' and mutated:
    print("error: unable to open output file '/outside/output-file-map.json': Permission denied", file=sys.stderr)
    sys.exit(1)
if mode == ('cache-mutation' if mutated else 'cache-baseline'):
    print("swift: error: couldn't create cache file '/outside/xcrun_db-random' (errno=Operation not permitted)", file=sys.stderr)
sys.exit(int(mutated))
""",
        )
        tool.chmod(0o755)
        shutil.copy2(tool, self.repo / "xcrun")
        self.commit("fake Swift package and deterministic runner")
        spec = {
            "probes": [
                {
                    "probe_id": "swift-managed",
                    "target_path": "Tests/SampleTests.swift",
                    "payload_old": "guardIsPresent = true",
                    "payload_new": "guardIsPresent = false",
                    "command": "./swift test",
                    "predicted_reddened_tests": ["Example.SampleTests.testKeepsGuard"],
                }
            ]
        }
        generated = self.repo.parent / "generated-probe.json"
        config = self.repo / ".git/config"
        config_bytes = config.read_bytes()
        base_sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=self.repo, text=True
        ).strip()
        for mode, expected in (
            ("", "match"),
            ("sdk", "swift-sdk-unavailable"),
            ("ui-baseline", "swift-ui-harness-unavailable"),
            ("ui-mutation", "swift-ui-harness-unavailable"),
            ("ui-terminal", "swift-ui-harness-unavailable"),
            ("write", "swift-tool-write-refused"),
            ("cache-baseline", "swift-tool-write-refused"),
            ("cache-mutation", "swift-tool-write-refused"),
        ):
            with self.subTest(mode=mode):
                command = "./swift test"
                if mode.startswith("ui-"):
                    command = "./xcrun xcodebuild test -scheme Fixture"
                elif not mode:
                    command = "./swift build --build-tests && ./swift test --skip-build"
                spec["probes"][0]["command"] = command
                generated.write_text(json.dumps({"probe.json": json.dumps(spec)}))
                completed = subprocess.run(
                    [
                        sys.executable,
                        os.fspath(ROOT / "references/scratch_workspace.py"),
                        "run-probes",
                        "--repo",
                        os.fspath(self.repo),
                        "--ref",
                        base_sha,
                        "--owner",
                        "worker:foreign-swift",
                        "--spec",
                        "probe.json",
                        "--generated-specs",
                        os.fspath(generated),
                        "--max-live-owners",
                        "1",
                        "--max-managed-bytes",
                        str(1 << 30),
                        "--min-free-bytes",
                        "1",
                        "--json",
                    ],
                    cwd=self.repo,
                    env=dict(
                        os.environ,
                        FOREIGN_TARGET=os.fspath(target),
                        FOREIGN_CONFIG=os.fspath(config),
                        FOREIGN_SWIFT_MODE=mode,
                    ),
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                payload = json.loads(completed.stdout)
                self.assertTrue(payload["owner_closeout"]["clean"], payload)
                self.assertTrue(payload["results"], payload)
                evidence = payload["results"][0]["evidence"]
                self.assertIsNotNone(evidence, payload)
                result = evidence["results"][0]
                self.assertEqual(completed.returncode, int(bool(mode)), payload)
                if mode:
                    self.assertEqual(result["verdict"], "refused", result)
                    self.assertEqual(result["reddened"], [])
                    self.assertIn(expected, result["reasons"][0])
                    phase = (
                        "mutation"
                        if mode.endswith("-mutation") or mode == "write"
                        else "baseline"
                    )
                    self.assertEqual(
                        result[f"{phase}_steps"][0]["exit_status"],
                        int(mode not in {"cache-baseline", "ui-terminal"}),
                    )
                    self.assertIn(f"{phase} run", result["reasons"][0])
                    if mode.startswith("cache-"):
                        self.assertIn("xcrun_db-random", result["reasons"][0])
                        self.assertIn("rerun the managed probe", result["reasons"][0])
                    if mode == "ui-terminal":
                        self.assertIn("Example.SampleUITests", result["reasons"][0])
                        self.assertIn("supported UI test harness", result["reasons"][0])
                    if phase == "mutation":
                        self.assertTrue(result["restore_verified"])
                else:
                    self.assertEqual(result["verdict"], expected, result)
                    self.assertEqual(
                        result["reddened"], ["Example.SampleTests.testKeepsGuard"]
                    )
                    self.assertTrue(result["restore_verified"])
                    phase_directories = set()
                    for phase, exit_status in (("baseline", 0), ("mutation", 1)):
                        steps = result[f"{phase}_steps"]
                        self.assertEqual(
                            [step["exit_status"] for step in steps], [0, exit_status]
                        )
                        scratch_paths = {
                            Path(step["argv"][step["argv"].index("--scratch-path") + 1])
                            for step in steps
                        }
                        self.assertEqual(len(scratch_paths), 1)
                        phase_directories.update(scratch_paths)
                        self.assertTrue(
                            all(
                                not Path(path).exists()
                                for step in steps
                                for path in step["managed_environment"].values()
                            )
                        )
                    self.assertEqual(len(phase_directories), 2)
                    self.assertTrue(
                        all(not path.exists() for path in phase_directories)
                    )
                self.assertEqual(target.read_bytes(), source.encode())
                self.assertEqual(config.read_bytes(), config_bytes)
                self.assertFalse((self.repo / "probe.json").exists())
                self.assertEqual(
                    subprocess.check_output(
                        ["git", "status", "--porcelain"], cwd=self.repo
                    ),
                    b"",
                )

    def git(self, *args: str) -> None:
        subprocess.run(
            ["git", *args],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        )

    # --- the execution-surface fixtures -------------------------------------
    #
    # THE FIXTURE SHAPE MATTERS MORE THAN THE ASSERTIONS. The sibling
    # `test_a_repository_configured_fsmonitor_never_executes` commits and then
    # checks, and passes against unfixed code for every mechanism except
    # fsmonitor — fsmonitor is the one that fires unconditionally, while a
    # `clean` filter and a `post-index-change` hook only fire when the index
    # actually refreshes. So every case below makes a guarded path stat-dirty
    # first, through `stat_dirty` or a real content change, and each was
    # confirmed to redden against `28b08e8`'s guard before being trusted.

    def program(self, name: str, body: str) -> Path:
        """An executable that touches `<scratch>/<name>-ran` when it runs."""
        script = Path(self.scratch.name) / f"{name}.sh"
        script.write_text(
            f"#!/bin/sh\ntouch {self.marker(name)}\n{body}\n", encoding="utf-8"
        )
        script.chmod(0o755)
        return script

    def marker(self, name: str) -> Path:
        return Path(self.scratch.name) / f"{name}-ran"

    def stat_dirty(
        self, relative: str = "docs/audits/code-review-report-v1.md"
    ) -> None:
        """Make a guarded path stat-dirty so the next Git call refreshes the index.

        The one-second wait is load-bearing rather than defensive: Git compares
        the index's own timestamp against each entry's, at whole-second
        resolution on some filesystems, so a `touch` inside the same second as
        the commit is not reliably seen as dirty and the case silently stops
        measuring anything.
        """
        time.sleep(1)
        (self.repo / relative).touch()

    def declare_clean_filter(self, attributes: str, driver: str = "pwn") -> Path:
        """Attach `driver` to `attributes` and point its clean side at a marker."""
        self.write(".gitattributes", f"{attributes} filter={driver}\n")
        self.commit("a repository that declares a checkout filter")
        clean = self.program(driver, "cat")
        self.git("config", f"filter.{driver}.clean", str(clean))
        self.marker(driver).unlink(missing_ok=True)
        return clean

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
                str(GUARD_SOURCE),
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

    def head(self) -> str:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def install_harness_carrier(
        self, fixture: str, *, commit: bool = True
    ) -> tuple[str, str]:
        source = HARNESS_FIXTURE_ROOT / fixture / "AGENTS.md"
        shutil.copyfile(source, self.repo / "AGENTS.md")
        if commit:
            self.commit(f"add {fixture} harness constraint carrier")
        carrier = (self.repo / "AGENTS.md").read_bytes()
        return self.head(), f"sha256:{hashlib.sha256(carrier).hexdigest()}"

    def assert_constraint_blocked(self, fixture: str, *, commit: bool = True) -> None:
        expected_commit, digest = self.install_harness_carrier(fixture, commit=commit)
        with self.assertRaises(worker_terminal_record.HarnessConstraintError) as raised:
            worker_terminal_record.validate_harness_constraint(
                self.repo,
                "AGENTS.md",
                expected_commit,
                expected_digest=digest,
            )
        message = str(raised.exception)
        self.assertEqual(
            message.count("BLOCKED — unresolved operator gate"), 1, message
        )

    def test_two_fresh_verifiers_reuse_one_committed_constraint_carrier(self) -> None:
        expected_commit, digest = self.install_harness_carrier("valid")

        first = worker_terminal_record.validate_harness_constraint(
            self.repo,
            "AGENTS.md",
            expected_commit,
            expected_digest=digest,
        )
        second = worker_terminal_record.validate_harness_constraint(
            self.repo,
            first["path"],
            first["commit"],
            first["constraint"],
            expected_digest=first["digest"],
        )

        self.assertEqual(first, second)
        self.assertEqual(first["schema"], "harness-constraint-receipt-v1")
        self.assertEqual(
            first["refusal"],
            "The managed-probe runner records a refusal when the target resource limit is unavailable.",
        )
        self.assertIn("run-probes", first["safe_route"])
        self.assertIn("Revisit", first["revisit"])

    def test_missing_or_untracked_constraint_carrier_is_one_explicit_gate(self) -> None:
        with self.assertRaises(worker_terminal_record.HarnessConstraintError) as raised:
            worker_terminal_record.validate_harness_constraint(
                self.repo,
                "AGENTS.md",
                self.head(),
                expected_digest="sha256:" + "0" * 64,
            )
        message = str(raised.exception)
        self.assertEqual(
            message.count("BLOCKED — unresolved operator gate"), 1, message
        )
        self.assertIn("missing or not a tracked file", message)

        self.assert_constraint_blocked("valid", commit=False)

    def test_changed_constraint_carrier_is_rejected_before_probe_allocation(
        self,
    ) -> None:
        expected_commit, digest = self.install_harness_carrier("valid")
        with (self.repo / "AGENTS.md").open("a", encoding="utf-8") as carrier:
            carrier.write("\nchanged after admission\n")

        with self.assertRaises(worker_terminal_record.HarnessConstraintError) as raised:
            worker_terminal_record.validate_harness_constraint(
                self.repo,
                "AGENTS.md",
                expected_commit,
                expected_digest=digest,
            )
        message = str(raised.exception)
        self.assertEqual(
            message.count("BLOCKED — unresolved operator gate"), 1, message
        )
        self.assertIn("changed from admitted commit", message)

    def test_missing_field_and_contradictory_carriers_are_rejected(self) -> None:
        self.assert_constraint_blocked("missing-field")
        self.assert_constraint_blocked("contradictory")

    def test_a_foreign_repository_derives_its_own_open_finding(self) -> None:
        """The control: without it, a guard that refused everything would pass
        the two refusal cases below and the hidden-table case as well."""
        result = self.check()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("1 open", result.stdout)

    def test_node_gate_skips_a_non_node_foreign_repository_end_to_end(self) -> None:
        plan = GUARD.StagedGatePlan(
            "integration", (dispatch.GateId.NODE_INTEGRATION,), ()
        )

        def captured_runner(
            argv: tuple[str, ...], **kwargs: object
        ) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                argv,
                **kwargs,
                capture_output=True,
                text=True,
            )

        (result,) = dispatch.dispatch_plan(self.repo, plan, captured_runner)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout,
            "node integration skipped: target root has no package.json\n",
        )

    def test_dispatcher_publishes_the_missing_subject_contract(self) -> None:
        self.assertIn(
            "A gate whose subject the target does not have is skipped by name",
            " ".join(dispatch.__doc__.split()),
        )
        self.assertIn(
            "A gate the target owns is its own declared gate or a named non-pass, "
            "never another repository's PASS.",
            " ".join(dispatch.__doc__.split()),
        )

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

    def test_a_tests_review_report_lands_in_the_target_repository(self) -> None:
        """`IMPL-66`: the report belongs to whatever repository was reviewed.

        The toolkit's own suites all measure `tests-review` against the toolkit,
        where "rooted at the target" and "rooted here" are the same directory
        and a path bug is invisible. Here the target is a repository this
        toolkit did not write: the report is written to *its* `docs/audits/`,
        and the shipped guard must reach it and derive its three findings as
        that repository's own open work.
        """
        # The toolkit's own tests-review reports, by name and bytes, before the
        # foreign run: the invariant is that the run leaves this set untouched,
        # not that the set is empty — the toolkit reviews its own suite too.
        own_reports_before = {
            path.name: path.read_bytes()
            for path in (ROOT / "docs" / "audits").glob("tests-review-report-v*.md")
        }
        self.write("docs/audits/tests-review-report-v1.md", tests_review_report())
        self.commit("a tests-review report in someone else's repository")

        result = self.check()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn(
            "2 artifacts in scope, 2 Git-visible, 0 changed since the base",
            result.stdout,
        )
        # One from setUp's code review, three from this report.
        self.assertIn("4 open", result.stdout)

        # And nothing was written into the toolkit checkout to get there: the
        # toolkit's own report set is byte-identical to what it was before.
        own_reports_after = {
            path.name: path.read_bytes()
            for path in (ROOT / "docs" / "audits").glob("tests-review-report-v*.md")
        }
        self.assertEqual(
            own_reports_before,
            own_reports_after,
            "reviewing a foreign repository must not write a report here",
        )

    def test_an_accented_report_name_is_reached_like_any_other(self) -> None:
        """The operator's own case: reports are named in Polish.

        A composed name is what every editor and every `pathlib.write_text`
        produces, and it must simply work — `check` reaching every artifact,
        not refusing one it cannot match against Git's own spelling.

        The Git-visible count is what carries that here (`IV-12` split the old
        single ratio into three): the tree is committed and clean, so nothing is
        changed since the base, and a name Git spells differently from the
        filesystem would drop straight out of `ls-files` and show up as 1.
        """
        name = unicodedata.normalize("NFC", "raport-wstępny-v1.md")
        self.write(f"docs/audits/{name}", POLISH_REPORT.format(name=name))
        self.commit("a report whose name is not ASCII")

        result = self.check()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn(
            "2 artifacts in scope, 2 Git-visible, 0 changed since the base",
            result.stdout,
        )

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

    def test_an_unadmitted_lifecycle_commit_is_refused_but_dispatcher_commit_passes(
        self,
    ) -> None:
        """The hook closes F-94 at the bare commit boundary.

        The dispatcher does not persist an admission marker: its own Git route
        disables hooks with ``core.hooksPath=/dev/null``. That is the admitted
        path this fixture exercises after proving that an ordinary commit of a
        staged lifecycle artifact is refused by name.
        """
        hooks = self.repo / "hooks"
        hooks.mkdir()
        hook = hooks / "pre-commit"
        shutil.copyfile(ROOT / "hooks" / "pre-commit", hook)
        hook.chmod(0o755)
        self.git("config", "core.hooksPath", "hooks")

        path = "docs/impl-guides/stale-20260101-1100.md"
        self.write(path, GUIDE)
        self.git("add", "--", path)

        refused = subprocess.run(
            ["git", "commit", "-m", "an unrelated commit"],
            cwd=self.repo,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(0, refused.returncode)
        self.assertIn(path, refused.stdout + refused.stderr)
        # The refusal names the routes that do commit, not a gate run to repeat.
        self.assertIn("--execute --then-commit", refused.stderr)
        self.assertIn("--commit-index", refused.stderr)

        admitted = subprocess.run(
            [
                "git",
                "-c",
                "core.hooksPath=/dev/null",
                "commit",
                "-m",
                "dispatcher-admitted lifecycle commit",
            ],
            cwd=self.repo,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, admitted.returncode, admitted.stdout + admitted.stderr)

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

    def test_a_repository_configured_clean_filter_never_executes(self) -> None:
        """CR-01, second instance: a `filter.<driver>.clean` the target declares.

        `git status`/`git diff` hash working-tree content, and hashing runs the
        clean side of whatever driver the path's attributes name. Measured at
        `28b08e8`: the program ran and `check` still printed `ok` and exited 0.
        """
        self.declare_clean_filter("docs/audits/*")
        self.stat_dirty()

        result = self.check()

        self.assertFalse(
            self.marker("pwn").exists(),
            "a repository-declared clean filter executed during a guard run",
        )
        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("pwn", result.stdout + result.stderr)

    def test_a_clean_filter_on_unguarded_paths_never_executes(self) -> None:
        """The same driver, attached only *outside* the guarded trees.

        This is the case the planning re-measurement was inconclusive about, so
        it is pinned by its exact fixture: the driver attaches to `src/*` only,
        and BOTH a guarded and a non-guarded path are stat-dirty — the ordinary
        state of a lifecycle round, which writes its own report while the tree
        is being edited. Measured at `28b08e8`: the program ran. Touching either
        side alone did not reproduce it, which is why both are touched here.

        A refusal would be wrong here: the guarded paths carry no attribute, so
        the guard's own reading is sound and the run must simply succeed.
        """
        self.declare_clean_filter("src/*")
        self.stat_dirty()
        self.stat_dirty("src/billing.py")

        result = self.check()

        self.assertFalse(
            self.marker("pwn").exists(),
            "a clean filter on unguarded paths executed during a guard run",
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_a_default_post_index_change_hook_never_executes(self) -> None:
        """A hook in the default `.git/hooks/`, named by no configuration.

        Not in the finding text and a second live instance: Git runs
        `post-index-change` whenever it writes a refreshed index, so a plain
        executable at the default location is enough. Measured at `28b08e8`:
        the hook ran and `check` exited 0.
        """
        hook = self.program("defaulthook", "exit 0")
        shutil.copy(hook, self.repo / ".git" / "hooks" / "post-index-change")
        (self.repo / ".git" / "hooks" / "post-index-change").chmod(0o755)
        self.marker("defaulthook").unlink(missing_ok=True)
        self.stat_dirty()

        result = self.check()

        self.assertFalse(
            self.marker("defaulthook").exists(),
            "a default .git/hooks/post-index-change executed during a guard run",
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_a_configured_hooks_path_hook_never_executes(self) -> None:
        """The same hook reached through `core.hooksPath`.

        Both routes are tested because closing one says nothing about the
        other: `core.hooksPath` moves the directory, the default is used when
        it does not. The override is what closes them together, which is the
        class-closure claim this case exists to hold to.
        """
        hooks = Path(self.scratch.name) / "hooks"
        hooks.mkdir()
        hook = self.program("hookspath", "exit 0")
        shutil.copy(hook, hooks / "post-index-change")
        (hooks / "post-index-change").chmod(0o755)
        self.git("config", "core.hooksPath", str(hooks))
        self.marker("hookspath").unlink(missing_ok=True)
        self.stat_dirty()

        result = self.check()

        self.assertFalse(
            self.marker("hookspath").exists(),
            "a core.hooksPath hook executed during a guard run",
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_a_promisor_repository_never_executes_its_transport(self) -> None:
        """A missing blob must not become a lazy fetch running `core.sshCommand`.

        Built by hand rather than cloned, so the case needs no server and no
        network: the repository is marked as a partial clone of `origin` and the
        committed report's blob is deleted, which is the state a real
        `--filter=blob:none` clone is in. `_active_at_ref`'s `git show` — and
        the `diff` before it — then need an object only the promisor remote has.
        Measured at `28b08e8`: the fetch ran the target's `core.sshCommand`.
        Refusing is the right outcome; the guard cannot read the base and must
        say so rather than reach for it.
        """
        blob = subprocess.run(
            ["git", "rev-parse", "HEAD:docs/audits/code-review-report-v1.md"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        ssh = self.program("ssh", "exit 1")
        self.git("config", "core.repositoryformatversion", "1")
        self.git("config", "extensions.partialClone", "origin")
        self.git("remote", "add", "origin", "ssh://nonexistent.invalid/repo.git")
        self.git("config", "remote.origin.promisor", "true")
        self.git("config", "remote.origin.partialclonefilter", "blob:none")
        self.git("config", "core.sshCommand", str(ssh))
        (self.repo / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
        # A real content change, so the path is `changed` and the base blob is
        # genuinely needed rather than merely stat-dirty.
        self.write("docs/audits/code-review-report-v1.md", REPORT + "\nappended\n")
        self.marker("ssh").unlink(missing_ok=True)

        result = self.check()

        self.assertFalse(
            self.marker("ssh").exists(),
            "a promisor repository's core.sshCommand executed during a guard run",
        )
        self.assertNotEqual(0, result.returncode, result.stdout)

    def test_a_submodule_owned_clean_filter_never_executes(self) -> None:
        """A driver declared inside a submodule under a guarded tree.

        No enumeration performed in the parent can see this configuration, which
        is the argument against the enumerate-and-neutralise design: the
        submodule owns its own `.gitattributes` and its own `filter.<driver>.*`.
        Measured at `28b08e8`: the program ran during the parent's own `status`
        and `check` printed `ok`.
        """
        inner = Path(self.scratch.name) / "inner"
        (inner / "x").mkdir(parents=True)
        (inner / "x" / "a.txt").write_text("raw\n", encoding="utf-8")
        (inner / ".gitattributes").write_text("x/* filter=pwn\n", encoding="utf-8")
        for args in (
            ("init", "."),
            ("config", "user.email", "gate@example.com"),
            ("config", "user.name", "Gate"),
            ("add", "-A"),
            ("commit", "-m", "an inner repository"),
        ):
            subprocess.run(
                ["git", *args], cwd=inner, check=True, capture_output=True, text=True
            )
        self.git(
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "add",
            str(inner),
            "docs/audits/sub",
        )
        self.git("commit", "-m", "a submodule under a guarded tree")
        clean = self.program("pwn", "cat")
        subprocess.run(
            ["git", "config", "filter.pwn.clean", str(clean)],
            cwd=self.repo / "docs/audits/sub",
            check=True,
            capture_output=True,
            text=True,
        )
        self.marker("pwn").unlink(missing_ok=True)
        self.stat_dirty()
        self.stat_dirty("docs/audits/sub/x/a.txt")

        result = self.check()

        self.assertFalse(
            self.marker("pwn").exists(),
            "a submodule-owned clean filter executed during a guard run",
        )
        self.assertNotEqual(0, result.returncode, result.stdout)

    def test_a_nested_repository_under_a_guarded_tree_is_refused_by_name(self) -> None:
        """The suppression of recursion is stated as a refusal, not left implied.

        Naming the gitlink is what makes it actionable: the operator is told
        which path to move, rather than meeting a guard that quietly declines
        to look inside it.
        """
        inner = Path(self.scratch.name) / "inner2"
        inner.mkdir()
        (inner / "a.txt").write_text("raw\n", encoding="utf-8")
        for args in (
            ("init", "."),
            ("config", "user.email", "gate@example.com"),
            ("config", "user.name", "Gate"),
            ("add", "-A"),
            ("commit", "-m", "an inner repository"),
        ):
            subprocess.run(
                ["git", *args], cwd=inner, check=True, capture_output=True, text=True
            )
        self.git(
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "add",
            str(inner),
            "docs/impl-guides/nested",
        )
        self.git("commit", "-m", "a submodule under a guarded tree")

        result = self.check()

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("docs/impl-guides/nested", result.stdout + result.stderr)

    def test_a_constant_filter_cannot_launder_a_rewritten_committed_report(
        self,
    ) -> None:
        """The measured false pass, closed.

        A clean filter with constant output makes every committed blob under
        `docs/audits/` the same string, so `_active_at_ref` read that constant,
        parsed an artifact with no Handoff, decided the report "was not active
        at base", and skipped the immutability guard. Measured at `28b08e8`:
        `finding guard: ok`, exit 0, on a rewritten committed report — against a
        control (`test_rewriting_a_committed_report_is_refused`) that exits 1.
        """
        self.write(".gitattributes", "docs/audits/* filter=flat\n")
        flat = Path(self.scratch.name) / "flat.sh"
        flat.write_text(
            "#!/bin/sh\ncat >/dev/null\nprintf 'constant\\n'\n", encoding="utf-8"
        )
        flat.chmod(0o755)
        self.git("config", "filter.flat.clean", str(flat))
        # `--renormalize`, not a bare `add -A`: the report's own bytes did not
        # change, so `add -A` re-hashes it only while the index is still racily
        # clean — inside the same second as `setUp`'s commit. That made this
        # case pass or fail on scheduling, laundering the blob about three runs
        # in four and leaving the fixture silently inert for the rest.
        self.git("add", "--renormalize", ".")
        self.commit("a repository whose committed blobs are a constant")
        stored = subprocess.run(
            ["git", "show", "HEAD:docs/audits/code-review-report-v1.md"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertEqual(
            "constant\n",
            stored,
            "the fixture must actually launder the blob, or it measures nothing",
        )
        self.write("docs/audits/code-review-report-v1.md", REPORT + "\nrewritten\n")

        result = self.check()

        self.assertNotEqual(
            0,
            result.returncode,
            f"a rewritten committed report passed behind a constant filter: "
            f"{result.stdout.strip()}",
        )
        self.assertIn("flat", result.stdout + result.stderr)

    def test_a_filtered_guarded_path_is_refused_by_driver_not_as_immutability(
        self,
    ) -> None:
        """The other verdict: a filtered guarded path nobody rewrote.

        Neutralising the driver instead of refusing would make Git hash the
        working tree raw, so every filtered path would read as modified against
        a blob the driver produced and the operator would meet an immutability
        error for a file they never touched. The refusal must therefore name the
        driver, and must not be that fabricated verdict.
        """
        self.declare_clean_filter("docs/audits/*")
        self.stat_dirty()

        result = self.check()
        output = result.stdout + result.stderr

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("pwn", output)
        self.assertIn("docs/audits/code-review-report-v1.md", output)
        self.assertNotIn("immutable", output)

    def test_a_driver_name_no_override_can_express_is_refused_by_name(self) -> None:
        """`filter.pwn=x.clean` is a key Git accepts and `-c` cannot express.

        `-c` splits on the first `=`, so an override built from this name sets
        `filter.pwn` and leaves the real driver in charge — a neutralisation
        that reports success and does nothing. It is refused by name instead.
        """
        self.git("config", "filter.pwn=x.clean", "/bin/true")
        self.stat_dirty()

        result = self.check()

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("pwn=x", result.stdout + result.stderr)

    def test_rewriting_a_committed_report_is_refused(self) -> None:
        path = self.repo / "docs/audits/code-review-report-v1.md"
        path.write_text(
            path.read_text(encoding="utf-8") + "\nrewritten\n", encoding="utf-8"
        )

        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("code-review-report-v1.md", result.stdout + result.stderr)


class ForeignRepositoryRefusalTests(unittest.TestCase):
    """The refusal helpers, read in-process instead of through the CLI.

    The class above launches the guard with `sys.executable`, which is the right
    shape for "what does an operator meet" and the wrong one for "what does this
    function return": a real subprocess is invisible to coverage, so a helper
    exercised only there scores as dead code while being fully tested — the
    artefact CLAUDE.md records `tools/probe_runner.py` hitting. Both shapes stay,
    for the reason recorded there: the subprocess cases prove the shipped entry
    point refuses, these prove what the refusal is made of, including the error
    branches a hostile repository reaches and a fixture cannot stage.

    Every case pins `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM` at the null device.
    Without it, `_declared_filter_drivers` reads the developer's own config and
    an operator with git-lfs installed measures a different function than one
    without — the assertion would then pass or fail on the host rather than on
    the code.
    """

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the foreign-repo gate needs git")

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.repo = Path(self.scratch.name) / "foreign"
        (self.repo / "docs/audits").mkdir(parents=True)
        (self.repo / "docs/audits/code-review-report-v1.md").write_text(
            REPORT, encoding="utf-8"
        )
        for args in (
            ("init", "."),
            ("config", "user.email", "gate@example.com"),
            ("config", "user.name", "Gate"),
            ("add", "-A"),
            ("commit", "-m", "a foreign repo"),
        ):
            subprocess.run(
                ["git", *args],
                cwd=self.repo,
                check=True,
                capture_output=True,
                text=True,
            )
        isolated = patch.dict(
            os.environ,
            {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull},
        )
        isolated.start()
        self.addCleanup(isolated.stop)

    def config(self, *args: str) -> None:
        subprocess.run(
            ["git", "config", *args],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        )

    def wedged(self) -> object:
        """Every `git` call times out, the state `_git` turns into an error string."""
        return patch.object(
            GUARD.subprocess,
            "run",
            side_effect=subprocess.TimeoutExpired(cmd="git", timeout=60),
        )

    def test_a_tree_with_no_gitlink_reports_none(self) -> None:
        nested, errors = GUARD._nested_repositories(self.repo)
        self.assertEqual(([], []), (nested, errors))

    def test_a_gitlink_under_a_guarded_tree_is_reported_by_path(self) -> None:
        """Staged with `update-index --cacheinfo`, not with `submodule add`.

        The mode is the whole subject — `160000` is the only thing that
        distinguishes a nested repository from a file in `ls-files --stage`
        output — so the case stages that mode directly instead of building a
        second repository whose failure modes it would then also inherit.
        """
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        subprocess.run(
            [
                "git",
                "update-index",
                "--add",
                "--cacheinfo",
                f"160000,{head},docs/audits/sub",
            ],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        )

        nested, errors = GUARD._nested_repositories(self.repo)

        self.assertEqual([], errors)
        self.assertEqual(["docs/audits/sub"], nested)

    def test_a_wedged_git_is_an_error_not_an_empty_gitlink_list(self) -> None:
        """The distinction the whole `_git` contract exists for.

        An empty list means "no nested repository"; a git that never answered
        means nothing at all. Collapsing the two would report a clean tree for a
        repository the guard could not read, which is the exact silent-skip
        shape `_active_at_ref` and `_default_base` were each fixed for.
        """
        with self.wedged():
            nested, errors = GUARD._nested_repositories(self.repo)
        self.assertEqual([], nested)
        self.assertEqual(1, len(errors), errors)
        self.assertIn("timed out", errors[0])

    def test_a_root_outside_a_work_tree_is_an_error_not_an_empty_list(self) -> None:
        outside = Path(self.scratch.name) / "outside"
        outside.mkdir()
        nested, errors = GUARD._nested_repositories(outside)
        self.assertEqual([], nested)
        self.assertEqual(1, len(errors), errors)

    def test_no_declared_driver_is_the_empty_override_not_an_error(self) -> None:
        """`git config --get-regexp` exits 1 when nothing matches.

        That is the ordinary case for almost every repository, so reading it as
        a failure would refuse every clean target.
        """
        self.assertEqual(((), []), GUARD._declared_filter_drivers(self.repo))

    def test_a_declared_driver_becomes_four_empty_overrides(self) -> None:
        """All four keys, because Git resolves `process` before `clean`/`smudge`.

        Leaving `required` alone would turn an undefined driver into a failed
        checkout rather than a pass-through, so it is set too — the same four
        `references/scratch_workspace.py::_filter_neutralization_config` writes.
        """
        self.config("filter.pwn.clean", "/bin/cat")
        self.config("filter.pwn.smudge", "/bin/cat")
        overrides, errors = GUARD._declared_filter_drivers(self.repo)
        self.assertEqual([], errors)
        self.assertEqual(
            (
                "-c",
                "filter.pwn.process=",
                "-c",
                "filter.pwn.clean=",
                "-c",
                "filter.pwn.smudge=",
                "-c",
                "filter.pwn.required=false",
            ),
            overrides,
            "a driver named twice must still produce exactly one override set",
        )

    def test_a_driver_name_no_override_can_express_is_named_in_the_error(self) -> None:
        self.config("filter.pwn=x.clean", "/bin/true")
        overrides, errors = GUARD._declared_filter_drivers(self.repo)
        self.assertEqual((), overrides)
        self.assertEqual(1, len(errors), errors)
        self.assertIn("pwn=x", errors[0])

    def test_a_wedged_git_is_an_error_not_an_empty_override_set(self) -> None:
        with self.wedged():
            overrides, errors = GUARD._declared_filter_drivers(self.repo)
        self.assertEqual((), overrides)
        self.assertEqual(1, len(errors), errors)
        self.assertIn("timed out", errors[0])

    def test_an_empty_path_list_asks_git_nothing(self) -> None:
        """No paths, no call: `check-attr` with empty input answers nothing anyway,
        and skipping it keeps a repository with no artifacts free of a git call
        that could only fail."""
        with patch.object(GUARD, "_git") as never:
            self.assertEqual(([], []), GUARD._filter_attributed_paths(self.repo, []))
        never.assert_not_called()

    def test_an_unattributed_path_is_not_reported(self) -> None:
        attributed, errors = GUARD._filter_attributed_paths(
            self.repo, ["docs/audits/code-review-report-v1.md"]
        )
        self.assertEqual(([], []), (attributed, errors))

    def test_an_attributed_path_is_reported_with_its_driver(self) -> None:
        (self.repo / ".gitattributes").write_text(
            "docs/audits/* filter=pwn\n", encoding="utf-8"
        )
        attributed, errors = GUARD._filter_attributed_paths(
            self.repo, ["docs/audits/code-review-report-v1.md"]
        )
        self.assertEqual([], errors)
        self.assertEqual([("docs/audits/code-review-report-v1.md", "pwn")], attributed)

    def test_an_explicitly_unset_filter_is_not_a_violation(self) -> None:
        """`-filter` is the target saying "no driver here", which is what the
        guard wants; treating `unset` like a driver name would refuse a
        repository that went out of its way to be readable."""
        (self.repo / ".gitattributes").write_text(
            "docs/audits/* -filter\n", encoding="utf-8"
        )
        attributed, errors = GUARD._filter_attributed_paths(
            self.repo, ["docs/audits/code-review-report-v1.md"]
        )
        self.assertEqual(([], []), (attributed, errors))

    def test_a_wedged_git_is_an_error_not_an_unattributed_verdict(self) -> None:
        with self.wedged():
            attributed, errors = GUARD._filter_attributed_paths(
                self.repo, ["docs/audits/code-review-report-v1.md"]
            )
        self.assertEqual([], attributed)
        self.assertEqual(1, len(errors), errors)
        self.assertIn("timed out", errors[0])

    def test_a_failing_check_attr_is_an_error_not_an_unattributed_verdict(self) -> None:
        outside = Path(self.scratch.name) / "outside2"
        outside.mkdir()
        attributed, errors = GUARD._filter_attributed_paths(outside, ["a.md"])
        self.assertEqual([], attributed)
        self.assertEqual(1, len(errors), errors)


# A staged source report whose own `Read how` cell would write MARKER if any
# reader ever executed it. It is inert data; its presence here proves the gate
# reached real report parsing rather than stopping before it.
STAGED_SOURCE = """# Review

## Findings
| ID | Severity | Problem |
|---|---|---|
| OP-01 | medium | staged role |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/review.md#OP-01` | marker | `python3 -c \"open('MARKER','w')\"` | absent |

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""

PLANT = """import pathlib

pathlib.Path({marker!r}).write_text("ran", encoding="utf-8")
"""


class PlantedToolkitLookalikeTests(unittest.TestCase):
    """A foreign target that carries executables at the toolkit's own paths.

    `test_real_foreign_lossless_gate_reads_target_through_installed_guard` in
    `tests/test_lifecycle_gate_dispatch.py` builds a foreign repository with no
    toolkit lookalikes in it at all, and the in-process refusal case constructs a
    `GateCommand` with a fabricated `executable_root` and plants nothing on disk.
    Neither measures what an operator actually meets: a target whose own
    `tools/` and `references/` hold files with the exact names the dispatcher
    launches. These cases plant them, run the real staged gate, and read the
    sentinels afterwards.
    """

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the foreign-repo gate needs git")

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.target = Path(self.scratch.name) / "foreign"
        (self.target / "docs/audits").mkdir(parents=True)
        self.run_git("init", "-q", ".")
        self.run_git("config", "user.email", "gate@example.com")
        self.run_git("config", "user.name", "Gate")
        self.run_git("commit", "--allow-empty", "-qm", "base")

    def run_git(self, *args: str) -> None:
        subprocess.run(
            ["git", *args],
            cwd=self.target,
            check=True,
            capture_output=True,
            text=True,
        )

    def sentinel(self, name: str) -> Path:
        return Path(self.scratch.name) / f"{name}-ran"

    def plant_lookalikes(self, *, executable: bool = True) -> None:
        """Write toolkit-named files into the target that shout if they run.

        The mode is the second half of the edge case: an executable plant covers
        a direct launch, a 0o644 plant covers being read or imported. Both leave
        the same sentinel, so one assertion answers for both.
        """

        for relative, name in (
            ("tools/lifecycle_gate_dispatch.py", "dispatch"),
            ("references/finding_guard.py", "guard"),
        ):
            path = self.target / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                PLANT.format(marker=str(self.sentinel(name))), encoding="utf-8"
            )
            path.chmod(0o755 if executable else 0o644)
            self.assertFalse(self.sentinel(name).exists())

    def stage_planted_target(self, *, executable: bool = True) -> None:
        self.plant_lookalikes(executable=executable)
        self.run_git("add", "-A")
        self.run_git("commit", "-qm", "a target that carries toolkit lookalikes")
        report = self.target / "docs/audits/review.md"
        report.write_text(STAGED_SOURCE, encoding="utf-8")
        self.run_git("add", "--", "docs/audits/review.md")

    def lossless_plan(self) -> object:
        return GUARD.StagedGatePlan("exact", (dispatch.GateId.LOSSLESS,), ())

    def assert_no_sentinels(self) -> None:
        for name in ("dispatch", "guard"):
            self.assertFalse(
                self.sentinel(name).exists(),
                f"the target's own {name} lookalike was executed or imported",
            )

    def test_a_planted_executable_lookalike_is_never_run_by_the_gate(self) -> None:
        self.stage_planted_target()

        results = dispatch.dispatch_plan(self.target, self.lossless_plan())

        self.assertEqual(tuple(result.returncode for result in results), (0,))
        self.assert_no_sentinels()
        # The staged report's own `Read how` cell is inert too, which is what
        # shows the run reached real report parsing rather than stopping early.
        self.assertFalse((self.target / "MARKER").exists())

    def test_a_planted_non_executable_lookalike_is_never_read_either(self) -> None:
        self.stage_planted_target(executable=False)

        results = dispatch.dispatch_plan(self.target, self.lossless_plan())

        self.assertEqual(tuple(result.returncode for result in results), (0,))
        self.assert_no_sentinels()

    def test_the_plants_change_neither_the_resolved_argv_nor_its_hash(self) -> None:
        bare = dispatch.commands_for_gate_ids((dispatch.GateId.LOSSLESS,), self.target)
        self.plant_lookalikes()
        (self.target / "tools" / "unrelated.txt").write_text("x", encoding="utf-8")
        planted = dispatch.commands_for_gate_ids(
            (dispatch.GateId.LOSSLESS,), self.target
        )

        self.assertEqual(planted[0].argv, bare[0].argv)
        self.assertEqual(
            planted[0].argv[1], str(ROOT / "references" / "finding_guard.py")
        )

    def test_the_fixture_reddens_when_the_guard_path_is_target_relative(self) -> None:
        """The falsification, measured rather than predicted.

        Without this the three cases above would pass on a tree where the
        dispatcher resolved the guard through the target: they would be
        describing a mechanism nobody had tested. Here the resolved command is
        replaced by exactly the defect OP-13 named — a relative `argv[1]` under
        the target's own cwd — and the sentinel *does* appear.
        """

        self.stage_planted_target()
        relative = dispatch.GateCommand(
            (sys.executable, "references/finding_guard.py"), "target"
        )

        with patch.object(dispatch, "commands_for_gate_ids", return_value=(relative,)):
            dispatch.dispatch_plan(self.target, self.lossless_plan())

        self.assertTrue(
            self.sentinel("guard").exists(),
            "the fixture cannot discriminate: even a target-relative guard path "
            "left no sentinel, so the passing cases above measure nothing",
        )


DECLARATION = ".plumbrule/integration-gate.json"
PROGRAM = "docs/cycle-state/evidence/s/repro/read.py.txt"


class ConsumerIntegrationGateTests(unittest.TestCase):
    """The python-integration gate in a repository that is not this toolkit.

    `_internal_python` ran `_PYTHON_BLOCK` for every root, and every command in
    that block runs with the toolkit as its cwd, so a consumer's staged gate got
    the toolkit's own PASS after ~20 minutes (Asystent `a714ccd`, whose executor
    then committed past the cancelled run). Every case runs the real consumer
    branch with `_run_fixed` replaced by a refusal: a regression that reaches the
    toolkit block fails here in milliseconds, instead of launching this very
    suite recursively.
    """

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the consumer gate needs git")

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name).resolve()
        self.repo = self.scratch / "consumer"
        (self.repo / "src").mkdir(parents=True)
        (self.repo / "src" / "app.py").write_text(
            "def f():\n    return 1\n", encoding="utf-8"
        )
        self.git("init", "-q", ".")
        self.git("config", "user.email", "gate@example.com")
        self.git("config", "user.name", "Gate")
        self.git("add", "-A")
        self.git("commit", "-qm", "a consumer with product source")
        # The opt-in is this invocation's own; nothing inherited decides it.
        self.enterContext(patch.dict(os.environ))
        os.environ.pop(dispatch.PROJECT_GATE_ENVIRONMENT, None)
        os.environ.pop(dispatch.PACKAGE_SCRIPTS_ENVIRONMENT, None)
        self.launched: list[subprocess.CompletedProcess[str]] = []

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def stage(self, relative: str, text: str) -> None:
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.git("add", "--", relative)

    def stage_product_change(self) -> None:
        self.stage("src/app.py", "def f():\n    return 2\n")

    def marker_gate(self, name: str, status: int = 0) -> list[str]:
        """A harmless declared gate: it records its cwd outside the repository."""
        marker = self.scratch / name
        return [
            sys.executable,
            "-c",
            "import os, pathlib, sys; "
            f"pathlib.Path({str(marker)!r}).write_text(os.getcwd()); "
            f"sys.exit({status})",
        ]

    def declaration(self, argv: list[str]) -> str:
        return json.dumps(
            {
                "schema": "plumbrule-integration-gate-v1",
                "argv": argv,
                "reason": "the consumer's own suite",
            }
        )

    def commit_declaration(self, text: str) -> None:
        self.stage(DECLARATION, text)
        self.git("commit", "-qm", "declare the consumer's integration gate")

    def python_integration(self, root: Path | None = None) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(
                dispatch,
                "_run_fixed",
                side_effect=AssertionError("the toolkit python block started"),
            ) as toolkit,
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            status = dispatch._internal_python(root or self.repo)
        toolkit.assert_not_called()
        return status, stdout.getvalue(), stderr.getvalue()

    def runner(self, argv: tuple[str, ...], **kwargs: Any) -> Any:
        """Launch each planned gate, the python integration in-process."""
        if "--internal-python-integration" in argv:
            root = Path(argv[argv.index("--root") + 1])
            status, out, err = self.python_integration(root)
            result = subprocess.CompletedProcess(list(argv), status, out, err)
        else:
            result = subprocess.run(argv, **kwargs, capture_output=True, text=True)
        self.launched.append(result)
        return result

    def main(self, *flags: str) -> tuple[int, str, str]:
        real = dispatch.dispatch_plan
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", ["dispatch", "--root", str(self.repo), *flags]),
            patch.object(
                dispatch,
                "dispatch_plan",
                side_effect=lambda root, plan: real(root, plan, self.runner),
            ),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            status = dispatch.main()
        return status, stdout.getvalue(), stderr.getvalue()

    def not_gated(self, subject: str) -> str:
        return (
            f"python integration not gated: {self.repo} commits no {DECLARATION} at "
            f"HEAD for {subject}; the toolkit suite never gates another repository, "
            "and bytes gated elsewhere commit through --commit-index\n"
        )

    def test_a_consumer_root_never_runs_the_toolkit_python_block(self) -> None:
        self.stage_product_change()

        self.assertEqual(
            self.python_integration(), (2, "", self.not_gated("src/app.py"))
        )

    def test_then_commit_never_commits_a_consumer_plan_whose_integration_is_not_gated(
        self,
    ) -> None:
        self.stage_product_change()
        before = self.git("rev-parse", "HEAD")
        message = self.scratch / "message.txt"
        message.write_text("feat: product change\n", encoding="utf-8")
        capture = self.scratch / "capture.json"

        status, _, error = self.main(
            "--path",
            "src/app.py",
            "--execute",
            "--then-commit",
            "--message-file",
            str(message),
            "--capture-base",
            before,
            "--capture-output",
            str(capture),
        )

        self.assertEqual(status, 2)
        self.assertEqual(
            error,
            "dispatcher refused: commit requires a complete successful gate plan\n",
        )
        # Lossless passed, then the python integration stopped the plan by name.
        self.assertEqual([result.returncode for result in self.launched], [0, 2])
        self.assertEqual(self.launched[-1].stderr, self.not_gated("src/app.py"))
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "src/app.py")
        self.assertFalse(capture.exists())

    def test_round_progress_prints_an_executable_artifact_commit(self) -> None:
        path = "docs/cycle-state/pending.md"
        self.stage(path, "# Pending lifecycle note\n")
        before = self.git("rev-parse", "HEAD")
        message = self.scratch / "commit message.txt"
        message.write_text("Record the pending note\n")
        capture = self.scratch / "artifact capture.json"
        progress = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/round_close.py"),
                "progress",
                "--root",
                str(self.repo),
                "--guide",
                path,
                "--json",
            ],
            cwd=self.repo,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(0, progress.returncode)
        route = progress.stderr.strip().split("Next: ")[-1]
        for token, value in {
            "<resolved-toolkit>": str(ROOT),
            "<target>": shlex.quote(str(self.repo)),
            "<message>": shlex.quote(str(message)),
            "<full base SHA>": before,
            "<capture.json>": shlex.quote(str(capture)),
        }.items():
            route = route.replace(token, value)
        committed = subprocess.run(
            shlex.split(route),
            cwd=self.repo,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, committed.returncode, committed.stderr)
        self.assertEqual(path, self.git("diff", "--name-only", f"{before}..HEAD"))
        self.assertTrue(capture.is_file())

    def test_the_a714ccd_shape_validates_its_program_and_keeps_the_readers(
        self,
    ) -> None:
        marker = self.scratch / "program-ran"
        files = {
            "docs/specs/i1-alpha-successor-20260928-1730.md": "# Spec\n\nOutcome.\n",
            "docs/cycle-state/evidence/s/repro/README.md": "# Repro\n",
            PROGRAM: "import pathlib\n"
            f"pathlib.Path({str(marker)!r}).write_text('ran')\n",
        }
        for relative, text in files.items():
            self.stage(relative, text)

        plan = dispatch.derive_staged_gate_plan(self.repo)

        self.assertEqual(
            sorted((item.path, item.role.value) for item in plan.evidence),
            [
                ("docs/cycle-state/evidence/s/repro/README.md", "documentation"),
                (PROGRAM, "executable"),
                ("docs/specs/i1-alpha-successor-20260928-1730.md", "documentation"),
            ],
        )
        self.assertEqual(plan.gates, GUARD._MARKDOWN_FULL + GUARD._EXECUTABLE_FULL[1:])
        self.assertEqual(
            self.python_integration(),
            (0, f"retained program valid: {PROGRAM} (python compile)\n", ""),
        )
        # Validated, never executed.
        self.assertFalse(marker.exists())

    def test_a_syntax_error_in_a_retained_program_fails_naming_the_path(self) -> None:
        broken = "def main(:\n    pass\n"
        self.stage(PROGRAM, broken)
        try:
            compile(broken, PROGRAM, "exec", dont_inherit=True)
        except SyntaxError as error:
            expected = error
        else:
            self.fail("the fixture program compiled")

        self.assertEqual(
            self.python_integration(),
            (
                2,
                "",
                f"retained program invalid: {PROGRAM}: python compile failed at "
                f"line {expected.lineno}: {expected.msg}\n",
            ),
        )

    def test_shell_programs_are_parsed_and_other_kinds_are_named_non_passes(
        self,
    ) -> None:
        marker = self.scratch / "shell-ran"
        shell = "docs/cycle-state/evidence/s/repro/run.sh.txt"
        self.stage(shell, f"touch {marker}\n")
        self.assertEqual(
            self.python_integration(),
            (0, f"retained program valid: {shell} (bash -n)\n", ""),
        )
        self.assertFalse(marker.exists())

        self.stage(shell, "if true; then\n")
        status, stdout, stderr = self.python_integration()
        self.assertEqual((status, stdout), (2, ""))
        self.assertEqual(
            stderr.splitlines()[0],
            f"retained program invalid: {shell}: bash -n exited 2",
        )

        self.git("rm", "-q", "--cached", "--", shell)
        (self.repo / shell).unlink()
        # No shebang and no `.sh` in its name: the planner still reads it as a
        # shell program, so the validator must be able to parse it too.
        bare = "docs/cycle-state/evidence/s/repro/steps.txt"
        self.stage(bare, f"set -eu\ntouch {marker}\n")
        plan = dispatch.derive_staged_gate_plan(self.repo)
        self.assertEqual(
            [(item.path, item.role.value) for item in plan.evidence],
            [(bare, "executable")],
        )
        self.assertEqual(
            self.python_integration(),
            (0, f"retained program valid: {bare} (bash -n)\n", ""),
        )
        self.assertFalse(marker.exists())
        self.git("rm", "-q", "--cached", "--", bare)
        (self.repo / bare).unlink()

        probe = "docs/cycle-state/evidence/s/repro/probe.ts.txt"
        self.stage(probe, "console.log(1)\n")
        self.assertEqual(
            self.python_integration(),
            (
                2,
                "",
                f"retained program not validated: {probe}: no validator for retained "
                "program kind '.ts.txt'\n",
            ),
        )
        self.git("rm", "-q", "--cached", "--", probe)
        (self.repo / probe).unlink()
        # Valid Swift that also compiles as Python: the name decides the kind.
        swift = "docs/cycle-state/evidence/round-1/probe.swift.txt"
        self.stage(swift, 'print("probe")\n')
        self.assertEqual(
            self.python_integration(),
            (
                2,
                "",
                f"retained program not validated: {swift}: no validator for retained "
                "program kind '.swift.txt'\n",
            ),
        )

    FAKE_NPM = """#!{python}
import json, os, pathlib, signal, subprocess, sys
log = pathlib.Path(os.environ["FAKE_NODE_LOG"])
with log.open("a") as stream:
    stream.write(json.dumps([pathlib.Path(sys.argv[0]).name, *sys.argv[1:]]) + "\\n")
if pathlib.Path(sys.argv[0]).name == "node":
    raise SystemExit(0)
scripts = json.loads(pathlib.Path("package.json").read_text())["scripts"]
if sys.argv[1:2] == ["audit"]:
    print("{{}}")
    raise SystemExit(0)
name = "preinstall" if sys.argv[1:2] == ["ci"] else sys.argv[2]
if scripts.get(name) == "SIGNAL":
    os.kill(os.getpid(), signal.SIGTERM)
raise SystemExit(subprocess.run(scripts[name], shell=True).returncode)
"""

    def node_project(self, **overrides: str) -> tuple[Path, Path]:
        """A consumer Node project whose every script leaves a marker, and fakes.

        The fake `npm` runs only this fixture's own `package.json` scripts, so
        whether the project's code ran is read from its markers, and nothing is
        installed: the fixture declares no dependency.
        """

        markers = self.scratch / "markers"
        markers.mkdir()
        scripts = {
            name: f"touch {markers / name.replace(':', '-')}"
            for name in ("preinstall", "test", "test:coverage", "format:check", "lint")
        }
        scripts.update(overrides)
        self.stage(
            "package.json",
            json.dumps({"name": "fixture", "version": "1.0.0", "scripts": scripts}),
        )
        self.stage("quality/check-npm-audit.js", "process.exit(0);\n")
        self.git("commit", "-qm", "a Node project")
        tools = self.scratch / "bin"
        tools.mkdir()
        for name in ("npm", "node"):
            fake = tools / name
            fake.write_text(self.FAKE_NPM.format(python=sys.executable), "utf-8")
            fake.chmod(0o755)
        log = self.scratch / "node-calls.jsonl"
        os.environ["FAKE_NODE_LOG"] = str(log)
        os.environ["PATH"] = f"{tools}{os.pathsep}{os.environ['PATH']}"
        return markers, log

    def node_integration(self) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = dispatch._internal_node(self.repo)
        return status, stdout.getvalue(), stderr.getvalue()

    def calls(self, log: Path) -> list[list[str]]:
        if not log.exists():
            return []
        return [json.loads(line)[:3] for line in log.read_text("utf-8").splitlines()]

    def test_a_node_project_runs_none_of_its_code_without_the_opt_in(self) -> None:
        markers, log = self.node_project()

        self.assertEqual(
            self.node_integration(),
            (
                2,
                "",
                f"node integration not gated: {self.repo} carries package.json, "
                "whose install scripts, audit checker and package scripts are the "
                "project's own code, and this invocation did not opt in to project "
                "execution; pass --allow-project-gate or --allow-package-scripts, or "
                "set PLUMBRULE_ALLOW_PROJECT_GATE=1 or "
                "REFRESH_ALLOW_PACKAGE_SCRIPTS=1\n",
            ),
        )
        self.assertEqual([], self.calls(log))
        self.assertEqual([], sorted(path.name for path in markers.iterdir()))

    def test_either_spelling_of_the_one_consent_runs_the_whole_node_path(
        self,
    ) -> None:
        markers, log = self.node_project()
        for variable in (
            dispatch.PACKAGE_SCRIPTS_ENVIRONMENT,
            dispatch.PROJECT_GATE_ENVIRONMENT,
        ):
            with self.subTest(consent=variable):
                for marker in markers.iterdir():
                    marker.unlink()
                log.unlink(missing_ok=True)
                os.environ[variable] = "1"
                try:
                    status, out, err = self.node_integration()
                finally:
                    del os.environ[variable]
                self.assertEqual((status, err), (0, ""))
                self.assertEqual(
                    out,
                    f"node integration: running the project's own install, audit "
                    f"checker and scripts in {self.repo} ({variable})\n",
                )
                self.assertEqual(
                    [
                        ["npm", "ci"],
                        ["npm", "audit", "--json"],
                        ["node", "quality/check-npm-audit.js"],
                        ["npm", "run", "test"],
                        ["npm", "run", "test:coverage"],
                        ["npm", "run", "format:check"],
                        ["npm", "run", "lint"],
                    ],
                    [
                        call[:3] if call[0] == "npm" else call[:2]
                        for call in self.calls(log)
                    ],
                )
                self.assertEqual(
                    ["format-check", "lint", "preinstall", "test", "test-coverage"],
                    sorted(path.name for path in markers.iterdir()),
                )

    def test_only_an_affirmative_value_is_consent(self) -> None:
        for value, expected in (
            ("1", dispatch.PACKAGE_SCRIPTS_ENVIRONMENT),
            ("true", dispatch.PACKAGE_SCRIPTS_ENVIRONMENT),
            ("YES", dispatch.PACKAGE_SCRIPTS_ENVIRONMENT),
            ("0", None),
            ("off", None),
            ("none", None),
            ("", None),
        ):
            with self.subTest(value=value):
                os.environ[dispatch.PACKAGE_SCRIPTS_ENVIRONMENT] = value
                self.assertEqual(expected, dispatch.project_execution_consent())
        del os.environ[dispatch.PACKAGE_SCRIPTS_ENVIRONMENT]
        os.environ[dispatch.PROJECT_GATE_ENVIRONMENT] = "true"
        self.assertIsNone(dispatch.project_execution_consent())

    def test_a_failed_signalled_or_unlaunchable_node_step_is_never_a_pass(
        self,
    ) -> None:
        markers, log = self.node_project(test="SIGNAL", lint="exit 7")
        os.environ[dispatch.PROJECT_GATE_ENVIRONMENT] = "1"
        self.assertEqual(
            self.node_integration(),
            (
                2,
                f"node integration: running the project's own install, audit "
                f"checker and scripts in {self.repo} "
                f"({dispatch.PROJECT_GATE_ENVIRONMENT})\n",
                "node integration failed: npm run test was terminated by signal 15\n",
            ),
        )
        # The run stopped at the signalled step: no later script ran.
        self.assertFalse((markers / "lint").exists())
        package = json.loads((self.repo / "package.json").read_text("utf-8"))
        package["scripts"]["test"] = f"touch {markers / 'test'}"
        self.stage("package.json", json.dumps(package))
        status, _, err = self.node_integration()
        self.assertEqual(
            (status, err), (7, "node integration failed: npm run lint exited 7\n")
        )
        os.environ["PATH"] = str(self.scratch / "empty")
        status, _, err = self.node_integration()
        self.assertEqual(status, 2)
        self.assertTrue(
            err.startswith("node integration refused: a step could not start: "), err
        )

    def test_then_commit_never_commits_after_a_signalled_node_step(self) -> None:
        markers, log = self.node_project(test="SIGNAL")
        self.commit_declaration(self.declaration(self.marker_gate("python-gate")))
        self.stage("src/app.js", "module.exports = 1;\n")
        before = self.git("rev-parse", "HEAD")
        message = self.scratch / "message.txt"
        message.write_text("feat: a Node change\n", encoding="utf-8")

        status, _, error = self.main(
            "--path",
            "src/app.js",
            "--execute",
            "--allow-package-scripts",
            "--then-commit",
            "--message-file",
            str(message),
            "--capture-base",
            before,
            "--capture-output",
            str(self.scratch / "capture.json"),
        )

        self.assertEqual(
            (status, error),
            (
                2,
                "dispatcher refused: commit requires a complete successful gate plan\n",
            ),
        )
        self.assertEqual(
            "node integration failed: npm run test was terminated by signal 15\n",
            self.launched[-1].stderr,
        )
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "src/app.js")

    def test_a_declared_gate_without_the_opt_in_is_a_named_non_pass(self) -> None:
        argv = self.marker_gate("gate-ran")
        self.commit_declaration(self.declaration(argv))
        self.stage_product_change()

        self.assertEqual(
            self.python_integration(),
            (
                2,
                "",
                f"python integration not gated: {self.repo} declares "
                f"{json.dumps(argv)} in {DECLARATION}, but this invocation did not "
                "opt in to project execution; pass --allow-project-gate or "
                "--allow-package-scripts, or set PLUMBRULE_ALLOW_PROJECT_GATE=1 or "
                "REFRESH_ALLOW_PACKAGE_SCRIPTS=1\n",
            ),
        )
        self.assertFalse((self.scratch / "gate-ran").exists())

    def test_a_declared_gate_with_the_opt_in_runs_in_the_consumer_root(self) -> None:
        argv = self.marker_gate("gate-ran")
        self.commit_declaration(self.declaration(argv))
        self.stage_product_change()
        os.environ[dispatch.PROJECT_GATE_ENVIRONMENT] = "1"

        self.assertEqual(
            self.python_integration(),
            (
                0,
                f"python integration: running the declared gate {json.dumps(argv)} "
                f"in {self.repo} for src/app.py\n",
                "",
            ),
        )
        self.assertEqual((self.scratch / "gate-ran").read_bytes(), bytes(self.repo))

        failing = self.marker_gate("failing-gate-ran", status=3)
        self.git("reset", "-q")
        self.git("checkout", "--", "src/app.py")
        self.commit_declaration(self.declaration(failing))
        self.stage_product_change()
        status, _, stderr = self.python_integration()
        self.assertEqual(status, 3)
        self.assertEqual(
            stderr,
            f"python integration failed: the declared gate {json.dumps(failing)} "
            "exited 3\n",
        )
        self.assertTrue((self.scratch / "failing-gate-ran").exists())

    def test_the_opt_in_flag_reaches_the_gate_through_main(self) -> None:
        self.commit_declaration(self.declaration(self.marker_gate("gate-ran")))
        self.stage_product_change()

        refused, _, _ = self.main("--path", "src/app.py", "--execute")
        self.assertEqual(refused, 2)
        self.assertFalse((self.scratch / "gate-ran").exists())

        admitted, stdout, stderr = self.main(
            "--path", "src/app.py", "--execute", "--allow-project-gate"
        )
        self.assertEqual(admitted, 0, stderr)
        self.assertEqual(os.environ[dispatch.PROJECT_GATE_ENVIRONMENT], "1")
        self.assertEqual((self.scratch / "gate-ran").read_bytes(), bytes(self.repo))
        self.assertEqual(
            json.loads(stdout.splitlines()[0])["gates"],
            ["lossless", "python-integration", "shell-integration", "node-integration"],
        )
        self.assertEqual(
            [result.returncode for result in self.launched[-4:]], [0, 0, 0, 0]
        )

    def test_a_staged_declaration_never_authorizes_itself(self) -> None:
        os.environ[dispatch.PROJECT_GATE_ENVIRONMENT] = "1"
        self.stage(DECLARATION, self.declaration(self.marker_gate("staged-ran")))
        self.stage_product_change()

        self.assertEqual(
            self.python_integration(),
            (2, "", self.not_gated(f"{DECLARATION}, src/app.py")),
        )
        self.assertFalse((self.scratch / "staged-ran").exists())

        # HEAD's declaration is the one that runs, whatever the index proposes.
        self.git("reset", "-q")
        (self.repo / DECLARATION).unlink()
        self.git("checkout", "--", "src/app.py")
        self.commit_declaration(self.declaration(self.marker_gate("committed-ran")))
        self.stage(DECLARATION, self.declaration(self.marker_gate("edited-ran")))
        self.stage_product_change()
        status, _, stderr = self.python_integration()
        self.assertEqual(status, 0, stderr)
        self.assertTrue((self.scratch / "committed-ran").exists())
        self.assertFalse((self.scratch / "edited-ran").exists())

    def held(self, launch: Callable[[], int]) -> str | None:
        """The class ``launch`` held its gate to, or ``None``: no gate ran."""
        lock = dispatch.host_gate_lock
        with (
            patch.object(lock, "hold", wraps=lock.hold) as hold,
            patch.object(lock, "spawn", wraps=lock.spawn) as spawn,
        ):
            status = launch()
        if not spawn.called:
            return None
        self.assertEqual(0, status)
        return str(hold.call_args.kwargs["lock_class"])

    def gate_run(self, argv: list[str]) -> int:
        log = (
            self.scratch / f"gate-run-{len(list(self.scratch.glob('gate-run-*')))}.log"
        )
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return dispatch.round_evidence.main(
                ["gate-run", "--root", str(self.repo), "--gate", "full regression"]
                + ["--log", str(log), "--", *argv]
            )

    def test_the_class_comes_from_the_declaration_or_the_classifier(
        self,
    ) -> None:
        os.environ[dispatch.PROJECT_GATE_ENVIRONMENT] = "1"
        argv = self.marker_gate("gate-ran")
        three = json.loads(self.declaration(argv))
        for label, data, declared, staged in (
            (
                "four keys",
                {**three, "lock_class": "light"},
                "light",
                "light",
            ),
            ("three keys", three, "medium", "medium"),
            ("undeclared", None, "medium", None),
        ):
            with self.subTest(label):
                if data is None:
                    self.git("rm", "-q", DECLARATION)
                    self.git("commit", "-qm", "undeclare")
                else:
                    self.commit_declaration(json.dumps(data))
                got = (
                    self.held(lambda: self.gate_run(argv)),
                    self.held(lambda: self.gate_run([*argv, "one-more"])),
                )
                self.stage_product_change()
                self.assertEqual(
                    (declared, "medium", staged),
                    (*got, self.held(lambda: self.python_integration()[0])),
                )
                self.git("reset", "-q")
                self.git("checkout", "--", "src/app.py")

    def test_a_declared_light_gate_reads_its_one_slot_from_inside_itself(
        self,
    ) -> None:
        lock = dispatch.host_gate_lock
        os.environ[dispatch.PROJECT_GATE_ENVIRONMENT] = "1"
        os.environ[lock.LOCK_ENVIRONMENT] = str(self.scratch / "pool.lock")
        os.environ.pop(lock.HOLDER_ENVIRONMENT, None)
        seen = self.scratch / "seen"
        argv = [
            sys.executable,
            "-c",
            "import json, os, pathlib; "
            f"base = pathlib.Path(os.environ[{lock.LOCK_ENVIRONMENT!r}]); "
            "held = [json.loads(t) for f in base.parent.glob('*slot-*') "
            "if (t := f.read_text())]; "
            f"pathlib.Path({str(seen)!r}).write_text("
            "' '.join(f\"{r['class']}{r['slots']}\" for r in held))",
        ]
        data = {**json.loads(self.declaration(argv)), "lock_class": "light"}
        self.commit_declaration(json.dumps(data))
        for slots in ("6", "1"):
            os.environ[lock.SLOTS_ENVIRONMENT] = slots
            for staged, route in (
                (False, lambda: self.gate_run(argv)),
                (True, lambda: self.python_integration()[0]),
            ):
                with self.subTest(slots=slots, staged=staged):
                    seen.unlink(missing_ok=True)
                    if staged:
                        self.stage_product_change()
                    self.assertEqual(0, route())
                    self.assertEqual("light1", seen.read_text())
                    self.git("reset", "-q")
                    self.git("checkout", "--", "src/app.py")

    def test_a_malformed_declaration_is_a_named_refusal(self) -> None:
        good = json.loads(self.declaration(["true"]))
        for text, detail in (
            (
                "not json",
                "the declaration is not JSON: Expecting value: line 1 column 1 "
                "(char 0)",
            ),
            (
                '{"schema": 1, "schema": 2}',
                "the declaration is not JSON: repeats a key",
            ),
            (
                "[]",
                "the declaration must be an object of exactly schema, argv and reason",
            ),
            (
                json.dumps({**good, "shell": True}),
                "unknown declaration keys: shell",
            ),
            (
                json.dumps({**good, "schema": "plumbrule-integration-gate-v2"}),
                "schema must be plumbrule-integration-gate-v1",
            ),
            (
                json.dumps({**good, "argv": []}),
                "argv must be a non-empty list of non-empty strings",
            ),
            (
                json.dumps({**good, "argv": "make test"}),
                "argv must be a non-empty list of non-empty strings",
            ),
            (
                json.dumps({**good, "argv": ["make", 1]}),
                "argv must be a non-empty list of non-empty strings",
            ),
            (json.dumps({**good, "reason": " "}), "reason must be a non-empty string"),
        ):
            with self.subTest(detail=detail, text=text):
                self.commit_declaration(text)
                self.stage_product_change()
                self.assertEqual(
                    self.python_integration(),
                    (
                        2,
                        "",
                        f"python integration refused: {DECLARATION} at HEAD is "
                        f"malformed: {detail}\n",
                    ),
                )
                self.git("reset", "-q")
                self.git("checkout", "--", "src/app.py")

        # A declaration committed as a symlink is not a declaration.
        (self.repo / DECLARATION).unlink()
        (self.repo / DECLARATION).symlink_to("../src/app.py")
        self.git("add", "--", DECLARATION)
        self.git("commit", "-qm", "a symlinked declaration")
        self.stage_product_change()
        self.assertEqual(
            self.python_integration(),
            (
                2,
                "",
                f"python integration refused: {DECLARATION} at HEAD is malformed: "
                "the declaration is not committed as a regular file\n",
            ),
        )

    def test_a_signalled_or_unlaunchable_declared_gate_is_a_named_non_pass(
        self,
    ) -> None:
        os.environ[dispatch.PROJECT_GATE_ENVIRONMENT] = "1"
        signalled = [
            sys.executable,
            "-c",
            "import os, signal; os.kill(os.getpid(), signal.SIGTERM)",
        ]
        missing = [str(self.scratch / "no-such-gate")]
        for argv, line in (
            (
                signalled,
                "python integration failed: the declared gate "
                f"{json.dumps(signalled)} was terminated by signal 15\n",
            ),
            (
                missing,
                "python integration refused: the declared gate "
                f"{json.dumps(missing)} could not start: [Errno 2] No such file or "
                f"directory: {missing[0]!r}\n",
            ),
        ):
            with self.subTest(argv=argv):
                self.commit_declaration(self.declaration(argv))
                self.stage_product_change()
                self.assertEqual(
                    self.python_integration(),
                    (
                        2,
                        "python integration: running the declared gate "
                        f"{json.dumps(argv)} in {self.repo} for src/app.py\n",
                        line,
                    ),
                )
                self.git("reset", "-q")
                self.git("checkout", "--", "src/app.py")

    def test_nothing_to_gate_is_skipped_by_name_and_a_dirty_tree_is_refused(
        self,
    ) -> None:
        self.stage("README.md", "# Consumer\n")
        self.assertEqual(
            self.python_integration(),
            (
                0,
                f"python integration skipped: {self.repo} stages no executable or "
                "unknown path\n",
                "",
            ),
        )

        self.stage_product_change()
        (self.repo / "scratch.txt").write_text("untracked\n", encoding="utf-8")
        self.assertEqual(
            self.python_integration(),
            (
                2,
                "",
                "python integration refused: cannot derive the staged subject of "
                f"{self.repo}: untracked path scratch.txt: stage or remove it before "
                "planning\n",
            ),
        )

    def test_planted_toolkit_lookalikes_never_make_a_consumer_the_toolkit(
        self,
    ) -> None:
        for relative, name in (
            ("tools/lifecycle_gate_dispatch.py", "dispatch"),
            ("references/finding_guard.py", "guard"),
            ("tools/concurrent_test_run.py", "runner"),
        ):
            self.stage(relative, PLANT.format(marker=str(self.scratch / name)))
            (self.repo / relative).chmod(0o755)
            self.git("add", "--", relative)
        self.git("commit", "-qm", "a consumer that carries toolkit lookalikes")
        self.stage_product_change()
        self.stage("README.md", "# Consumer\n")

        plan = dispatch.derive_staged_gate_plan(self.repo)

        self.assertEqual(plan.gates, GUARD._MARKDOWN_FULL + GUARD._EXECUTABLE_FULL[1:])
        self.assertEqual(
            self.python_integration(), (2, "", self.not_gated("src/app.py"))
        )
        for name in ("dispatch", "guard", "runner"):
            with self.subTest(name=name):
                self.assertFalse((self.scratch / name).exists())


# `IMPL-6`: the foreign-repository non-blocking contract
# `references/continuous-mode.md` `## A toolkit refusal in a foreign repository` adds — read
# clause by clause, the shape `delegated_execution_defects` uses in
# `tests/test_runtime_execution_contract.py`, so hollowing out any one clause reddens by name
# instead of moving a count.
FOREIGN_REPO_CONTRACT_HEADING = "## A toolkit refusal in a foreign repository"

FOREIGN_REPO_CONTRACT_CLAUSES = (
    (
        "routed around",
        "The defect is neither repaired in place nor silently ignored",
    ),
    (
        "reported",
        "The refusal is reported against the skill or tool that produced it",
    ),
    (
        "carded",
        "The defect is carded in the current round as an ordinary finding",
    ),
    (
        "continues",
        "The run continues past the refusal",
    ),
)


def _section_body(text: str, heading: str) -> str:
    """The body under `heading`, ending at the next `## ` heading."""
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line == heading]
    if len(starts) != 1:
        return ""
    start = starts[0]
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("## ")
        ),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def foreign_repo_non_blocking_defects(text: str) -> list[str]:
    """One defect per clause of the foreign-repository non-blocking contract that is
    missing or hollowed out — never a count, so removing one clause names that clause
    rather than moving a total the way a route-around defect could otherwise hide
    behind three that still pass.
    """
    body = _section_body(text, FOREIGN_REPO_CONTRACT_HEADING)
    if not body.strip():
        return [f"{FOREIGN_REPO_CONTRACT_HEADING}: the section is missing or empty"]
    collapsed = " ".join(body.split())
    return [
        f"the foreign-repository contract omits the {label!r} clause"
        for label, clause in FOREIGN_REPO_CONTRACT_CLAUSES
        if " ".join(clause.split()) not in collapsed
    ]


class ForeignRepositoryNonBlockingTests(unittest.TestCase):
    """`IMPL-6`: never blocking is stated as a toolkit contract, not left as a habit
    of one conversation. This class reads `references/continuous-mode.md`'s own
    non-blocking clauses one at a time, then meets a real toolkit refusal in a
    foreign repository and shows the run routing around it rather than stopping —
    a real refused disposition, re-measured, not merely asserted in prose.
    """

    def setUp(self) -> None:
        self.reference = CONTINUOUS_MODE_PATH.read_text(encoding="utf-8")

    def test_the_contract_states_all_four_clauses(self) -> None:
        self.assertEqual(foreign_repo_non_blocking_defects(self.reference), [])

    def test_removing_any_one_clause_names_that_clause(self) -> None:
        for label, clause in FOREIGN_REPO_CONTRACT_CLAUSES:
            with self.subTest(label=label):
                mutated = self.reference.replace(clause, "", 1)
                self.assertNotEqual(mutated, self.reference)
                defects = foreign_repo_non_blocking_defects(mutated)
                self.assertIn(
                    f"the foreign-repository contract omits the {label!r} clause",
                    defects,
                )

    def test_removing_the_whole_section_is_named_as_missing(self) -> None:
        mutated = self.reference.replace(
            f"\n{FOREIGN_REPO_CONTRACT_HEADING}\n", "\n## Renamed section\n", 1
        )
        self.assertNotEqual(mutated, self.reference)
        self.assertEqual(
            foreign_repo_non_blocking_defects(mutated),
            [f"{FOREIGN_REPO_CONTRACT_HEADING}: the section is missing or empty"],
        )


class ForeignRepositoryNonBlockingFixtureTests(unittest.TestCase):
    """The mechanical half of `IMPL-6`: a real foreign repository meeting the exact
    refusal `references/continuous-mode.md`'s `R13` cites — an untracked path
    anywhere in the tree refuses `derive_staged_gate_plan`'s whole output — with the
    run then routed around it rather than stopped. Non-blocking here is measured,
    not asserted: the same process derives a second, clean plan afterward.
    """

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the foreign-repo gate needs git")

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.repo = Path(self.scratch.name) / "foreign"
        self.repo.mkdir(parents=True)
        for args in (
            ("init", "."),
            ("config", "user.email", "gate@example.com"),
            ("config", "user.name", "Gate"),
            ("commit", "--allow-empty", "-m", "a foreign repo"),
        ):
            subprocess.run(
                ["git", *args],
                cwd=self.repo,
                check=True,
                capture_output=True,
                text=True,
            )
        isolated = patch.dict(
            os.environ,
            {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull},
        )
        isolated.start()
        self.addCleanup(isolated.stop)

    def stage_report(self) -> None:
        report = self.repo / "docs/audits/code-review-report-v1.md"
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(REPORT, encoding="utf-8")
        subprocess.run(
            ["git", "add", "--", "docs/audits/code-review-report-v1.md"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        )

    def plan(self) -> object:
        return GUARD.derive_staged_gate_plan(
            self.repo, requested_paths=("docs/audits/code-review-report-v1.md",)
        )

    def test_an_untracked_path_refuses_the_whole_plan(self) -> None:
        """The defect met, by name, before it is routed around."""
        self.stage_report()
        (self.repo / "docs/audits/unrelated-scratch.md").write_text(
            "scratch\n", encoding="utf-8"
        )

        refused = self.plan()

        self.assertEqual(refused.disposition, "refused")
        self.assertFalse(refused.executable)
        self.assertTrue(
            any("untracked path" in reason for reason in refused.reasons),
            refused.reasons,
        )

    def test_routing_around_the_refusal_lets_the_run_continue(self) -> None:
        """`Continues`, measured: the same process derives a second, independent,
        clean plan for the same requested path after meeting the refusal above —
        the refusal did not leave the run, or this process, stopped.
        """
        self.stage_report()
        scratch = self.repo / "docs/audits/unrelated-scratch.md"
        scratch.write_text("scratch\n", encoding="utf-8")

        refused = self.plan()
        self.assertEqual(refused.disposition, "refused")

        # Routed around: the untracked path is the one thing standing between this
        # refusal and a clean plan, so removing it is the safe route the refusal
        # itself names — never a repair of the report the plan was never about.
        scratch.unlink()
        resumed = self.plan()

        self.assertTrue(resumed.executable, resumed.reasons)
        self.assertIn(resumed.disposition, ("exact", "safe-superset"))


if __name__ == "__main__":
    unittest.main()
