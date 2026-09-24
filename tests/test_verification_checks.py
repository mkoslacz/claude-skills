"""Replay preserved verifier bytes, not an idealized rewrite of their summaries."""

import hashlib
import json
import re
import unittest
from pathlib import Path

from tools import report_preflight, round_close

FIXTURES = Path(__file__).parent / "fixtures" / "asystent-round14"
PREFIX = "i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-"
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
    def preserved(stamp="2258"):
        return (FIXTURES / f"{PREFIX}{stamp}.md").read_text()

    def test_preserved_report_bytes_match_provenance_and_replay_all_three_checks(self):
        manifest = dict(
            re.findall(
                r"\| `([^`]+)` \| `([0-9a-f]{64})` \|",
                (FIXTURES / "README.md").read_text(),
            )
        )
        for stamp in ("0506", "1759", "2258"):
            with self.subTest(stamp=stamp):
                path = FIXTURES / f"{PREFIX}{stamp}.md"
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(
                    digest, manifest[f"docs/plumbrule/impl-guides/{path.name}"]
                )
                checks = round_close._verification_global_checks(
                    round_close._phase_contract(), path.read_text()
                )
                self.assertEqual((), checks.missing)
        # Full regression is the successful independent test execution. The
        # preserved product's 71/78 acceptance result must remain incomplete.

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
        text = self.preserved("0506")
        text = text.replace(
            "| Tests passing | 2038 / 2038 |", "| Tests passing | 2037 / 2038 |"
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
            f"for {head}: an older run needs `reused from <R>`",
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
            "src/app.py",
            errors,
        )

    def test_without_a_root_legacy_parsing_is_unchanged(self):
        self.assertEqual(
            (True, True, True),
            report_preflight.verification_global_checks(
                self.table("no commit named"), require_table=True
            ),
        )
