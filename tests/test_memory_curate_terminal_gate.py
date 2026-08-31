"""Executable contract fixtures for memory-curate's terminal disposition."""

from __future__ import annotations

import unittest
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "memory-curate" / "SKILL.md"
SKILL = SKILL_PATH.read_text(encoding="utf-8")

COMPLETE = "Terminal disposition: complete — no operator decision"
BLOCKED = "Terminal disposition: BLOCKED — unresolved operator gate"
TERMINAL_MARKERS = (COMPLETE, BLOCKED)
TERMINAL_HEADING = "## Phase 6 — terminal disposition"
DELETION_HEADING = "## Deletion — the one narrow exception"


@dataclass(frozen=True)
class Proposal:
    identifier: str
    kind: str
    action: str
    question: str
    paths: tuple[str, ...]


@dataclass(frozen=True)
class CurationFixture:
    name: str
    proposals: tuple[Proposal, ...]
    same_conversation: bool = False
    consented_paths: tuple[str, ...] = ()
    newer_side_looks_obvious: bool = False


EMPTY = CurationFixture("empty", ())
ONE = CurationFixture(
    "one proposal",
    (
        Proposal(
            "P-1",
            "consolidation",
            "merge the older note into the newer note",
            "Should the older note be merged into the newer note?",
            (
                "AI/Sessions/2026-08-01-0900-codex-old.md",
                "AI/Sessions/2026-08-02-0900-codex-new.md",
            ),
        ),
    ),
)
SEVERAL = CurationFixture(
    "several proposals",
    (
        ONE.proposals[0],
        Proposal(
            "P-2",
            "stale-fact",
            "route the obsolete host fact to AI/Environment.md",
            "Should the obsolete host fact be replaced in its canonical home?",
            ("AI/Sessions/2026-08-03-0900-codex-host.md", "AI/Environment.md"),
        ),
        Proposal(
            "P-3",
            "deletion",
            "delete the exact two notes after the required confirmation",
            "Should these exact two notes be deleted?",
            (
                "AI/Sessions/2026-08-04-0900-codex-a.md",
                "AI/Sessions/2026-08-04-0905-codex-b.md",
            ),
        ),
    ),
)
CONTRADICTION = CurationFixture(
    "obvious newer contradiction",
    (
        Proposal(
            "P-4",
            "contradiction",
            "choose which dated claim belongs in the canonical home",
            "Which of these contradictory claims should be canonical?",
            (
                "AI/Sessions/2026-08-05-0900-codex-old-claim.md",
                "AI/Sessions/2026-08-06-0900-codex-new-claim.md",
                "AI/Current-State.md",
            ),
        ),
    ),
    newer_side_looks_obvious=True,
)
DELETION_WITHOUT_CONSENT = CurationFixture(
    "deletion without same-conversation consent",
    (
        Proposal(
            "P-5",
            "deletion",
            "delete the exact note after confirmation",
            "Should this exact note be deleted?",
            (
                "AI/Sessions/2026-08-07-0900-codex-delete-me.md",
                "AI/Sessions/2026-08-07-0905-codex-delete-me-too.md",
            ),
        ),
    ),
)
DELETION_WITH_PRIOR_CONSENT = CurationFixture(
    "deletion with prior-run consent",
    DELETION_WITHOUT_CONSENT.proposals,
    same_conversation=False,
    consented_paths=DELETION_WITHOUT_CONSENT.proposals[0].paths,
)
DELETION_WITH_SAME_CONVERSATION_CONSENT = CurationFixture(
    "deletion with same-conversation exact-list consent",
    DELETION_WITHOUT_CONSENT.proposals,
    same_conversation=True,
    consented_paths=DELETION_WITHOUT_CONSENT.proposals[0].paths,
)
DELETION_WITH_PARTIAL_CONSENT = CurationFixture(
    "deletion with partial-list consent",
    DELETION_WITHOUT_CONSENT.proposals,
    same_conversation=True,
    consented_paths=(DELETION_WITHOUT_CONSENT.proposals[0].paths[0],),
)


def terminal_section(skill: str) -> str:
    """Return Phase 6 without allowing a later section to satisfy its checks."""
    return skill.split(TERMINAL_HEADING, 1)[1].split(DELETION_HEADING, 1)[0]


def branch(section: str, heading: str, next_heading: str) -> str:
    return section.split(heading, 1)[1].split(next_heading, 1)[0]


def branch_markers(text: str) -> list[str]:
    return [
        line.strip() for line in text.splitlines() if line.strip() in TERMINAL_MARKERS
    ]


def guide_me_payload(proposal: Proposal) -> str:
    paths = "; ".join(proposal.paths)
    return (
        f"`guide-me` input: memory-curate/{proposal.identifier}; "
        f"question: {proposal.question}; paths: {paths}"
    )


def has_exact_deletion_consent(fixture: CurationFixture) -> bool:
    """Preserve the deletion exception's same-run, exact-list boundary."""
    proposal = fixture.proposals[0]
    return (
        proposal.kind == "deletion"
        and fixture.same_conversation
        and fixture.consented_paths == proposal.paths
    )


def materialize_terminal_output(fixture: CurationFixture) -> str:
    """Model the two legal output shapes against concrete proposal fixtures."""
    if not fixture.proposals:
        return COMPLETE
    rows = [BLOCKED]
    rows.extend(
        " | ".join(
            (
                proposal.identifier,
                f"{proposal.kind}: {proposal.action}",
                proposal.question,
                "; ".join(proposal.paths),
                guide_me_payload(proposal),
            )
        )
        for proposal in fixture.proposals
    )
    return "\n".join(rows)


def contract_defects(skill: str, fixture: CurationFixture) -> set[str]:
    """Read the legal branch shape and return named defects for one fixture."""
    defects: set[str] = set()
    if TERMINAL_HEADING not in skill or DELETION_HEADING not in skill:
        return {"terminal-section-missing"}

    section = terminal_section(skill)
    no_proposal = branch(
        section, "### No actionable proposal", "### One or more actionable proposals"
    )
    proposal_branch = section.split("### One or more actionable proposals", 1)[1]
    if branch_markers(no_proposal) != [COMPLETE]:
        defects.add("no-proposal-branch-shape")
    if branch_markers(proposal_branch) != [BLOCKED]:
        defects.add("proposal-branch-shape")
    expected = COMPLETE if not fixture.proposals else BLOCKED
    actual_branch = no_proposal if not fixture.proposals else proposal_branch
    if branch_markers(actual_branch) != [expected]:
        defects.add("terminal-state-shape")

    if fixture.proposals:
        for field in (
            "Proposal ID",
            "Exact proposal and choice",
            "Decision reason and evidence",
            "Affected paths (exact, enumerated)",
            "Next `guide-me` input",
            "canonical-memory edit",
        ):
            if field not in proposal_branch:
                defects.add(f"missing-{field}")
    return defects


class MemoryCurateTerminalGateTests(unittest.TestCase):
    def test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker(self) -> None:
        fixtures = (EMPTY, ONE, SEVERAL)
        for fixture in fixtures:
            with self.subTest(fixture=fixture.name):
                output = materialize_terminal_output(fixture)
                markers = [marker for marker in TERMINAL_MARKERS if marker in output]
                self.assertEqual(
                    markers,
                    [COMPLETE if not fixture.proposals else BLOCKED],
                )
                self.assertEqual(contract_defects(SKILL, fixture), set())

    def test_blocked_payload_names_every_proposal_path_and_guide_me_input(self) -> None:
        """Bind the blocked payload to the shipped contract, not the test's own build.

        The row shape (column names, order, and count) is read from ``SKILL``'s own
        template row rather than assumed, and every fixture must also satisfy
        ``contract_defects`` — which is what makes deleting the shipped ``BLOCKED``
        marker redden this test instead of only its sibling.
        """
        section = terminal_section(SKILL)
        proposal_branch = section.split("### One or more actionable proposals", 1)[1]
        header_line = next(
            line
            for line in proposal_branch.splitlines()
            if line.strip().startswith("| Proposal ID")
        )
        header_columns = [
            cell.strip() for cell in header_line.strip().strip("|").split("|")
        ]
        self.assertEqual(
            header_columns,
            [
                "Proposal ID",
                "Exact proposal and choice",
                "Decision reason and evidence",
                "Affected paths (exact, enumerated)",
                "Next `guide-me` input",
            ],
        )
        for fixture in (ONE, SEVERAL):
            self.assertEqual(contract_defects(SKILL, fixture), set())
            output = materialize_terminal_output(fixture)
            for proposal in fixture.proposals:
                with self.subTest(fixture=fixture.name, proposal=proposal.identifier):
                    row = next(
                        line
                        for line in output.splitlines()
                        if line.startswith(f"{proposal.identifier} | ")
                    )
                    columns = [cell.strip() for cell in row.split(" | ")]
                    self.assertEqual(len(columns), len(header_columns))
                    by_column = dict(zip(header_columns, columns, strict=True))
                    self.assertEqual(by_column["Proposal ID"], proposal.identifier)
                    self.assertEqual(
                        by_column["Exact proposal and choice"],
                        f"{proposal.kind}: {proposal.action}",
                    )
                    self.assertEqual(
                        by_column["Decision reason and evidence"],
                        proposal.question,
                    )
                    for path in proposal.paths:
                        self.assertIn(
                            path,
                            by_column["Affected paths (exact, enumerated)"],
                        )
                    self.assertEqual(
                        by_column["Next `guide-me` input"],
                        guide_me_payload(proposal),
                    )
            self.assertEqual(output.count(BLOCKED), 1)
            self.assertNotIn(COMPLETE, output)

    def test_contradiction_remains_blocked_when_newer_side_looks_obvious(self) -> None:
        self.assertTrue(CONTRADICTION.newer_side_looks_obvious)
        self.assertEqual(
            [
                marker
                for marker in TERMINAL_MARKERS
                if marker in materialize_terminal_output(CONTRADICTION)
            ],
            [BLOCKED],
        )
        section = terminal_section(SKILL)
        self.assertIn("apparently newer date", section)
        self.assertIn("never discharges this gate", section)

    def test_deletion_consent_is_same_conversation_and_exact_list(self) -> None:
        self.assertFalse(has_exact_deletion_consent(DELETION_WITHOUT_CONSENT))
        self.assertFalse(has_exact_deletion_consent(DELETION_WITH_PRIOR_CONSENT))
        self.assertTrue(
            has_exact_deletion_consent(DELETION_WITH_SAME_CONVERSATION_CONSENT)
        )
        self.assertFalse(has_exact_deletion_consent(DELETION_WITH_PARTIAL_CONSENT))
        for fixture in (
            DELETION_WITHOUT_CONSENT,
            DELETION_WITH_PRIOR_CONSENT,
            DELETION_WITH_SAME_CONVERSATION_CONSENT,
            DELETION_WITH_PARTIAL_CONSENT,
        ):
            with self.subTest(fixture=fixture.name):
                self.assertEqual(
                    [
                        marker
                        for marker in TERMINAL_MARKERS
                        if marker in materialize_terminal_output(fixture)
                    ],
                    [BLOCKED],
                )
        deletion = DELETION_WITHOUT_CONSENT.proposals[0]
        self.assertEqual(DELETION_WITH_PRIOR_CONSENT.consented_paths, deletion.paths)
        deletion_section = SKILL.split(DELETION_HEADING, 1)[1]
        self.assertIn("same conversation", deletion_section)
        self.assertIn("exact list", deletion_section)
        self.assertIn("per-run and per-list", deletion_section)

    def test_removing_the_unresolved_gate_branch_reddens_a_proposal_fixture(
        self,
    ) -> None:
        mutated = SKILL.replace(BLOCKED, "Terminal disposition: proposal pending", 1)
        self.assertEqual(
            contract_defects(mutated, ONE),
            {"proposal-branch-shape", "terminal-state-shape"},
        )

    def test_terminal_contract_has_no_apply_route_and_empty_run_has_no_gate(
        self,
    ) -> None:
        section = terminal_section(SKILL)
        self.assertIn("fabricate an operator gate", section)
        self.assertIn("Do not apply a proposal during this curation run", SKILL)
        self.assertIn("do not write any proposed\ncanonical-memory edit", section)
        self.assertIn("exactly one of the two terminal markers", section)
        self.assertNotIn("## Apply", SKILL)


if __name__ == "__main__":
    unittest.main()
