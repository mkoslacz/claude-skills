"""Contract coverage for `impl-guide`'s hygiene as a planning *run*.

Four of the five cards behind this file share one root cause: `impl-guide` was
specified as a pure planner, so every point at which the planning run itself
produces knowledge or identity — an observation, an artifact name, a content
digest — was left to improvisation.  The fifth, IMPL-10, is different: two
skills disagreeing about what a hypothesis belongs to.

Prose is the implementation here, so exact-string assertions are the only
executable check available for most of it.  Where the document states something
*computable* — a filename length, a digest formula — these tests recompute it
from the document instead of asserting that a claim exists.  A stated convention
whose own author cannot reproduce it is worse than none: that is precisely how
this repository came to hold three incompatible digest conventions.

Markdown assertions run against whitespace-normalized text
(:func:`normalized`), because a re-wrapped paragraph is not a contract change.
Headings, fenced blocks and step numbering are matched raw, and the tests that
do so say why.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from lineage.active_planning import ACTIVE_PLANNING_PRODUCERS
from lineage.model import (
    CASE_OPENING_ARTIFACT_TYPES,
    OBSERVING_RUN_TYPES,
    canonical_json,
    sha256,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = "impl-guide/SKILL.md"
PIPELINE_NOTES_PATH = "docs/pipeline-notes.md"
PIPELINE_NOTES_ANCHOR = (
    "[docs/pipeline-notes.md](../docs/pipeline-notes.md#review-skill-design-decisions)"
)


def normalized(text: str) -> str:
    """Collapse every run of whitespace so a re-wrap is not a contract change."""

    return " ".join(text.split())


def read_repository_file(relative_path: str) -> str:
    return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")


def fenced_block_after(raw: str, heading: str) -> str:
    """The first fenced block following `heading`, without its fences.

    Card and header *shapes* are asserted against the template itself rather
    than against the surrounding prose, so a field that moves out of the
    template fails even if the prose still mentions it.
    """

    start = raw.index(heading)
    fence = re.compile(r"^```[a-z]*\n(.*?)^```", re.DOTALL | re.MULTILINE)
    match = fence.search(raw, start)
    if match is None:  # pragma: no cover - only reachable on a broken document
        raise AssertionError(f"{SKILL_PATH}: no fenced block after {heading!r}")
    return match.group(1)


class SkillTextAssertions(unittest.TestCase):
    """`assertIn` against a whole SKILL.md dumps the file into the failure.

    These report only what was looked for and where, so a dropped sentence
    produces a readable failure rather than tens of kilobytes of prose.
    """

    def setUp(self) -> None:
        self.raw = read_repository_file(SKILL_PATH)
        self.text = normalized(self.raw)

    def assert_states(self, fragment: str, explanation: str) -> None:
        self.assertTrue(
            fragment in self.text, f"{SKILL_PATH}: {explanation}\nmissing: {fragment}"
        )

    def assert_silent_on(self, fragment: str, explanation: str) -> None:
        self.assertFalse(
            fragment in self.text, f"{SKILL_PATH}: {explanation}\nfound: {fragment}"
        )


class PlanningRunObservationRouteTests(SkillTextAssertions):
    """IMPL-2 — what a planning run observes has exactly one route onto the graph.

    A `guide` cannot open a case, and that refusal is correct: a plan states
    intent nobody observed against code.  The behaviour is already covered by
    `test_lineage_v4_findings_ingress.py`; what was missing was any instruction
    telling the planning run where its observations go instead.
    """

    def test_the_receiving_run_is_named(self) -> None:
        self.assert_states(
            "**Hand them to a named observing run.** The receiving run is the "
            "**scoped review the routing preflight already authorizes**",
            "no longer names the run that receives a planning run's observations",
        )

    def test_the_required_structure_is_a_findings_table_row(self) -> None:
        self.assert_states(
            "Reproduce each Step 6 observation **verbatim as a row in that "
            "review's findings table**, under `Type | Severity | Location | "
            "Problem | Recommendation`.",
            "no longer states the structure the ingress can actually read",
        )

    def test_prose_is_named_as_the_thing_that_does_not_carry(self) -> None:
        # The failure this instruction exists to prevent is not "nobody wrote it
        # down" — it is "somebody wrote it down in a paragraph".
        self.assert_states(
            "so an observation left in a `Next step` paragraph, a "
            "recommendation, or a bullet list reaches no case",
            "no longer says which shapes silently fail to carry a finding",
        )

    def test_the_rejected_option_is_recorded_with_its_reason(self) -> None:
        """The design-decision record moved to `docs/pipeline-notes.md`.

        It is rationale, not procedure — a planning run needs the boundary, not
        the argument that produced it. Both halves are re-anchored in the notes
        so the reason cannot be lost, and the skill's own pointer is asserted
        below rather than assumed.
        """

        notes = normalized(read_repository_file(PIPELINE_NOTES_PATH))
        self.assertIn(
            "**Rejected: giving the planning run its own observing artifact type.**",
            notes,
        )
        self.assertIn(
            "it would put a run that writes no code into "
            "`CASE_OPENING_ARTIFACT_TYPES`, and the boundary that a plan is not "
            "an observation is the one thing that contract cannot afford to blur",
            notes,
        )
        self.assertIn(
            "**What was taken instead is `proposal`, the operator's own entry point.**",
            notes,
        )

    def test_the_skill_disclaims_changing_the_case_opening_set(self) -> None:
        self.assert_states(
            "**`guide` is absent from `CASE_OPENING_ARTIFACT_TYPES` and "
            "`planning` is absent from `OBSERVING_RUN_TYPES`, and this skill "
            "changes neither.**",
            "no longer states which part of the case-opening set is left alone",
        )
        self.assert_states(
            PIPELINE_NOTES_ANCHOR,
            "keeps the boundary but drops the pointer to why it was drawn",
        )

    def test_a_plan_can_never_become_its_own_observation(self) -> None:
        # The executable half of the card's DoD, asserted as the invariant
        # rather than as a snapshot of the set.  Equality here pinned an
        # incidental membership list and fired on `proposal`, an
        # operator-authored source artifact that is not a plan at all; the thing
        # actually worth protecting is that a *plan* never becomes evidence for
        # itself.  Absence is the right shape, per this repository's own rule
        # that a fix naming its sites will be incomplete.
        self.assertNotIn(
            "guide",
            CASE_OPENING_ARTIFACT_TYPES,
            "a guide can now open a case; the boundary that a plan is not an "
            "observation is blurred, and impl-guide/SKILL.md records that "
            "option as rejected",
        )
        self.assertNotIn(
            "merged_review",
            CASE_OPENING_ARTIFACT_TYPES,
            "a merged review can now open a case; it is presentation over "
            "observations that already have cases",
        )
        self.assertNotIn(
            "planning",
            OBSERVING_RUN_TYPES,
            "a planning run can now carry an observation; a run that writes no "
            "code observed nothing",
        )

    def test_every_case_opening_type_names_a_document_somebody_finalized(self) -> None:
        # The counterpart guard: the set may grow, but only with a type whose
        # artifact is real finalized bytes bound to a snapshot.  Anything added
        # here without an ingress that hashes an artifact file would reintroduce
        # exactly the caseless-case the rejection above exists to prevent.
        self.assertEqual(
            frozenset(
                {
                    "review",
                    "verification_report",
                    "implementation_report",
                    "proposal",
                }
            ),
            CASE_OPENING_ARTIFACT_TYPES,
            "the case-opening set changed; every member must be a document "
            "finalized outside the graph and hashed at ingress, so add the new "
            "type here only together with an ingress that binds its bytes",
        )


class AttemptGroupHypothesisContractTests(SkillTextAssertions):
    """IMPL-10 — the hypothesis is a property of the attempt, not of the card.

    `start-impl` opens one attempt per repair strategy and
    `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares digests across attempts
    sharing any case.  A guide emitting one hypothesis per card therefore emits
    values no attempt can consume, which is what happened: thirteen per-card
    digests went unused and the executing run wrote seven of its own.
    """

    def test_the_card_template_carries_no_hypothesis(self) -> None:
        card = fenced_block_after(self.raw, "## IMPLEMENTATION CARD FORMAT")

        self.assertIn("**Case ID:** {case_id}", card)
        self.assertNotIn(
            "Hypothesis",
            card,
            "the card template carries a hypothesis again — attempts are per "
            "repair strategy, so a per-card hypothesis is unusable by design",
        )

    def test_the_attempt_group_header_carries_the_kind_specific_strategy_instead(
        self,
    ) -> None:
        header = fenced_block_after(self.raw, "## ATTEMPT GROUP HEADER FORMAT")
        defect, marker, capability = header.partition(
            "### Capability-only attempt group"
        )

        self.assertTrue(marker, "the capability attempt header is missing")

        for field in (
            "**Attempt:** {attempt_id}",
            "**Hypothesis ID:** {hypothesis_id} — {hypothesis_digest}",
            "**Root cause digest:** {root_cause_digest}",
            "**Hypothesis:**",
            "**Root cause:**",
        ):
            with self.subTest(field=field):
                self.assertIn(field, defect)
        self.assertNotIn(
            "Approach", defect, "a defect header must not invent a delivery approach"
        )

        for field in (
            "**Attempt:** {attempt_id}",
            "**Hypothesis ID:** {hypothesis_id} — {hypothesis_digest}",
            "**Approach digest:** {approach_digest}",
            "**Hypothesis:**",
            "**Approach:**",
        ):
            with self.subTest(field=field):
                self.assertIn(field, capability)
        self.assertNotIn(
            "Root cause", capability, "a capability header must not invent a fault"
        )

    def test_the_unit_is_stated_where_the_template_is_defined(self) -> None:
        self.assert_states(
            "**The hypothesis belongs to the attempt, not to the card.**",
            "no longer states which unit a hypothesis belongs to",
        )
        self.assert_states(
            "**A card's case is part of its group's case scope.**",
            "no longer connects a card's case to its attempt's scope",
        )
        self.assert_states(
            "**Keep case kinds separate in an attempt group.**",
            "no longer prevents one header from presenting a capability as a defect",
        )

    def test_the_digest_formulas_are_stated(self) -> None:
        for definition in (
            'hypothesis_digest = sha256({"hypothesis": <the Hypothesis sentence>})',
            'root_cause_digest = sha256({"root_cause": <the Root cause sentence>})',
            'approach_digest = sha256({"approach": <the Approach sentence>})',
            'hypothesis_id = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]',
        ):
            with self.subTest(definition=definition[:32]):
                self.assert_states(definition, "a digest lost its stated input")

    def test_the_skill_and_the_contract_digest_the_same_object(self) -> None:
        # IMPL-10's DoD: "the digest convention matches IMPL-6's definition".
        # Both documents are read and compared on the one thing that has to
        # agree — the key set of every digested object — so a future edit to
        # either side that reintroduces a divergence fails here.
        contract = normalized(
            read_repository_file("references/lineage-v4-artifacts.md")
        )
        for field, expected_key in (
            ("hypothesis_digest", "hypothesis"),
            ("root_cause_digest", "root_cause"),
            ("approach_digest", "approach"),
        ):
            with self.subTest(field=field):
                pattern = re.compile(rf"{field} = sha256\(\{{\"(?P<key>[a-z_]+)\":")
                skill_key = pattern.search(self.text)
                contract_key = pattern.search(contract)

                self.assertIsNotNone(
                    skill_key, f"{SKILL_PATH}: {field} formula is gone"
                )
                self.assertIsNotNone(
                    contract_key,
                    f"references/lineage-v4-artifacts.md: {field} formula is gone",
                )
                self.assertEqual(
                    expected_key,
                    skill_key.group("key"),
                    f"{SKILL_PATH}: {field} digests the wrong object",
                )
                self.assertEqual(
                    contract_key.group("key"),
                    skill_key.group("key"),
                    f"impl-guide digests a different object than the contract defines for {field}",
                )

    def test_the_two_traps_are_named(self) -> None:
        self.assert_states(
            "**`sha256` already applies `canonical_json`.**",
            "no longer warns about the double-encoding call that broke every "
            "prior convention",
        )
        self.assert_states(
            "**`case_ids` is deliberately not digested.**",
            "no longer records that the case set is excluded on purpose",
        )

    def test_the_named_traps_really_change_the_value(self) -> None:
        # Both warnings cost space, so both are worth only what they prevent.
        statement = "An attempt is one coherent repair strategy."

        self.assertNotEqual(
            sha256({"hypothesis": statement}),
            sha256(canonical_json({"hypothesis": statement})),
            "if these ever match, the double-encoding warning has lost its reason",
        )
        self.assertNotEqual(
            sha256({"case_ids": ["case-a", "case-b"], "hypothesis": statement}),
            sha256({"case_ids": ["case-a"], "hypothesis": statement}),
            "if these ever match, excluding case_ids has lost its reason: "
            "including them would let a narrowed retry past the anti-loop guard",
        )


class GuideNamingRuleTests(SkillTextAssertions):
    """IMPL-4 — the guide filename must not compose out of its source's filename.

    Length is the symptom.  The defect is that the old rule embedded the whole
    previous artifact name, so each generation of planning off a planning output
    carried all of its ancestors.
    """

    CHAINED_EXAMPLE = re.compile(
        r"`(?P<old>[A-Za-z0-9_.-]+\.md)` — (?P<old_length>\d+) characters"
        r".*?"
        r"`(?P<new>[A-Za-z0-9_.-]+\.md)`, (?P<new_length>\d+) characters",
        re.DOTALL,
    )

    def test_the_rule_is_the_slug_plus_the_artifact_id(self) -> None:
        self.assert_states(
            "named `{subject-slug}-{artifact_id}.md`",
            "no longer states the guide naming rule",
        )
        self.assert_silent_on(
            "`{report-name-without-extension}-impl-guide-{artifact_id}.md`",
            "still names the guide out of its source's filename",
        )

    def test_the_worked_chained_example_reproduces_from_the_document(self) -> None:
        match = self.CHAINED_EXAMPLE.search(self.text)
        self.assertIsNotNone(match, f"{SKILL_PATH}: the chained worked example is gone")

        old, new = match.group("old"), match.group("new")

        self.assertEqual(
            len(old),
            int(match.group("old_length")),
            "the document misstates the length of the name it is arguing against",
        )
        self.assertEqual(
            len(new),
            int(match.group("new_length")),
            "the document misstates the length its own rule produces",
        )

    def test_the_new_rule_does_not_compose_on_the_chained_case(self) -> None:
        match = self.CHAINED_EXAMPLE.search(self.text)
        assert match is not None  # asserted by the test above
        old, new = match.group("old"), match.group("new")

        # The composition symptom, stated as a property rather than a length:
        # the old name repeats the skill's own name once per generation.
        self.assertEqual(2, old.count("impl-guide"))
        self.assertEqual(0, new.count("impl-guide"))

        # The artifact ID is the authority and survives; the source's filename
        # does not appear at all.
        self.assertIn("artifact_v3_verify_plan_20260727_r2", new)
        self.assertNotIn("code-review-report-v3", new)

        # The card's stated target.  Checked last, because it is a consequence
        # of the property above rather than the rule itself.
        self.assertLess(len(new), 60, "the chained case is still over the DoD target")

    def test_the_slug_bound_is_argued_rather_than_asserted(self) -> None:
        self.assert_states(
            "Three words is the bound because the slug's only job is to make "
            "two guides in one directory tellable apart at a glance.",
            "states a bound on the slug without the reason for it",
        )

    def test_existing_guides_are_not_renamed(self) -> None:
        self.assert_states(
            "**Guides already on disk keep the names they have.**",
            "no longer protects already-registered guides from a rename",
        )
        self.assert_states(
            "renaming a registered artifact would break the `document_ref` binding it",
            "no longer says why a registered guide cannot be renamed",
        )


class GuideDigestSourceTests(SkillTextAssertions):
    """IMPL-5 — a guide cannot contain the digest of its own bytes.

    Two sites asked it to.  Both are fixed inline; the value exists only in the
    `artifact_registered` event, which is now printed.
    """

    def test_the_skill_prints_the_digest_after_registering(self) -> None:
        self.assert_states(
            "**Print the guide's content digest**, taken from the "
            "`artifact_registered` event step 5 appended",
            "no longer prints the digest the next skill cannot proceed without",
        )

    def test_next_step_sources_the_digest_from_the_event(self) -> None:
        self.assert_states(
            "its content digest **as printed in step 7.7 — read from the "
            "`artifact_registered` event, never from the guide, which cannot "
            "contain the digest of its own bytes**",
            "NEXT STEP asks for the digest without saying where it comes from",
        )

    def test_the_retrieval_header_no_longer_claims_a_self_digest(self) -> None:
        header = fenced_block_after(self.raw, "## GUIDE RETRIEVAL HEADER")

        self.assertIn(
            "**Planning run / guide artifact:** `{run_id}` / `{artifact_id}`", header
        )
        self.assertNotIn(
            "content `{sha256}`",
            header,
            "the retrieval header asks the guide to carry its own content "
            "digest again — no value written there could be correct",
        )

    def test_the_absence_is_explained_rather_than_silent(self) -> None:
        # A field that merely disappears gets restored by the next author.
        self.assert_states(
            "**The guide's own content digest is deliberately absent from this "
            "block.**",
            "drops the self-digest without recording why it cannot be there",
        )


class ProcessFindingCollectionTests(SkillTextAssertions):
    """IMPL-7 — collect what the run learned *before* the bytes are frozen.

    Ordering is the whole card.  The guide is immutable the moment it is bound,
    so a step that collects process findings after finalization collects them
    into nothing.
    """

    COLLECT_STEP = "### Step 6: Collect what this planning run itself observed"
    SAVE_STEP = "### Step 7: Save and display"

    def test_the_step_exists_before_finalization(self) -> None:
        self.assertIn(self.COLLECT_STEP, self.raw)
        self.assertIn(self.SAVE_STEP, self.raw)
        self.assertLess(
            self.raw.index(self.COLLECT_STEP),
            self.raw.index(self.SAVE_STEP),
            "process findings are collected after the bytes are finalized, "
            "which is the same as not collecting them",
        )
        self.assert_states(
            "Do this **before** finalization, not after.",
            "no longer states when the collection happens",
        )

    def test_the_step_names_what_to_capture(self) -> None:
        for item in (
            "**Workarounds** — anything this run had to route around to finish.",
            "**Invented conventions** — every value, key, name, or format this "
            "run chose because no skill and no contract stated one.",
            "**Rules discovered from code** — behaviour learned by reading "
            "`lineage/` or by running a command, which no document states.",
            "**Refusals this run had to reason about** — every `BLOCKED`, "
            "`stale`, `ambiguous`, `unavailable`, or validation error",
        ):
            with self.subTest(item=item[:32]):
                self.assert_states(item, "the collection step lost a category")

    def test_the_step_points_at_the_observation_route(self) -> None:
        self.assert_states(
            "see `## WHERE THIS RUN'S OWN OBSERVATIONS GO` below for the one "
            "they do have",
            "collects process findings without saying where they go — which "
            "is where the previous run's findings were lost",
        )


class StepNumberingTests(SkillTextAssertions):
    """Inserting a step renumbers every reference to the ones after it.

    Cheap guard for a whole class of error: a cross-reference left pointing at
    a step number that no longer exists reads as correct and silently sends the
    operator to the wrong procedure.
    """

    def test_every_referenced_step_number_exists(self) -> None:
        headings = {
            int(n) for n in re.findall(r"^### Step (\d+):", self.raw, re.MULTILINE)
        }
        referenced = {int(n) for n in re.findall(r"\*\*Step (\d+)\*\*", self.raw)}

        self.assertTrue(headings, f"{SKILL_PATH}: the procedure has no numbered steps")
        self.assertLessEqual(
            referenced,
            headings,
            "a bolded step reference points at a step that does not exist",
        )

    def test_the_step_numbers_are_contiguous_from_one(self) -> None:
        headings = [
            int(n) for n in re.findall(r"^### Step (\d+):", self.raw, re.MULTILINE)
        ]

        self.assertEqual(
            list(range(1, len(headings) + 1)),
            headings,
            "the procedure's step numbers skip or repeat",
        )


class ActiveBacklogPlannerModeTests(SkillTextAssertions):
    """IMPL-2 — total routing remains source-bound for both review producers.

    The planner is a skill procedure, not a second graph writer. These tests
    keep the only executable contract from quietly turning an active census
    into a mixed-source report, a lifecycle shortcut, or a false atomic batch.

    The mode itself moved to `references/impl-guide-active-backlog.md` in the
    prose diet — it is load-on-use material nobody reads on the ordinary
    source-bound route. Every rule is re-anchored in that file; the skill keeps
    the entry point, and `test_the_skill_points_at_the_mode_reference` below
    stops the pointer disappearing while these assertions keep passing against
    a file the skill no longer reaches.
    """

    MODE_REFERENCE = "references/impl-guide-active-backlog.md"

    def setUp(self) -> None:
        super().setUp()
        self.section = read_repository_file(self.MODE_REFERENCE)
        self.section_text = normalized(self.section)

    def assert_mode_states(self, fragment: str, explanation: str) -> None:
        self.assertTrue(
            fragment in self.section_text,
            f"{self.MODE_REFERENCE}: active-backlog mode {explanation}"
            f"\nmissing: {fragment}",
        )

    def test_the_skill_points_at_the_mode_reference(self) -> None:
        self.assert_states(
            self.MODE_REFERENCE,
            "no longer points at the active-backlog mode reference",
        )
        self.assertNotIn("lineage-active-backlog-coverage-index/v1", self.raw)

    def test_closed_producer_vocabulary_matches_the_validator(self) -> None:
        self.assertEqual(
            frozenset({"extended-code-review", "redo-code-review"}),
            ACTIVE_PLANNING_PRODUCERS,
            "the planner mode and validator must agree on the two lawful review producers",
        )
        self.assert_mode_states(
            "`producer` is exactly `extended-code-review` or `redo-code-review`.",
            "does not name the validator's closed producer vocabulary",
        )

    def test_input_is_an_exclusive_alternative_to_normal_planning(self) -> None:
        self.assertIn("/impl-guide --active-backlog <companion-path>", self.raw)
        self.assert_states(
            "cannot be combined with a report path, `conversation`, an operator proposal, "
            "a severity filter, or `--goal`.",
            "does not make the companion route mutually exclusive with normal inputs",
        )
        self.assert_mode_states(
            "This is the one alternative to the normal source-only procedure.",
            "does not preserve normal source-only planning as the default route",
        )
        self.assert_mode_states(
            "Do not run normal Step 1 for this invocation",
            "would parse the companion as a findings report",
        )

    def test_companion_is_rederived_then_linted_at_one_frontier(self) -> None:
        self.assertIn("mkdir -p .review-lineage/pending", self.section)
        self.assertIn("active-planning-set --root .", self.section)
        self.assertIn(
            "--request docs/audits/active-planning-set-{review_artifact_id}.json",
            self.section,
        )
        self.assertIn("lineage-v4.py lint --root .", self.section)
        self.assert_mode_states(
            "Continue only when the re-derivation and lint are `complete`",
            "does not require both detached reads to succeed",
        )
        self.assert_mode_states(
            "`graph_heads` contain exactly one current head and `current_ref_set` is "
            "exactly the current graph ref set.",
            "would allow a sidecar from another frontier",
        )

    def test_sidecar_and_index_cannot_become_source_or_lifecycle_authority(
        self,
    ) -> None:
        self.assert_mode_states(
            "are **not** `source_artifact_id`, `based_on`, `source_artifact_ids`, or an "
            "`ingest-findings` input.",
            "does not deny the companion or index source authority",
        )
        self.assert_mode_states(
            "This mode appends no finding, opens no case, starts no attempt, records no "
            "verification, and closes no case merely by reading the census.",
            "would let a planning projection change lifecycle state",
        )
        self.assert_mode_states(
            "Use schema `lineage-active-backlog-coverage-index/v1`.",
            "does not give the operational index a stable schema",
        )
        self.assertIn(
            "docs/impl-guides/active-backlog-coverage-{coverage_id}.json",
            self.section,
        )
        for field in (
            '"census"',
            '"rows"',
            '"partitions"',
            '"handoffs"',
            '"completed_receipts"',
        ):
            with self.subTest(field=field):
                self.assertIn(field, self.section)

    def test_each_disposition_emits_an_executable_handoff(self) -> None:
        for fragment in (
            "`new_local_guide` — leave the row pending its source-bound partition",
            "`existing_guide` — write a handoff containing the full registered guide receipt",
            "the exact local `/start-impl <guide-path>` input",
            "`verification_handoff` — write the attempt ID, its full guide receipt",
            "the exact local `/impl-verify <guide-path>` input",
            "`scoped_target_review` — write the foreign or unavailable `repo_id` and",
            "`fresh_target_review_required: true`",
            "`owner_carry` — write the named `owner`, `required_evidence`,",
        ):
            with self.subTest(fragment=fragment[:40]):
                self.assert_mode_states(
                    fragment, "does not preserve an executable handoff field"
                )
        self.assert_mode_states(
            "Every handoff must be executable from the index alone",
            "permits placeholder prose instead of an operational route",
        )

    def test_new_guides_are_partitioned_by_full_source_receipt(self) -> None:
        self.assertIn("Partition **only** `new_local_guide` rows", self.section)
        for field in (
            "source.artifact_id",
            "source.content_digest",
            "source.run_id",
            "source.ref_set",
        ):
            with self.subTest(field=field):
                self.assertIn(field, self.section)
        self.assert_mode_states(
            "The re-derived `active-planning-set` result identifies those observations from "
            "the graph and validates their full source tuple before this mode starts",
            "would let a caller forge an observation binding",
        )
        self.assertIn("Run `lint --root .` for **every** partition", self.section)
        self.assertNotIn("lineage-v4.py resolve", self.section)
        self.assertNotIn("`resolve --root", self.section)
        self.assert_mode_states(
            "Never merge rows merely because they came from the same full or redo review companion.",
            "would permit a mixed-source mega-guide",
        )

    def test_all_partitions_preflight_before_writers_and_cas_is_partial(self) -> None:
        self.assert_mode_states(
            "for **every** partition before registering the first guide.",
            "does not validate all source groups before the first writer",
        )
        self.assert_mode_states(
            "Immediately before every writer after the first partition, run `python3 "
            "references/lineage-v4.py project-cases --root . --case-id {case_id}` once for "
            "each partition case and `python3 references/lineage-v4.py lint --root .`.",
            "does not re-check later writers after the graph moves",
        )
        self.assert_mode_states(
            "The saved source tuple remains the one the original active-planning re-derivation "
            "validated: `project-cases` exposes an earliest observation, not necessarily the "
            "later source observation that the companion selected.",
            "would conflate the companion's selected source observation with an earliest one",
        )
        self.assert_mode_states(
            "The append's CAS is the authoritative revalidation of the current frontier.",
            "does not use the live append precondition after the graph moves",
        )
        self.assert_mode_states(
            "Do not re-derive the active-planning companion once an earlier partition has moved "
            "its graph head: it is intentionally stale at that point.",
            "would incorrectly re-use a stale active-planning companion",
        )
        self.assert_mode_states(
            "If an expected-head/CAS append fails, stop immediately: set the index to "
            "`partial`",
            "would misreport a failed multi-guide registration as success",
        )
        self.assert_mode_states(
            "state that no atomic aggregate registration exists.",
            "does not explicitly reject a false atomic-success claim",
        )

    def test_partial_resume_does_not_revalidate_its_own_stale_companion(self) -> None:
        self.assert_mode_states(
            "It does **not** re-derive the original companion after an earlier partition moved "
            "the graph head",
            "would treat its own recorded writer movement as an unexplained stale sidecar",
        )
        self.assert_mode_states(
            "obtain a fresh post-ingress companion instead of relabelling the old one complete.",
            "would hide a changed active census during a partial resumption",
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
