"""Executable contract fixtures for memory-curate's terminal disposition."""

from __future__ import annotations

import re
import unittest
from dataclasses import dataclass
from pathlib import Path

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject


ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "memory-curate" / "SKILL.md"
SKILL = SKILL_PATH.read_text(encoding="utf-8")
BRAIN_MEMORY_PATH = ROOT / "brain-memory" / "SKILL.md"
BRAIN_MEMORY = BRAIN_MEMORY_PATH.read_text(encoding="utf-8")

REFRESH_HEADING = "### The deterministic refresh is separately runnable"
INDEX_HEADING = "## Phase 1 — the index"
JUDGEMENT_HEADING = "## Phase 2 — duplicates and superseded content"
DERIVED_SLICE_HEADINGS = ("## Recent",)
CONFIG_PATH = re.compile(r"[\w.-]+/config\.json")
FORBIDDEN_WRITE_DIRECTORIES = ("Drafts/", "Quicknotes/", "Dashboards/")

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


def refresh_section(skill: str) -> str:
    """Return the refresh half without letting a judgement phase satisfy it."""
    if REFRESH_HEADING not in skill:
        return ""
    return skill.split(REFRESH_HEADING, 1)[1].split(JUDGEMENT_HEADING, 1)[0]


def refresh_defects(skill: str) -> set[str]:
    """Name the ways the deterministic half stops being separately runnable."""
    defects: set[str] = set()
    if INDEX_HEADING not in skill or JUDGEMENT_HEADING not in skill:
        return {"phase-headings-missing"}
    index_half = skill.split(INDEX_HEADING, 1)[1].split(JUDGEMENT_HEADING, 1)[0]
    if REFRESH_HEADING not in index_half:
        return {"refresh-not-separately-runnable"}
    section = refresh_section(skill)
    if "without Phases 2–5" not in section:
        defects.add("refresh-coupled-to-judgement")
    if "reaches no judgement" not in section:
        defects.add("refresh-judgement-boundary-missing")
    if "writes exactly one path" not in section or "nothing else" not in section:
        defects.add("refresh-write-scope-missing")
    if "`AI/Sessions/__index.md`" not in section:
        defects.add("refresh-write-path-missing")
    for heading in DERIVED_SLICE_HEADINGS:
        if f"`{heading}`" not in index_half:
            defects.add(f"missing-derived-slice-{heading}")
    if "never a second store" not in index_half:
        defects.add("second-authority-store-unguarded")
    return defects


def recall_defects(brain_memory: str) -> set[str]:
    """Name the read-path guarantees IMPL-50 put in ``brain-memory``."""
    defects: set[str] = set()
    if "Never load `AI/Sessions/__index.md` whole." not in brain_memory:
        defects.add("unconditional-full-index-read")
    lookup = brain_memory.split("**Order of lookup", 1)[-1].split(
        "### Startup routing table", 1
    )[0]
    if "*before* retrieval" not in lookup:
        defects.add("freshness-check-not-before-retrieval")
    if "bounded query slice" not in lookup:
        defects.add("bounded-slice-missing")
    if "lexical search" not in lookup:
        defects.add("lexical-fallback-missing")
    if "Supersession is read in both directions." not in brain_memory:
        defects.add("reverse-supersession-missing")
    if "labelled as superseded" not in brain_memory:
        defects.add("superseded-label-missing")
    if "Compare `snapshot_date` against `updated:`" not in lookup:
        defects.add("snapshot-date-comparison-missing")
    for required, defect in (
        ('setup/doctor.sh" --retrieve', "public-retrieval-missing"),
        ("--max-results 5 --max-bytes 12000", "retrieval-bounds-missing"),
        ("`active_answers`", "active-answer-set-missing"),
        ("`excluded_superseded`", "superseded-evidence-set-missing"),
        ("labels unavailable provenance", "unresolved-provenance-label-missing"),
    ):
        if required not in lookup:
            defects.add(defect)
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


class DeterministicRefreshSeparabilityTests(unittest.TestCase):
    def test_refresh_half_is_separately_runnable_from_consolidation(self) -> None:
        self.assertEqual(refresh_defects(SKILL), set())
        section = refresh_section(SKILL)
        self.assertIn("without Phases 2–5", section)
        self.assertIn("never entered implicitly", section)

    def test_standalone_phase_one_names_the_doctor_entry_point(self) -> None:
        section = refresh_section(SKILL)
        self.assertIn("`brain-memory/setup/doctor.sh --refresh-index`", section)
        self.assertIn("`--if-stale`", section)
        self.assertIn("`--dry-run`", section)
        self.assertIn("It then goes straight to Phase 6", section)

    def test_recoupling_the_refresh_to_consolidation_reddens_the_contract(self) -> None:
        recoupled = SKILL.replace(REFRESH_HEADING, "#### A step of consolidation", 1)
        self.assertEqual(
            refresh_defects(recoupled), {"refresh-not-separately-runnable"}
        )
        without_boundary = SKILL.replace("without Phases 2–5", "with Phases 2–5", 1)
        self.assertIn("refresh-coupled-to-judgement", refresh_defects(without_boundary))

    def test_refresh_writes_only_the_derived_index_and_nothing_else(self) -> None:
        section = refresh_section(SKILL)
        self.assertIn("writes exactly one path", section)
        self.assertIn("`AI/Sessions/__index.md`", section)
        self.assertIn("nothing outside `AI/Sessions/`", section)
        for directory in FORBIDDEN_WRITE_DIRECTORIES:
            self.assertIn(directory, SKILL)
            self.assertNotIn(f"write to `{directory}", section)
        self.assertIn("never write to any of them", SKILL)
        widened = SKILL.replace(
            "writes exactly one path", "writes the paths it needs", 1
        )
        self.assertIn("refresh-write-scope-missing", refresh_defects(widened))

    def test_derived_slices_stay_derived_and_add_no_second_store(self) -> None:
        index_half = SKILL.split(INDEX_HEADING, 1)[1].split(JUDGEMENT_HEADING, 1)[0]
        for heading in DERIVED_SLICE_HEADINGS:
            self.assertIn(f"`{heading}`", index_half)
        self.assertIn("derived from the rows", index_half)
        self.assertIn("never a second store", index_half)
        forked = SKILL.replace("never a second store", "a second store", 1)
        self.assertIn("second-authority-store-unguarded", refresh_defects(forked))

    def test_proposal_only_write_path_is_unchanged_by_the_split(self) -> None:
        self.assertIn("Do not apply a proposal during this curation run", SKILL)
        self.assertIn("only ever reports that curation is due", SKILL)
        self.assertIn("the write path may notice, only a person", SKILL)


class BrainMemoryReadPathTests(unittest.TestCase):
    def test_read_path_never_loads_the_whole_index_unconditionally(self) -> None:
        self.assertEqual(recall_defects(BRAIN_MEMORY), set())

    def test_restoring_the_full_index_read_reddens_the_contract(self) -> None:
        restored = BRAIN_MEMORY.replace(
            "**Never load `AI/Sessions/__index.md` whole.**",
            "read `AI/Sessions/__index.md` when it exists,",
            1,
        )
        self.assertIn("unconditional-full-index-read", recall_defects(restored))

    def test_moving_the_freshness_check_behind_retrieval_reddens(self) -> None:
        moved = BRAIN_MEMORY.replace("*before* retrieval", "after retrieval", 1)
        self.assertIn("freshness-check-not-before-retrieval", recall_defects(moved))

    def test_lag_threshold_is_stated_once_and_reused(self) -> None:
        self.assertEqual(BRAIN_MEMORY.count("gap of 25 notes or more"), 1)
        self.assertIn(
            "rather than defining a second one",
            BRAIN_MEMORY,
        )

    def test_reverse_supersession_labels_and_never_suppresses(self) -> None:
        self.assertIn("Supersession is read in both directions.", BRAIN_MEMORY)
        self.assertIn("never suppressed", BRAIN_MEMORY)
        dropped = BRAIN_MEMORY.replace(
            "Supersession is read in both directions.", "", 1
        )
        self.assertIn("reverse-supersession-missing", recall_defects(dropped))

    def test_snapshot_date_is_compared_against_updated_with_a_consequence(self) -> None:
        self.assertIn("Compare `snapshot_date` against `updated:`", BRAIN_MEMORY)
        self.assertIn("read its content as of `snapshot_date`", BRAIN_MEMORY)
        dropped = BRAIN_MEMORY.replace(
            "Compare `snapshot_date` against `updated:`", "check `snapshot_date`", 1
        )
        self.assertIn("snapshot-date-comparison-missing", recall_defects(dropped))

    def test_public_projection_is_bounded_and_keeps_superseded_evidence_separate(
        self,
    ) -> None:
        self.assertEqual(recall_defects(BRAIN_MEMORY), set())
        for required in (
            'setup/doctor.sh" --retrieve',
            "--max-results 5 --max-bytes 12000",
            "`active_answers`",
            "`excluded_superseded`",
            "labels unavailable provenance",
        ):
            with self.subTest(required=required):
                self.assertIn(required, BRAIN_MEMORY)

    def test_memory_curate_uses_the_safe_parser_without_a_second_store(self) -> None:
        index_half = SKILL.split(INDEX_HEADING, 1)[1].split(JUDGEMENT_HEADING, 1)[0]
        for required in (
            "brain-memory/setup/session_quality.py",
            "Block and flow YAML",
            "duplicate keys",
            "reported by exact path",
            "persists no cache",
            "never upgrades a delivery claim to verified",
        ):
            with self.subTest(required=required):
                self.assertIn(required, index_half)


def config_paths(text: str) -> set[str]:
    return set(CONFIG_PATH.findall(text))


class VaultResolutionPointerTests(unittest.TestCase):
    RESOLVE = BRAIN_MEMORY.split("## Resolve the local vault first", 1)[1].split(
        "\n## ", 1
    )[0]

    def test_memory_curate_names_no_config_brain_memory_does_not_read(self) -> None:
        self.assertEqual(config_paths(SKILL) - config_paths(self.RESOLVE), set())

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_snapshot_comparison_binds_only_while_the_field_exists(self) -> None:
        lookup = BRAIN_MEMORY.split("**Order of lookup", 1)[1].split(
            "### Startup routing table", 1
        )[0]
        self.assertIn(
            "Compare `snapshot_date` against `updated:` when the frontmatter still carries it, before treating Current State as current",
            lookup,
        )

    def test_the_readme_names_no_config_brain_memory_does_not_read(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        section = readme.split("## Shared brain memory", 1)[1].split("\n## ", 1)[0]
        self.assertEqual(config_paths(section) - config_paths(self.RESOLVE), set())


if __name__ == "__main__":
    unittest.main()
