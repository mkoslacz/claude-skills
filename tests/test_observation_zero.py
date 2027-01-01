"""A measured empty open set survives the public observation/resume boundary."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests import test_round_close as fixtures
from tests.artifact_layout import identity
from tools import round_close as subject
from tools.refusal_route import next_step


OPEN_REF = "docs/audits/source.md#OP-01"


class OpenFindingReaderTests(unittest.TestCase):
    """Zero is a checked guard analysis, never a failed one."""

    def read(self, *, errors=(), findings=(), opened=()):
        guard = subject.report_preflight._guard()
        analysis = SimpleNamespace(errors=list(errors), findings=set(findings))
        with (
            patch.object(guard, "analyze", return_value=analysis),
            patch.object(
                guard,
                "open_findings",
                return_value=[("unplanned", ref, "no guide") for ref in opened],
            ),
        ):
            return subject.open_refs(Path("unused"))

    def test_a_confirmed_zero_and_an_open_identity_are_read(self) -> None:
        self.assertEqual((), self.read(findings={OPEN_REF}))
        self.assertEqual(
            (subject.canonical_ref(OPEN_REF),),
            self.read(findings={OPEN_REF}, opened=(OPEN_REF,)),
        )

    def test_a_failed_or_sourceless_analysis_is_never_an_empty_set(self) -> None:
        for name, options in (
            ("analysis errors", {"errors": ["bad source"], "findings": {OPEN_REF}}),
            ("no source findings", {}),
        ):
            with self.subTest(name), self.assertRaises(subject.RoundCloseError):
                self.read(**options)


class PublicObservationClosureTests(unittest.TestCase):
    """Sixteen real source findings close only after clean verification."""

    def setUp(self) -> None:
        helper = fixtures.RoundCloseReplayTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.root = helper.directory
        self.guide, self.source, self.ledger = (
            helper.GUIDE,
            helper.SOURCE,
            helper.ledger,
        )
        self.refs = tuple(f"{self.source}#OP-{number:02}" for number in range(1, 17))
        self.cards = tuple(f"{self.guide}#IMPL-{number}" for number in range(1, 17))
        self.impl = "docs/impl-guides/first-guide-impl-report-20260101-1000.md"
        self.verification = (
            "docs/impl-guides/first-guide-verify-report-20260101-1100.md"
        )
        self.package = "\n".join(
            line
            for line in (self.root / self.guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        findings = "\n".join(
            f"| OP-{number:02} | medium | requirement {number} |"
            for number in range(1, 17)
        )
        effects = "\n".join(
            f"| `{ref}` | requirement {number} | read src/path.py | absent |"
            for number, ref in enumerate(self.refs, start=1)
        )
        (self.root / self.source).write_text(
            "# Source\n\n## Findings\n\n| ID | Severity | Description |\n|---|---|---|\n"
            + findings
            + "\n\n## Expected effects\n\n| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            + effects
            + self.handoff(
                "operator", tuple(ref.split("#")[1] for ref in self.refs), "open"
            )
        )
        cards = "\n".join(
            f"### IMPL-{number}: Requirement {number}\n\n**Source:** `{ref}`\n"
            "\n#### Scope\n- Files: `src/path.py`\n"
            for number, ref in enumerate(self.refs, start=1)
        )
        (self.root / self.guide).write_text(
            f"# Implementation guide\n\n{self.package}\n\n## Cards\n\n"
            + cards
            + self.handoff(self.source, self.refs, "planned")
        )
        self.ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n" + fixtures.LEDGER
        )
        self.commit("sixteen source findings and delivery cards")

    @staticmethod
    def handoff(source: str, refs: tuple[str, ...], state: str) -> str:
        scope = ", ".join(f"`{ref}`" for ref in refs)
        return (
            f"\n\n## Handoff\n- Source: `{source}`\n- Scope: {scope}\n"
            f"- State: `{state}`\n- Evidence: `fixture`\n- Next: `none`\n"
        )

    def commit(self, message: str) -> None:
        fixtures.git(self.root, "add", "--all")
        fixtures.git(self.root, "commit", "-qm", message)

    def observe_arguments(self, iteration: int, previous: str | None = None):
        argv = [
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.ledger),
            "--iter",
            str(iteration),
            "--delivery-round",
            str(iteration),
            "--phase",
            "intake" if iteration == 0 else "verify-complete",
            "--guide",
            self.guide,
            "--round-cost",
            str(iteration),
            "--progress",
            "measured",
            "--gate",
            "none",
            "--terminator",
            "none",
        ]
        if previous is not None:
            argv += ["--previous", previous]
        if iteration == 0:
            for ref in self.refs:
                argv += ["--target-subset", ref]
        return argv

    def observe(self, iteration: int, previous: str | None = None):
        return fixtures.succeeds(self, *self.observe_arguments(iteration, previous))

    def test_a_guard_refusal_stops_the_row_only_in_a_document_of_this_cycle(
        self,
    ) -> None:
        initial = self.observe(0)
        fixtures.git(self.root, "update-ref", "-d", "HEAD")
        self.commit("retain initial measured observation")
        duplicate = self.root / "docs/audits/duplicate.md"
        duplicate.parent.mkdir(parents=True, exist_ok=True)
        row = "| OP-01 | medium | twice |\n"
        duplicate.write_text(
            "# Source\n\n## Findings\n\n| ID | Severity | Description |\n"
            f"|---|---|---|\n{row}{row}" + self.handoff("operator", ("OP-01",), "open")
        )
        self.commit("another cycle's report the guard refuses")
        arguments = self.observe_arguments(1, initial["snapshot"])
        before = self.ledger.read_bytes()
        self.assertEqual(0, fixtures.drive(*arguments)[0])
        self.assertNotEqual(before, self.ledger.read_bytes())
        self.ledger.write_bytes(before)
        fixtures.git(self.root, "clean", "--force", "-d", "--quiet")
        # The same row in the source report of this cycle is a contradiction of it.
        source = self.root / self.source
        text = source.read_text()
        found = next(line for line in text.splitlines() if line.startswith("| OP-01 |"))
        source.write_text(text.replace(found, f"{found}\n{found}", 1))
        fixtures.git(self.root, "add", "--all")
        fixtures.git(self.root, "commit", "--quiet", "--amend", "--no-edit")
        status, _, error = fixtures.drive(*arguments)
        self.assertEqual(
            (1, before, identity(self.source)),
            (status, self.ledger.read_bytes(), identity(error.split(": ")[2])),
        )

    def test_public_observe_closes_sixteen_to_zero_and_resume_allows_outcome(
        self,
    ) -> None:
        original_source = (self.root / self.source).read_bytes()
        initial = self.observe(0)
        self.assertEqual(
            "16d3b4b9aa9e57f8a073e2ce4b1cd9b67956d19a0d7170f83e46a52a1e69354e",
            initial["digest"],
        )
        self.assertEqual(
            (16, sorted(self.refs)), (initial["cardinality"], initial["refs"])
        )
        # The cycle opens with this row; the fixture's placeholder was never one.
        fixtures.git(self.root, "update-ref", "-d", "HEAD")
        self.commit("retain initial measured observation")
        (self.root / "src").mkdir()
        (self.root / "src/path.py").write_text("REQUIREMENTS = tuple(range(1, 17))\n")
        rows = "\n".join(
            f"| `{card}` | implemented | source change |" for card in self.cards
        )
        (self.root / self.impl).write_text(
            f"# Implementation report\n**Delivery round:** 1 of 50\n"
            f"**Source:** `{self.guide}`, `none`\n{self.package}\n\n"
            "## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + rows
            + self.handoff(self.guide, self.cards, "implemented")
        )
        self.commit("implement sixteen requirements")
        self.assertEqual(set(self.refs), set(subject.open_refs(self.root)))
        rows = "\n".join(
            f"| `{card}` | verified | independent observed requirement |"
            for card in self.cards
        )
        (self.root / self.verification).write_text(
            f"# Verification\n**Delivery round:** 1 of 50\n"
            f"**Source:** `{self.guide}`, `{self.impl}`, `none`\n{self.package}\n"
            "**Previous verification-chain head:** `none`\n"
            "## Global checks\n| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 16/16 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | PASS | See `## Holistic audit`; independent walk |\n\n"
            "## Holistic audit\nIndependent inspection found no remaining gap.\n\n"
            "## Protected independent admission\n\n```json\n"
            '{"fixture": "admission bytes are covered by the protected runtime tests"}\n'
            "```\n\n## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + rows
            + self.handoff(self.guide, self.cards, "verified")
        )
        pending_ledger = self.ledger.read_bytes()
        pending_snapshots = {
            path: path.read_bytes()
            for path in (self.root / subject.EVIDENCE_ROOT).rglob("*.json")
        }
        status, output, error = fixtures.drive(
            *self.observe_arguments(1, initial["snapshot"])
        )
        self.assertEqual((1, ""), (status, output))
        self.assertEqual(
            "round close blocked: observe: an observation is read only from a "
            "lifecycle corpus identical to HEAD; uncommitted: "
            + self.verification
            + "; "
            + next_step(subject.NEXT_COMMIT)
            + "\n",
            error,
        )
        self.assertEqual(pending_ledger, self.ledger.read_bytes())
        self.assertEqual(
            pending_snapshots,
            {
                path: path.read_bytes()
                for path in (self.root / subject.EVIDENCE_ROOT).rglob("*.json")
            },
        )
        self.commit("independent clean verification of all sixteen cards")
        # Only runtime-admission signature validation is isolated, as in the
        # existing resume fixtures. Git, source closure, CLI dispatch, ledger
        # reconstruction and every phase transition execute their real readers.
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            observed = self.observe(1, initial["snapshot"])
            self.assertEqual(
                (16, 0, sorted(self.refs), [], []),
                (
                    observed["previous_cardinality"],
                    observed["cardinality"],
                    observed["left"],
                    observed["entered"],
                    observed["refs"],
                ),
            )
            snapshot = self.root / observed["snapshot"]
            retained = json.loads(snapshot.read_text())
            self.assertEqual((0, []), (retained["cardinality"], retained["refs"]))
            before_retry = self.ledger.read_bytes()
            retained_bytes = snapshot.read_bytes()
            retried = self.observe(1, initial["snapshot"])
            self.assertEqual(observed["snapshot"], retried["snapshot"])
            self.assertEqual(before_retry, self.ledger.read_bytes())
            self.assertEqual(retained_bytes, snapshot.read_bytes())
            self.commit("retain confirmed zero observation")
            self.assertEqual(0, self.observe(1, initial["snapshot"])["cardinality"])
            resumed = fixtures.succeeds(
                self,
                "resume",
                "--root",
                str(self.root),
                "--guide",
                self.guide,
                "--verification",
                self.verification,
                "--ledger",
                str(self.ledger),
            )
        self.assertEqual(
            ("verify clean", None, 0, 1, 1, [], []),
            (
                resumed["phase"],
                resumed["stop_reason"],
                resumed["open_set_cardinality"],
                resumed["spent_rounds"],
                resumed["completed_current_rounds"],
                resumed["dirty"],
                resumed["open_target_ivs"],
            ),
        )
        self.assertEqual(sorted(self.cards), resumed["verified"])
        self.assertEqual(original_source, (self.root / self.source).read_bytes())
        self.assertEqual([identity(self.source)], resumed["outcome_pending"])
        self.assertEqual(
            "after the committed post-verification O(n) observation, launch "
            f"/outcome-review {self.source} {self.verification} with wave_driver.py "
            "launch-outcome --collection <each close-round collect.json of --guide's "
            "own waves> --collection <launch-verify collect-final.json>",
            resumed["next_action"],
        )


if __name__ == "__main__":
    unittest.main()
