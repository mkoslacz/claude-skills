"""Committed closing effects must not rewrite the observation that preceded them."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from tests.test_round_close import LEDGER, REPORT, drive, git
from tools import round_close as subject
from tools.protected_runtime_record import canonical_json


class OutcomeResumeFixture:
    """Small real Git history with two roots and a protected, unavailable effect."""

    guide = "docs/impl-guides/first-guide.md"
    goal = "docs/impl-guides/first-guide-goal.md"
    impl = "docs/impl-guides/first-guide-impl-report-20260101-1000.md"
    verification = "docs/impl-guides/first-guide-verify-report-20260101-1100.md"
    sources = ("docs/audits/source.md", "docs/audits/second.md")
    outcome = "docs/audits/outcome-review-source-20260101-1200.md"
    second_outcome = "docs/audits/outcome-review-second-20260101-1300.md"

    def __init__(self, root: Path) -> None:
        self.root = root
        self.ledger = root / "ledger.md"
        git(root, "init", "--quiet")
        git(root, "config", "user.email", "outcome@example.invalid")
        git(root, "config", "user.name", "Outcome fixture")
        self.package = (
            f"**Goal doc:** `{self.goal}`\n**First guide:** `{self.guide}`\n"
            "**Parent cycle:** `none — standalone goal`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        self.write(
            self.goal,
            "# Goal\n\n"
            + self.package
            + "**Source reports:** "
            + ", ".join(f"`{p}`" for p in self.sources)
            + "\n**Round bound:** 2\n\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n| BC-1 | measured | independent reading |\n",
        )
        self.write(
            self.guide,
            "# Guide\n\n"
            + self.package
            + "\n"
            + "\n".join(
                f"### IMPL-{i}: Product {i}\n\n**Source:** `{source}#OP-01`\n"
                "\n#### Scope\n- Files: `src/product.py`\n"
                for i, source in enumerate(self.sources, 1)
            )
            + self.handoff(
                self.sources[0], "planned", ", ".join(f"`{ref}`" for ref in self.refs)
            ),
        )
        for source in self.sources:
            self.write(source, REPORT.format(name=Path(source).name))
        self.rows: list[str] = []
        self.observation(0, 0, set(self.refs), set())
        self.base = self.commit("initial package and observation")
        self.write(
            self.impl,
            "# Implementation report\n**Delivery round:** 1 of 2\n"
            f"**Source:** `{self.guide}`, `none`\n"
            + self.package
            + "\n## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{self.guide}#IMPL-{i}` | implemented | product change |\n"
                for i in (1, 2)
            )
            + self.handoff(
                self.guide,
                "implemented",
                ", ".join(f"`{self.guide}#IMPL-{i}`" for i in (1, 2)),
            ),
        )
        self.write(
            self.verification,
            "# Verification\n**Delivery round:** 1 of 2\n"
            f"**Source:** `{self.guide}`, `{self.impl}`, `none`\n"
            + self.package
            + "**Previous verification-chain head:** `none`\n"
            "## Global checks\n| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 2/2 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | PASS | See `## Holistic audit`; completed independent walk |\n"
            "\n## Holistic audit\nIndependent fixture walk.\n\n"
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{self.guide}#IMPL-{i}` | verified | independently read |\n"
                for i in (1, 2)
            )
            + self.admission("verification")
            + self.handoff(
                self.guide,
                "verified",
                ", ".join(f"`{self.guide}#IMPL-{i}`" for i in (1, 2)),
            ),
        )
        self.observation(1, 1, set(), set(self.refs))
        self.observation_head = self.commit(
            "clean verification and authentic empty observation"
        )
        self.historical_bytes = self.ledger.read_bytes()
        self.add_outcome()

    @property
    def refs(self) -> tuple[str, ...]:
        return tuple(f"{source}#OP-01" for source in self.sources)

    @property
    def effect(self) -> str:
        return self.outcome + "#EFF-01"

    def write(self, path: str, text: str) -> None:
        destination = self.root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text)

    def commit(self, reason: str = "fixture update") -> str:
        git(self.root, "add", "--all")
        git(self.root, "commit", "-qm", reason)
        return git(self.root, "rev-parse", "HEAD")

    def handoff(self, source: str, state: str, scope: str = "none") -> str:
        return f"\n## Handoff\n- Source: `{source}`\n- Scope: {scope}\n- State: `{state}`\n- Evidence: `fixture`\n- Next: `none`\n"

    def admission(self, owner: str) -> str:
        record = {
            "schema": "direct-protected-admission-v1",
            "admission_started_at": "2026-01-01T02:00:00Z",
            "verifier_resolved_model": "fixture",
            "verifier_resolved_effort": "high",
            "direct_launch_receipt": {
                "accepted_model": "fixture",
                "accepted_effort": "high",
                "admitted_writer_owners": ["fixture-writer"],
                "execution_owner": owner,
                "verdict_owner": owner,
                "expected_base": self.base,
                "issued_at": "2026-01-01T02:00:00Z",
                "no_history_run_id": owner,
            },
            "admitted_writer_rows": [
                {
                    "owner": "fixture-writer",
                    "final_head": self.base,
                    "joined_at": "2026-01-01T01:00:00Z",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
        }
        return (
            "\n## Protected independent admission\n\n```json\n"
            + canonical_json(record)
            + "\n```\n"
        )

    def observation(
        self, number: int, delivery: int, opened: set[str], left: set[str]
    ) -> None:
        self.rows.append(
            f"| {number} | {delivery} | {'intake' if not number else 'verify-complete'} | "
            f"`{subject.open_set_digest(opened)}` · {len(opened)} | {subject._ref_cell(sorted(left))} | "
            f"none | {subject._ref_cell(sorted(opened))} | `{self.guide}` | {delivery} | measured | none | none |"
        )
        self.ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n"
            + LEDGER.replace(
                "\n## A prose section",
                "\n" + "\n".join(self.rows) + "\n\n## A prose section",
            )
        )
        self.write(
            str(
                subject.EVIDENCE_ROOT
                / f"round-{delivery}"
                / f"ledger-open-refs-{number}.json"
            ),
            canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": number,
                    "delivery_round": delivery,
                    "digest": subject.open_set_digest(opened),
                    "cardinality": len(opened),
                    "refs": sorted(opened),
                }
            ),
        )

    def add_outcome(self, *, second: bool = False) -> None:
        path, source = (
            (self.second_outcome, self.sources[1])
            if second
            else (self.outcome, self.sources[0])
        )
        classification = "achieved" if second else "not read"
        text = (
            f"# Outcome review\n\n**Source report:** `{source}`\n"
            f"**Closing report:** `{self.verification}`\n**Mode:** closing\n\n"
            "## Measurements\n\n| Finding | Class | Observable | Value at emission | Value now | Read how |\n|---|---|---|---|---|---|\n"
            f"| `{source}#OP-01` | {classification} | product marker | absent | {'present' if second else 'unavailable'} | independent fixture read |\n"
        )
        if not second:
            text += (
                "\n## Findings\n\n| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |\n|---|---|---|---|---|---|---|\n"
                f"| EFF-01 | not read | medium | `{source}#OP-01` | `{self.guide}#IMPL-1` | reading unavailable | obtain authorized reading |\n"
                "\n## Expected effects\n\n| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n"
                f"| `{self.effect}` | product marker | independent fixture read | unavailable |\n"
            )
        text += self.admission("outcome-second" if second else "outcome-first")
        text += self.handoff(
            source, "achieved" if second else "open", "none" if second else "`EFF-01`"
        )
        self.write(path, text)
        self.commit("publish protected closing outcome")
        self.accounting = {
            "schema": "outcome-entering-ref-accounting-v1",
            "rows": [
                {
                    "ref": self.effect,
                    "subject": "product marker",
                    "prior_cycle_count": 0,
                    "current_cycle_cost": 1,
                    "provenance": [
                        {
                            "path": report,
                            "sha256": hashlib.sha256(
                                (self.root / report).read_bytes()
                            ).hexdigest(),
                            "supports": supports,
                            "reason": reason,
                        }
                        for report, supports, reason in (
                            (
                                self.outcome,
                                ["subject"],
                                "The emitted EFF retains the original marker.",
                            ),
                            (
                                self.guide,
                                ["prior_cycle_count"],
                                "The initial package has no previous attempt.",
                            ),
                            (
                                self.verification,
                                ["current_cycle_cost"],
                                "Exactly one current implementation round was verified.",
                            ),
                        )
                    ],
                }
            ],
        }

    def resume(self, *, second: bool = False):
        return subject.resume_machine(
            root=self.root,
            guide=self.guide,
            verification=self.verification,
            ledger=self.ledger,
            outcomes=[self.outcome, *([self.second_outcome] if second else [])],
            outcome_accounting=self.accounting,
        )

    def cli(self, *, second: bool = False, accounting=True, outcomes=None):
        path = self.root / ".git" / "accounting.json"
        path.write_text(json.dumps(self.accounting))
        argv = [
            "resume",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--verification",
            self.verification,
            "--ledger",
            str(self.ledger),
        ]
        for outcome in (
            outcomes
            if outcomes is not None
            else [self.outcome, *([self.second_outcome] if second else [])]
        ):
            argv += ["--outcome", outcome]
        if accounting:
            argv += ["--outcome-accounting", str(path)]
        return drive(*argv)


class OutcomeResumeTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = OutcomeResumeFixture(Path(temporary.name))

    def test_public_resume_retains_old_empty_observation_then_real_effect_and_roots(
        self,
    ):
        fixture = self.fixture
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual((result["spent_rounds"], result["round_bound"]), (1, 2))
        self.assertEqual(result["phase"], "outcome")
        self.assertEqual(result["outcome_pending"], [fixture.sources[1]])
        self.assertEqual(result["effect_pending"][0]["refs"], [fixture.effect])
        machine, _ = fixture.resume()
        self.assertEqual(
            machine.begin_next_outcome(fixture.verification), fixture.sources[1]
        )
        self.assertEqual(machine.outcomes.current_kind, "root")
        self.assertEqual(fixture.ledger.read_bytes(), fixture.historical_bytes)
        fixture.add_outcome(second=True)
        status, out, err = fixture.cli(second=True)
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(result["phase"], "effect plan")
        self.assertEqual(result["outcome_pending"], [])
        self.assertEqual(result["open_set_cardinality"], 1)
        self.assertEqual((result["spent_rounds"], result["round_bound"]), (1, 2))
        machine, summary = fixture.resume(second=True)
        self.assertEqual(machine.pointers.entering_ref_accounting, ())
        retained = summary["outcome_accounting"]["rows"]
        self.assertEqual(len(retained), 1)
        self.assertEqual(retained[0]["ref"], fixture.effect)
        self.assertEqual(retained[0]["subject"], "product marker")
        self.assertEqual(
            (retained[0]["prior_cycle_count"], retained[0]["current_cycle_cost"]),
            (0, 1),
        )
        self.assertEqual(
            {proof["path"] for proof in retained[0]["provenance"]},
            {fixture.outcome, fixture.guide, fixture.verification},
        )
        self.assertEqual(
            {
                field
                for proof in retained[0]["provenance"]
                for field in proof["supports"]
            },
            {"subject", "prior_cycle_count", "current_cycle_cost"},
        )
        self.assertEqual(result["outcome_accounting"], summary["outcome_accounting"])
        with self.assertRaisesRegex(
            subject._phase_contract().ContractViolation, "success|effect|queue"
        ):
            machine.declare_success()
        self.assertEqual(fixture.ledger.read_bytes(), fixture.historical_bytes)

    def test_missing_accounting_or_outcome_and_duplicate_outcome_refuse(self):
        fixture = self.fixture
        for options, reason in (
            ({"accounting": False}, "accounting"),
            ({"outcomes": []}, "cardinality/digest"),
            ({"outcomes": [fixture.outcome, fixture.outcome]}, "duplicate outcome"),
        ):
            with self.subTest(options=options):
                status, _, error = fixture.cli(**options)
                self.assertEqual(status, 1)
                self.assertIn(reason, error)

    def test_snapshot_and_historical_row_tampering_refuse(self):
        fixture = self.fixture
        snapshot = (
            fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-1.json"
        )
        original = snapshot.read_bytes()
        snapshot.write_bytes(original.replace(b'"cardinality":0', b'"cardinality":1'))
        fixture.commit()
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn("byte-identical", error)

    def test_accounting_provenance_cost_and_missing_support_refuse(self):
        fixture = self.fixture
        original = json.loads(json.dumps(fixture.accounting))
        for field, value, reason in (
            ("current_cycle_cost", 2, "cycle/cost"),
            ("prior_cycle_count", True, "cycle/cost"),
            ("provenance", [], "cycle/cost"),
        ):
            with self.subTest(field=field):
                fixture.accounting = json.loads(json.dumps(original))
                fixture.accounting["rows"][0][field] = value
                status, _, error = fixture.cli()
                self.assertEqual(status, 1)
                self.assertIn(reason, error)
        fixture.accounting = original
        fixture.accounting["rows"][0]["provenance"][0]["sha256"] = "0" * 64
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn("provenance digest", error)

    def test_already_committed_achieved_root_cannot_be_omitted(self):
        fixture = self.fixture
        fixture.add_outcome(second=True)
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn("committed closing report omitted", error)

    def test_historical_digest_rewrite_refuses(self):
        fixture = self.fixture
        fixture.ledger.write_text(
            fixture.ledger.read_text().replace(subject.open_set_digest([]), "0" * 64)
        )
        fixture.commit()
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertEqual(
            error,
            "round close blocked: resume: O(1) changed since its committed first write\n",
        )

    def test_snapshot_must_exist_at_original_observation_commit(self):
        class MissingSnapshot(OutcomeResumeFixture):
            def observation(self, number, delivery, opened, left):
                super().observation(number, delivery, opened, left)
                if number == 1:
                    snapshot = (
                        self.root
                        / subject.EVIDENCE_ROOT
                        / "round-1/ledger-open-refs-1.json"
                    )
                    self.saved_snapshot = snapshot.read_bytes()
                    snapshot.unlink()

        with tempfile.TemporaryDirectory() as directory:
            fixture = MissingSnapshot(Path(directory))
            snapshot = (
                fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-1.json"
            )
            snapshot.write_bytes(fixture.saved_snapshot)
            fixture.commit("add a too-late snapshot")
            status, _, error = fixture.cli()
            self.assertEqual(status, 1)
            self.assertIn("absent at", error)

    def test_protected_admission_closing_head_and_effect_mapping_refuse(self):
        transformations = (
            (
                lambda text: text.replace(
                    "## Protected independent admission", "## Unadmitted claim"
                ),
                "protected independent admission",
            ),
            (
                lambda text: text.replace(
                    f"**Closing report:** `{self.fixture.verification}`",
                    "**Closing report:** `docs/impl-guides/wrong-verify-report-20260101-1100.md`",
                ),
                "closing source, head",
            ),
            (
                lambda text: text.replace("| EFF-01 | not read |", "| EFF-01 | A |"),
                "EFF mapping",
            ),
            (
                lambda text: text.replace(
                    "| not read | product marker |", "| achieved | product marker |"
                ),
                "EFF mapping",
            ),
            (
                lambda text: (
                    text.replace(
                        '"no_history_run_id":"outcome-first"',
                        '"no_history_run_id":"verification"',
                    )
                    .replace(
                        '"execution_owner":"outcome-first"',
                        '"execution_owner":"verification"',
                    )
                    .replace(
                        '"verdict_owner":"outcome-first"',
                        '"verdict_owner":"verification"',
                    )
                ),
                "fresh independent owner",
            ),
        )
        for transform, reason in transformations:
            with (
                self.subTest(reason=reason),
                tempfile.TemporaryDirectory() as directory,
            ):
                fixture = OutcomeResumeFixture(Path(directory))
                report = fixture.root / fixture.outcome
                report.write_text(transform(report.read_text()))
                fixture.commit()
                fixture.accounting["rows"][0]["provenance"][0]["sha256"] = (
                    hashlib.sha256(report.read_bytes()).hexdigest()
                )
                status, _, error = fixture.cli()
                self.assertEqual(status, 1)
                self.assertIn(reason, error)

    def test_unaccounted_current_ref_refuses(self):
        fixture = self.fixture
        fixture.write("docs/audits/foreign.md", REPORT.format(name="foreign.md"))
        fixture.commit()
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn("current canonical open set", error)


if __name__ == "__main__":
    unittest.main()
