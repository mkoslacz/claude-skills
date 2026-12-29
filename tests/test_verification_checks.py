"""Read a legacy verifier summary as written, not an idealized rewrite of it."""

import hashlib
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.test_round_evidence import (
    FULL_GATE_REPORT,
    GateRunFixture,
    full_gate_section,
)
from tools import report_preflight, round_close, round_evidence
from tools.refusal_route import next_step

#: The `Next:` tail a draft preflight refusal ends with.
PREFLIGHT_NEXT = "; " + next_step(report_preflight.PREFLIGHT_COMMAND)

# A legacy verification report in the summary form older reports carry: a
# `**Global checks:**` line, a Dashboard recording, a holistic-audit body and a
# Handoff Evidence recording, with no `## Global checks` table.
LEGACY = """# Implementation Verification Report

**Global checks:** full regression (78-probe sweep), quality gates (`./check.sh`), holistic audit

## Dashboard
| Metric | Value |
|---|---|
| Tests passing | 2069 / 2069 |

## Holistic audit
- `./check.sh` recorded exit status **0**; 7 of 7 stages, `Ran 2069 tests`, `OK`.
- Completed the independent walk; one open product defect is carried in Findings.

## Handoff
- Source: none
- Scope: none
- State: partial
- Evidence: `./check.sh` recorded exit status 0, 7 of 7 stages
- Next: none
"""
TABLE = """## Global checks
| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 -m unittest` exit 0; tests 4/4 |
| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |
| holistic audit | PASS | `## Holistic audit`; independent walk completed |

## Holistic audit
The independent walk found an open product defect, carried in Findings.
"""


class VerificationChecksTests(unittest.TestCase):
    @staticmethod
    def preserved():
        return LEGACY

    def test_a_legacy_summary_replays_all_three_checks(self):
        checks = round_close._verification_global_checks(
            round_close._phase_contract(), LEGACY
        )
        self.assertEqual((), checks.missing)
        self.assertEqual(
            (True, True, True), report_preflight.verification_global_checks(LEGACY)
        )

    def test_annotations_and_order_do_not_supply_or_remove_result_evidence(self):
        text = self.preserved()
        header = next(
            line for line in text.splitlines() if "**Global checks:**" in line
        )
        for replacement in (
            "**Global checks:** holistic audit, quality gates (`./check.sh`, all stages), full regression (78-probe sweep)",
            "**Global checks:** full regression, quality gates, holistic audit",
            "",
        ):
            with self.subTest(header=replacement):
                self.assertEqual(
                    (True, True, True),
                    report_preflight.verification_global_checks(
                        text.replace(header, replacement)
                    ),
                )

    def test_bad_summary_is_a_format_refusal_never_a_reported_test_failure(self):
        text = self.preserved()
        for bad in (
            text.replace("full regression (78-probe sweep)", "full regresion"),
            text.replace("(78-probe sweep)", "(78-probe sweep"),
            text.replace("(78-probe sweep)", "78-probe sweep)"),
            text.replace("(78-probe sweep)", "(failed)"),
            text.replace("(78-probe sweep)", "(exit 1)"),
            text.replace("holistic audit\n", "holistic audit, holistic audit\n", 1),
            text.replace(
                "**Global checks:**",
                "**Global checks:** holistic audit\n**Global checks:**",
                1,
            ),
        ):
            with (
                self.subTest(summary=bad[:160]),
                self.assertRaisesRegex(
                    round_close.RoundCloseError,
                    "resume/report-format: global-check evidence",
                ),
            ):
                round_close._verification_global_checks(
                    round_close._phase_contract(), bad
                )

    def test_missing_and_contradictory_real_recordings_never_pass(self):
        text = self.preserved()
        cases = (
            (
                text.replace("| Tests passing | 2069 / 2069 |", ""),
                "missing recorded result for full regression",
            ),
            (
                text.replace(
                    "| Tests passing | 2069 / 2069 |", "| Tests passing | 2068 / 2069 |"
                ),
                "contradicts recorded failure",
            ),
            (
                text.replace(
                    "recorded exit status 0, 7 of 7 stages",
                    "recorded exit status 1, 6 of 7 stages",
                ),
                "contradictory results for quality gates",
            ),
            (
                text.replace(
                    "recorded exit status 0, 7 of 7 stages", "gate log missing"
                ),
                "missing recorded result for quality gates",
            ),
            (
                text.replace("## Holistic audit", "## Missing audit"),
                "missing recorded result for holistic audit",
            ),
            (
                text.replace(
                    "| Tests passing | 2069 / 2069 |",
                    "| Tests passing | 2069 / 2069 |\n| Tests passing | 2068 / 2069 |",
                ),
                "contradictory results for full regression",
            ),
        )
        for bad, expected in cases:
            with (
                self.subTest(expected=expected),
                self.assertRaisesRegex(report_preflight.DraftError, expected),
            ):
                report_preflight.verification_global_checks(bad)

    def test_legacy_measured_failure_is_a_negative_check_without_false_pass_summary(
        self,
    ):
        # An older legacy report states no `**Global checks:**` summary at all.
        text = (
            self.preserved()
            .replace(
                "**Global checks:** full regression (78-probe sweep), quality gates "
                "(`./check.sh`), holistic audit\n",
                "",
            )
            .replace(
                "| Tests passing | 2069 / 2069 |", "| Tests passing | 2068 / 2069 |"
            )
        )
        self.assertEqual(
            (False, True, True), report_preflight.verification_global_checks(text)
        )
        # Keep a single uncontradicted gate recording, without the successful
        # historical audit body; this is an isolated negative reader example.
        negative = """## Dashboard
| Tests passing | 2 / 3 |
## Holistic audit
Completed the independent walk; failures recorded.
## Handoff
- Evidence: `./check.sh` recorded exit status 1, 2 of 3 stages
"""
        self.assertEqual(
            (False, False, True), report_preflight.verification_global_checks(negative)
        )
        self.assertEqual(
            (False, False, False),
            report_preflight.verification_global_checks(
                negative.replace(
                    "Completed the independent walk; failures recorded.",
                    "Not run: interrupted.",
                )
            ),
        )

    def test_canonical_table_pass_fail_and_not_run_are_explicit(self):
        self.assertEqual(
            (True, True, True),
            report_preflight.verification_global_checks(TABLE, require_table=True),
        )
        for outcome in ("FAIL", "NOT RUN"):
            failed = TABLE.replace(
                "full regression | PASS | `python3 -m unittest` exit 0; tests 4/4",
                f"full regression | {outcome} | suite unavailable after a failed prerequisite",
            )
            self.assertEqual(
                (False, True, True), report_preflight.verification_global_checks(failed)
            )
        failed = TABLE.replace(
            "full regression | PASS | `python3 -m unittest` exit 0; tests 4/4",
            "full regression | FAIL | `python3 -m unittest` exit 1; tests 3/4",
        )
        self.assertEqual(
            (False, True, True), report_preflight.verification_global_checks(failed)
        )

    def test_new_reports_cannot_publish_a_summary_without_result_table(self):
        with self.assertRaisesRegex(
            report_preflight.DraftError, "new verification requires"
        ):
            report_preflight.verification_global_checks(
                self.preserved(), require_table=True
            )

    def test_placeholder_audit_is_missing_evidence_not_a_passing_check(self):
        for placeholder in ("none", "n/a", "TODO: fill audit", "pending"):
            with (
                self.subTest(placeholder=placeholder),
                self.assertRaisesRegex(
                    report_preflight.DraftError, "non-passing result"
                ),
            ):
                report_preflight.verification_global_checks(
                    TABLE.replace(
                        "The independent walk found an open product defect, carried in Findings.",
                        placeholder,
                    )
                )

    def test_table_structure_results_and_body_contradictions_refuse(self):
        cases = (
            (
                TABLE.replace(
                    "| Check | Outcome | Evidence |", "| Check | Evidence | Outcome |"
                ),
                "needs Check / Outcome / Evidence",
            ),
            (
                TABLE.replace(
                    "| quality gates | PASS |", "| quality gates | PASS | extra |"
                ),
                "exactly three cells",
            ),
            (
                TABLE.replace("full regression |", "full regressions |"),
                "unknown or repeated",
            ),
            (
                TABLE.replace("quality gates |", "full regression |"),
                "unknown or repeated",
            ),
            (
                TABLE.replace("full regression | PASS", "full regression | pass"),
                "invalid outcome",
            ),
            (
                TABLE.replace("`./check.sh` exit 0; stages 3/3", "none"),
                "missing evidence",
            ),
            (TABLE.replace("tests 4/4", "tests 3/4"), "non-passing result"),
            (TABLE.replace("stages 3/3", "stages 2/3"), "non-passing result"),
            (
                TABLE.replace("`./check.sh` exit 0", "`./check.sh` exit 1"),
                "non-passing result",
            ),
            (TABLE.replace("`## Holistic audit`;", "see audit;"), "non-passing result"),
            (
                TABLE.replace("## Holistic audit\nThe", "## Missing audit\nThe"),
                "non-passing result",
            ),
            (
                TABLE + "\n## Dashboard\n| Tests passing | 3 / 4 |\n",
                "contradictory results",
            ),
            (TABLE + "\n## Global checks\n", "duplicate Global checks"),
            (TABLE + "\n## Holistic audit\nNot run\n", "duplicate evidence section"),
            ("**Global checks:** full regression\n" + TABLE, "cannot coexist"),
            (re.sub(r"\| quality gates[^\n]+\n", "", TABLE), "all three checks"),
        )
        for text, expected in cases:
            with (
                self.subTest(expected=expected, text=text[:90]),
                self.assertRaisesRegex(report_preflight.DraftError, expected),
            ):
                report_preflight.verification_global_checks(text)

    def test_hidden_success_cannot_supply_recorded_evidence(self):
        for hidden in (
            f"```markdown\n{TABLE}\n```",
            "\n".join("> " + line for line in TABLE.splitlines()),
        ):
            with self.assertRaisesRegex(
                report_preflight.DraftError, "missing recorded result"
            ):
                report_preflight.verification_global_checks(hidden)


BOUNDARY = ".plumbrule/full-gate-boundary.json"
REPORT = "docs/impl-guides/x-impl-report-20260924-1200.md"


class FullGateCurrencyTests(unittest.TestCase):
    """T3B: with a root, a full-gate PASS names its own run at the verified commit
    or `reused` from an older one that gate-reuse still admits: no gate input may
    differ between the two committed trees, and a lifecycle document is outside
    the inputs only under the target gate's committed boundary."""

    def setUp(self):
        import subprocess
        import tempfile

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

        def git(*args):
            return subprocess.run(
                ["git", "-C", str(self.root), *args],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()

        def commit(path, text):
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
            git("add", "-A")
            git("commit", "-qm", path)
            return git("rev-parse", "HEAD")

        git("init", "-q")
        git("config", "user.email", "test@example.invalid")
        git("config", "user.name", "fixture")
        self.commit = commit
        self.measured = commit("src/app.py", "x = 1\n")

    def table(self, evidence):
        return TABLE.replace(
            "exit 0; tests 4/4", f"exit 0; tests 4/4; {evidence}"
        ).replace("exit 0; stages 3/3", f"exit 0; stages 3/3; {evidence}")

    def read(self, evidence, commit):
        return report_preflight.verification_global_checks(
            self.table(evidence), require_table=True, root=self.root, commit=commit
        )

    def declare_reports_unread(self):
        """The target gate's owner commits that its full gate reads no guide."""
        self.commit(
            "docs/impl-guides/standing.md", "# A document the gate leaves alone\n"
        )
        self.measured = self.commit(
            BOUNDARY,
            json.dumps(
                {
                    "schema": "plumbrule-full-gate-boundary-v1",
                    "unread": ["docs/impl-guides/"],
                    "reason": "the fixture's gate reads only src/",
                }
            ),
        )

    def test_a_run_at_the_verified_commit_is_accepted(self):
        self.assertEqual(
            (True, True, True), self.read(f"`{self.measured[:7]}`", self.measured)
        )

    def test_an_older_run_needs_reused_and_a_current_gate_reuse(self):
        self.declare_reports_unread()
        head = self.commit(REPORT, "r\n")
        with self.assertRaisesRegex(
            report_preflight.DraftError,
            f"full regression: full-gate PASS at {self.measured} is not current "
            f"for {head}: an older run needs `reused from <R>` and gate-reuse; after a "
            "fresh run name only its own commit in this row",
        ):
            self.read(f"`{self.measured}`", head)
        self.assertEqual(
            (True, True, True),
            self.read(f"reused from `{self.measured}`; gate-reuse reusable", head),
        )
        changed = self.commit("src/app.py", "x = 2\n")
        with self.assertRaisesRegex(
            report_preflight.DraftError,
            f"is not current for {changed}: gate input changed: src/app.py",
        ):
            self.read(f"reused from `{self.measured}`", changed)

    def test_only_the_strict_reuse_claim_reuses_and_every_named_commit_counts(self):
        self.declare_reports_unread()
        head = self.commit(REPORT, "r\n")
        short = head[:7]
        # A stale run named beside the verified commit is still a stale run.
        for evidence in (
            f"`{self.measured}`; verified `{short}`",
            f"reusing the run at `{self.measured}` for `{short}`",
            f"run at `{short}`; the run at `{self.measured}` was not reused",
        ):
            with (
                self.subTest(evidence=evidence),
                self.assertRaisesRegex(
                    report_preflight.DraftError, "an older run needs `reused from <R>`"
                ),
            ):
                self.read(evidence, head)
        with self.assertRaisesRegex(
            report_preflight.DraftError, "resolves to no commit"
        ):
            self.read(f"reused from `{'1' * 40}`; verified `{short}`", head)
        # Recording the reuse check's own exit is not a second gate exit.
        self.assertEqual(
            (True, True, True),
            self.read(f"reused from `{self.measured}` (gate-reuse exit 0)", head),
        )

    def test_the_claim_s_spans_are_read_apart_and_a_command_names_no_commit(self):
        # IMPL-2: the claim's commit and environment file come from their own
        # spans; a digit run in the recorded command or the file's path, such as
        # a date, is never a commit, while one in the prose still counts.
        self.declare_reports_unread()
        head = self.commit(REPORT, "r\n")
        command = "`/bin/sh /x/routing-review-cycle-20261008/quality_gates.sh` exit 0"
        file = f"`/x/cuts-20261013/env.json` SHA-256 `{'a' * 64}`"
        for evidence in (
            f"{command}; stages 3/3; `{head[:7]}`",
            f"{command}; stages 3/3; reused from `{self.measured}`",
            f"{command}; stages 3/3; reused from `{self.measured}` under environment "
            f"{file} per gate-reuse",
        ):
            with self.subTest(evidence=evidence):
                self.assertIsNone(
                    report_preflight.full_gate_currency_error(
                        self.root, head, evidence, name="quality gates"
                    )
                )
        self.assertEqual(
            "full-gate PASS names 20261008, which resolves to no commit",
            report_preflight.full_gate_currency_error(
                self.root,
                head,
                f"{command}; reused from `{self.measured}`, logged 20261008",
                name="quality gates",
            ),
        )
        claim = report_preflight.REUSED_FROM.search(
            f"reused from `{self.measured[:7]}` under environment {file}"
        )
        assert claim is not None
        self.assertEqual(
            (self.measured[:7], "/x/cuts-20261013/env.json", "a" * 64),
            (claim[1], claim[3], claim[4]),
        )

    def test_a_stale_pass_over_a_read_lifecycle_document_is_refused(self):
        # The gate reads a lifecycle document; only that document changed, and
        # the gate's own verdict with it. The reused PASS is stale.
        self.commit("check.sh", "grep -qx bound=18 docs/cycle-state/budget.md\n")
        measured = self.commit("docs/cycle-state/budget.md", "bound=18\n")
        head = self.commit("docs/cycle-state/budget.md", "bound=19\n")
        with self.assertRaisesRegex(
            report_preflight.DraftError,
            f"full regression: full-gate PASS at {measured} is not current for "
            f"{head}: gate input changed: docs/cycle-state/budget.md",
        ):
            self.read(f"reused from `{measured}`", head)

    def test_an_untracked_boundary_never_admits_a_stale_pass(self):
        # A well-formed declaration present only on disk is not the committed
        # boundary; the reused PASS stays stale and is refused.
        self.commit("check.sh", "grep -qx bound=18 docs/cycle-state/budget.md\n")
        measured = self.commit("docs/cycle-state/budget.md", "bound=18\n")
        head = self.commit("docs/cycle-state/budget.md", "bound=19\n")
        (self.root / BOUNDARY).parent.mkdir(parents=True, exist_ok=True)
        (self.root / BOUNDARY).write_text(
            json.dumps(
                {
                    "schema": "plumbrule-full-gate-boundary-v1",
                    "unread": ["docs/cycle-state/"],
                    "reason": "untracked, so never the owner's committed claim",
                }
            )
        )
        with self.assertRaisesRegex(
            report_preflight.DraftError,
            f"full-gate PASS at {measured} is not current for {head}: gate input "
            "changed: docs/cycle-state/budget.md \\(no committed boundary "
            f"{BOUNDARY} declares it unread\\)",
        ):
            self.read(f"reused from `{measured}`", head)

    def test_a_boundary_committed_after_the_verified_commit_admits_nothing(self):
        # The verified commit is an ancestor of HEAD; a declaration committed
        # later is not part of the tree being compared, so the PASS stays stale.
        self.commit("check.sh", "grep -qx bound=18 docs/cycle-state/budget.md\n")
        measured = self.commit("docs/cycle-state/budget.md", "bound=18\n")
        verified = self.commit("docs/cycle-state/budget.md", "bound=19\n")
        self.commit(
            BOUNDARY,
            json.dumps(
                {
                    "schema": "plumbrule-full-gate-boundary-v1",
                    "unread": ["docs/cycle-state/"],
                    "reason": "committed after the verified commit",
                }
            ),
        )
        with self.assertRaisesRegex(
            report_preflight.DraftError,
            f"full-gate PASS at {measured} is not current for {verified}: gate "
            "input changed: docs/cycle-state/budget.md \\(no committed boundary "
            f"{BOUNDARY} declares it unread\\)",
        ):
            self.read(f"reused from `{measured}`", verified)

    def test_a_lifecycle_document_without_a_committed_boundary_is_refused(self):
        head = self.commit(REPORT, "r\n")
        with self.assertRaisesRegex(
            report_preflight.DraftError,
            f"is not current for {head}: gate input changed: {REPORT} "
            f"\\(no committed boundary {BOUNDARY} declares it unread\\)",
        ):
            self.read(f"reused from `{self.measured}`", head)

    def test_a_pass_naming_no_commit_is_refused_with_a_root(self):
        with self.assertRaisesRegex(
            report_preflight.DraftError, "names no measured commit"
        ):
            self.read("no commit named", self.measured)

    def test_draft_preflight_binds_the_verification_moment_commit(self):
        head = self.commit("src/app.py", "x = 3\n")
        text = f"## Verification moment\n- **Commit:** `{head}`\n\n" + self.table(
            f"reused from `{self.measured}`"
        )
        errors = report_preflight.draft_errors(
            text,
            artifact_path="docs/impl-guides/x-verify-report-20260924-1300.md",
            role="verification",
            root=self.root,
        )
        self.assertIn(
            f"global-check evidence: full regression: full-gate PASS at "
            f"{self.measured} is not current for {head}: gate input changed: "
            "src/app.py" + PREFLIGHT_NEXT,
            errors,
        )

    def test_without_a_root_legacy_parsing_is_unchanged(self):
        self.assertEqual(
            (True, True, True),
            report_preflight.verification_global_checks(
                self.table("no commit named"), require_table=True
            ),
        )


VERIFY_REPORT = "docs/impl-guides/x-verify-report-20260925-1300.md"


class FullGateIdentityPreflightTests(GateRunFixture, unittest.TestCase):
    """Producer -> implementation report -> verifier decision -> draft preflight.

    A reused full-gate PASS is admitted only when the named implementation
    report, committed at the verified commit, records the same run identity.
    Nothing on the consumer side reruns the gate or runs the recorded argv:
    the fixture gate's own counter proves it."""

    def setUp(self):
        self.build_gate_fixture()

    def produce_and_publish(self, text=None):
        log = self.next_log()
        status, output, error = self.run_gate(log=log)
        self.assertEqual((0, ""), (status, error))
        self.values = log.with_name(
            log.name + round_evidence.FULL_GATE_ENVIRONMENT_SUFFIX
        )
        self.record = json.loads(output)
        self.head = self.publish(
            full_gate_section(self.record) if text is None else text
        )
        self.assertEqual(1, self.gate_runs())

    def draft(
        self,
        *,
        report=FULL_GATE_REPORT,
        command="sh check.sh",
        reused=None,
        environment="",
    ):
        reused = reused or self.measured[:7]
        moment = f"## Verification moment\n- **Commit:** `{self.head}`\n"
        if report is not None:
            moment += f"- **Implementation report:** `{report}`\n"
        table = TABLE.replace(
            "`python3 -m unittest` exit 0; tests 4/4",
            f"`{command}` exit 0; tests 3/3; reused from `{reused}`{environment} "
            "per gate-reuse",
        ).replace(
            "`./check.sh` exit 0; stages 3/3",
            f"`./check.sh` exit 0; stages 3/3; run at `{self.head[:7]}`",
        )
        return moment + "\n" + table

    def global_errors(self, text):
        return [
            error
            for error in report_preflight.draft_errors(
                text, artifact_path=VERIFY_REPORT, role="verification", root=self.root
            )
            if error.startswith("global-check evidence")
        ]

    @staticmethod
    def environment_claim(path, digest=None):
        """The clause beside the reuse claim naming the environment file it used."""
        digest = digest or hashlib.sha256(Path(path).read_bytes()).hexdigest()
        return f" under environment `{path}` SHA-256 `{digest}`"

    def public_preflight_errors(self, text, environment):
        """The public `round_close.py preflight` global-check errors, as a process."""
        draft = self.outside / f"draft-{self.next_log().stem}.md"
        draft.write_text(text)
        process = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).resolve().parents[1] / "tools" / "round_close.py"),
                "preflight",
                "--root",
                str(self.root),
                "--draft",
                str(draft),
                "--artifact-path",
                VERIFY_REPORT,
                "--role",
                "verification",
            ],
            capture_output=True,
            text=True,
            check=False,
            env=environment,
        )
        return [
            error
            for error in json.loads(process.stdout)["errors"]
            if error.startswith("global-check evidence")
        ]

    def test_a_claim_naming_its_environment_file_is_admitted_from_another_path(self):
        # IMPL-2: the verifier's own process, whose PATH is not the run's,
        # publishes the reuse its `gate-reuse --environment` admitted; a claim
        # naming no file keeps the comparison in the reader's own environment.
        self.produce_and_publish()
        named = self.draft(environment=self.environment_claim(self.values))
        other = {**os.environ, "PATH": "/usr/bin:/bin"}
        with patch.dict(os.environ, other):
            refused = self.global_errors(self.draft())
            self.assertEqual([], self.global_errors(named))
        self.assertEqual(1, len(refused), refused)
        self.assertIn(
            "environment selector PATH differs from the recorded run "
            "(recorded set, now set)",
            refused[0],
        )
        self.assertEqual([], self.public_preflight_errors(named, other))
        self.assertEqual(refused, self.public_preflight_errors(self.draft(), other))
        self.assertEqual(1, self.gate_runs())

    def test_a_claim_whose_environment_file_is_missing_altered_or_another_refuses(
        self,
    ):
        self.produce_and_publish()
        digest = hashlib.sha256(self.values.read_bytes()).hexdigest()
        missing = self.outside / "missing.environment.json"
        another = self.outside / "another.environment.json"
        values = json.loads(self.values.read_text(encoding="ascii"))
        another.write_text(
            json.dumps(
                {**values, "environment": {**values["environment"], "TZ": "UTC"}}
            )
        )
        claim = "global-check evidence: full regression: reused full-gate PASS"
        cases = {
            "a missing file": (
                self.environment_claim(missing, digest),
                f"{claim} names environment file {missing}, which cannot be read: "
                "No such file or directory" + PREFLIGHT_NEXT,
            ),
            "another digest": (
                self.environment_claim(self.values, "0" * 64),
                f"{claim} names environment file {self.values} with SHA-256 "
                f"{'0' * 64}, but its bytes hash to {digest}" + PREFLIGHT_NEXT,
            ),
            "another environment": (
                self.environment_claim(another),
                f"{claim} from {self.measured} is not admitted for {self.head}: "
                f"environment file {another}: TZ does not re-derive the recorded "
                "digest" + PREFLIGHT_NEXT,
            ),
        }
        for case, (clause, message) in cases.items():
            with (
                self.subTest(case=case),
                patch.dict(os.environ, {"PATH": "/usr/bin:/bin"}),
            ):
                self.assertEqual(
                    [message], self.global_errors(self.draft(environment=clause))
                )
        self.assertEqual(1, self.gate_runs())

    def test_a_recorded_run_travels_from_producer_to_the_verifier_decision(self):
        self.produce_and_publish()
        # The verifier's decision: gate-reuse in identity mode, as a real process.
        process = subprocess.run(
            [
                sys.executable,
                str(
                    Path(__file__).resolve().parents[1] / "tools" / "round_evidence.py"
                ),
                "gate-reuse",
                "--root",
                str(self.root),
                "--measured",
                self.measured,
                "--head",
                self.head,
                "--implementation-report",
                FULL_GATE_REPORT,
                "--gate",
                "full regression",
                "--command",
                "sh check.sh",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, process.returncode, process.stderr)
        decision = json.loads(process.stdout)
        self.assertEqual("full-gate-reuse-v3", decision["schema"])
        self.assertEqual([], decision["not_checked"])
        self.assertEqual(self.record, decision["identity"]["record"])
        self.assertEqual(1, self.gate_runs())
        # The verification draft that records that decision passes preflight.
        self.assertEqual([], self.global_errors(self.draft()))
        self.assertEqual(
            (True, True, True),
            report_preflight.verification_global_checks(
                self.draft(),
                require_table=True,
                root=self.root,
                commit=self.head,
                implementation_report=FULL_GATE_REPORT,
            ),
        )
        self.assertEqual(1, self.gate_runs())

    def test_a_reuse_claim_without_the_implementation_report_is_refused(self):
        self.produce_and_publish()
        self.assertEqual(
            [
                "global-check evidence: full regression: reused full-gate PASS names "
                "no Implementation report whose recorded run it reuses" + PREFLIGHT_NEXT
            ],
            self.global_errors(self.draft(report=None)),
        )
        self.assertEqual(1, self.gate_runs())

    def test_a_reuse_claim_naming_a_different_command_is_refused(self):
        self.produce_and_publish()
        self.assertEqual(
            [
                "global-check evidence: full regression: reused full-gate PASS from "
                f"{self.measured} is not admitted for {self.head}: command "
                "`python3 -m unittest` differs from the recorded argv `sh check.sh`"
                + PREFLIGHT_NEXT
            ],
            self.global_errors(self.draft(command="python3 -m unittest")),
        )
        text = self.draft().replace("`sh check.sh` exit 0", "sh check.sh exit 0")
        self.assertEqual(
            [
                "global-check evidence: full regression: reused full-gate PASS names "
                "no backticked command" + PREFLIGHT_NEXT
            ],
            self.global_errors(text),
        )
        self.assertEqual(1, self.gate_runs())

    def test_a_reuse_claim_at_the_verified_commit_still_needs_its_record(self):
        self.produce_and_publish()
        self.assertEqual(
            [
                "global-check evidence: full regression: reused full-gate PASS from "
                f"{self.head} is not admitted for {self.head}: implementation report "
                f"{FULL_GATE_REPORT} records no `full regression` run at {self.head}"
                + PREFLIGHT_NEXT
            ],
            self.global_errors(self.draft(reused=self.head[:7])),
        )

    def test_the_tree_half_refuses_first_with_its_unchanged_message(self):
        self.produce_and_publish()
        self.head = self.fixture_commit({"src/app.py": "x = 2\n"})
        self.assertEqual(
            [
                "global-check evidence: full regression: full-gate PASS at "
                f"{self.measured} is not current for {self.head}: gate input "
                "changed: src/app.py" + PREFLIGHT_NEXT
            ],
            self.global_errors(self.draft()),
        )
        self.assertEqual(1, self.gate_runs())

    def test_a_gateless_or_unreadable_request_is_named(self):
        self.produce_and_publish()
        evidence_cell = f"`sh check.sh` exit 0; reused from `{self.measured}`"
        self.assertEqual(
            "reused full-gate PASS names no gate",
            report_preflight.full_gate_currency_error(
                self.root,
                self.head,
                evidence_cell,
                implementation_report=FULL_GATE_REPORT,
            ),
        )
        self.assertEqual(
            f"reused full-gate PASS from {self.measured} is not admitted for "
            f"{self.head}: gate 'holistic audit' is not one of full regression, "
            "quality gates, acceptance sweep; implementation report "
            f"{FULL_GATE_REPORT} records no `holistic audit` run at {self.measured}",
            report_preflight.full_gate_currency_error(
                self.root,
                self.head,
                evidence_cell,
                name="holistic audit",
                implementation_report=FULL_GATE_REPORT,
            ),
        )
        # A consumer error raised inside the reuse check is returned by name.
        with patch.object(
            round_evidence,
            "full_gate_reuse",
            side_effect=round_evidence.RoundEvidenceError("probe refused"),
        ):
            self.assertEqual(
                f"reused full-gate PASS from {self.measured} is not admitted: "
                "probe refused",
                report_preflight.full_gate_currency_error(
                    self.root,
                    self.measured,
                    f"`sh check.sh` exit 0; reused from `{self.measured}`",
                    name="full regression",
                    implementation_report=FULL_GATE_REPORT,
                ),
            )

    def test_history_stays_readable_while_a_new_draft_is_refused(self):
        self.produce_and_publish("# Implementation report\n\nFinal tests: 3.\n")
        committed = self.draft()
        # The resume reader of committed history passes no root: unchanged.
        self.assertEqual(
            (True, True, True),
            report_preflight.verification_global_checks(committed),
        )
        # So does draft preflight without a root: no Implementation report is read.
        self.assertEqual(
            [],
            [
                error
                for error in report_preflight.draft_errors(
                    committed, artifact_path=VERIFY_REPORT, role="verification"
                )
                if error.startswith("global-check evidence")
            ],
        )
        self.assertEqual(
            [
                "global-check evidence: full regression: reused full-gate PASS from "
                f"{self.measured} is not admitted for {self.head}: implementation "
                f"report {FULL_GATE_REPORT} records no `full regression` run at "
                f"{self.measured}" + PREFLIGHT_NEXT
            ],
            self.global_errors(committed),
        )

    def implementation_errors(self, text, root=None):
        return [
            error
            for error in report_preflight.draft_errors(
                text, artifact_path=FULL_GATE_REPORT, role="implementation", root=root
            )
            if "Full-gate runs" in error
        ]

    def test_an_implementation_report_s_recorded_runs_are_checked_only_when_present(
        self,
    ):
        record = self.recorded_run()
        for text in (
            "# Implementation report\n\nFinal tests: 3.\n",
            "# Implementation report\n\n## Full-gate runs\n\nnone — not run here\n",
            full_gate_section(record),
        ):
            with self.subTest(text=text[:60]):
                self.assertEqual([], self.implementation_errors(text, self.root))
        malformed = full_gate_section({**record, "log_bytes": -1})
        self.assertEqual(
            ["## Full-gate runs record 1: log_bytes must be a non-negative integer"],
            self.implementation_errors(malformed),
        )
        unknown = full_gate_section({**record, "measured": "1" * 40})
        self.assertEqual([], self.implementation_errors(unknown))
        self.assertEqual(
            [
                f"## Full-gate runs record measured {'1' * 40} does not resolve to a commit"
            ],
            self.implementation_errors(unknown, self.root),
        )
