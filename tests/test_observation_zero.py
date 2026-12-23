"""A measured empty open set survives the public observation/resume boundary."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from tests import test_round_close as fixtures
from tools import round_close as subject
from tools.refusal_route import next_step


OPEN_HEADER = (
    "| State | Emitted | Severity | Finding | Evidence |\n|---|---|---|---|---|\n"
)
OPEN_REF = "docs/audits/source.md#OP-01"
OPEN_ROW = f"| planned | unknown | medium | `{OPEN_REF}` | one guide |\n"


class OpenFindingReaderTests(unittest.TestCase):
    """Zero is a checked guard result, never a parsing or command failure."""

    def readers(self):
        return (subject.open_refs, subject._open_refs_or_empty)

    def test_both_readers_accept_confirmed_zero_with_existing_findings(self) -> None:
        for reader in self.readers():
            with (
                self.subTest(reader=reader.__name__),
                patch.object(
                    subject,
                    "run_step",
                    return_value="open findings: 0 / 16\n" + OPEN_HEADER,
                ),
            ):
                self.assertEqual((), reader(Path("unused")))

    def test_both_readers_preserve_an_open_identity(self) -> None:
        for reader in self.readers():
            with (
                self.subTest(reader=reader.__name__),
                patch.object(
                    subject,
                    "run_step",
                    return_value="open findings: 1 / 16\n" + OPEN_HEADER + OPEN_ROW,
                ),
            ):
                self.assertEqual((OPEN_REF,), reader(Path("unused")))

    def test_an_unsuccessful_guard_command_is_never_an_empty_set(self) -> None:
        for reader in self.readers():
            with (
                self.subTest(reader=reader.__name__),
                patch.object(
                    subject,
                    "run_step",
                    side_effect=subject.RoundCloseError(
                        "observe/open: exit 1: bad source"
                    ),
                ),
                self.assertRaises(subject.RoundCloseError) as refused,
            ):
                reader(Path("unused"))
            self.assertEqual("observe/open: exit 1: bad source", str(refused.exception))

    def test_unproven_or_inconsistent_guard_output_is_refused_by_both_readers(
        self,
    ) -> None:
        malformed = {
            "empty stdout": "",
            "garbled stdout": "unexpected output\n",
            "missing summary": OPEN_HEADER + OPEN_ROW,
            "no source findings": "open findings: 0 / 0\n" + OPEN_HEADER,
            "missing table header": "open findings: 0 / 16\n",
            "changed table format": "open findings: 0 / 16\n| Finding | Status |\n|---|---|\n",
            "duplicate summaries": "open findings: 0 / 16\n" * 2 + OPEN_HEADER,
            "more open than total": "open findings: 1 / 0\n" + OPEN_HEADER + OPEN_ROW,
            "missing open row": "open findings: 1 / 16\n" + OPEN_HEADER,
            "row contradicts zero": "open findings: 0 / 16\n" + OPEN_HEADER + OPEN_ROW,
            "duplicate ref": "open findings: 2 / 16\n" + OPEN_HEADER + OPEN_ROW * 2,
            "unparseable finding cell": "open findings: 1 / 16\n"
            + OPEN_HEADER
            + "| planned | unknown | medium | broken-ref | one guide |\n",
            "missing evidence column": "open findings: 1 / 16\n"
            + OPEN_HEADER
            + f"| planned | unknown | medium | `{OPEN_REF}` |\n",
            "unexpected extra column": "open findings: 1 / 16\n"
            + OPEN_HEADER
            + f"| planned | unknown | medium | `{OPEN_REF}` | one guide | extra |\n",
            "zero with oldest-open footer": "open findings: 0 / 16\n"
            + OPEN_HEADER
            + "oldest open: 2026-01-01; newest: 2026-01-01; emitted on 1 distinct days\n",
            "garbled footer": "open findings: 0 / 16\n"
            + OPEN_HEADER
            + "already closed: nonsense\n",
            "all open with closed footer": "open findings: 1 / 1\n"
            + OPEN_HEADER
            + OPEN_ROW
            + "already closed: oldest closed 2026-01-01; newest: 2026-01-01; closed on 1 distinct days\n",
            "duplicate footer": "open findings: 0 / 16\n"
            + OPEN_HEADER
            + "already closed: oldest closed 2026-01-01; newest: 2026-01-01; closed on 1 distinct days\n"
            * 2,
        }
        for name, stdout in malformed.items():
            for reader in self.readers():
                with (
                    self.subTest(case=name, reader=reader.__name__),
                    patch.object(subject, "run_step", return_value=stdout),
                    self.assertRaises(subject.RoundCloseError),
                ):
                    reader(Path("unused"))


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

    def test_public_observe_closes_sixteen_to_zero_and_resume_allows_outcome(
        self,
    ) -> None:
        original_source = (self.root / self.source).read_bytes()
        initial = self.observe(0)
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
            retained = json.loads(Path(observed["snapshot"]).read_text())
            self.assertEqual((0, []), (retained["cardinality"], retained["refs"]))
            before_retry = self.ledger.read_bytes()
            retained_bytes = Path(observed["snapshot"]).read_bytes()
            retried = self.observe(1, initial["snapshot"])
            self.assertEqual(observed["snapshot"], retried["snapshot"])
            self.assertEqual(before_retry, self.ledger.read_bytes())
            self.assertEqual(retained_bytes, Path(retried["snapshot"]).read_bytes())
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
            machine, _ = subject.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=self.verification,
                ledger=self.ledger,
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
        machine.enter_outcome()
        self.assertEqual("outcome", str(machine.phase))


if __name__ == "__main__":
    unittest.main()
