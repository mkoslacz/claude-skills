"""Contract and behaviour coverage for the routing preflight and its movement route.

Two things are pinned here, and they are two halves of one contract.

`## Routing preflight` in `references/lineage-v4.md` is prose wired by name into
every graph-touching skill; nothing executes it, so only an exact-string
assertion can notice when a skill quietly stops invoking it.  Counts of those
skills are deliberately absent from this docstring: they are what drifts.
`### Out-of-pipeline code movement` is
the one route back onto the graph after work done outside the pipeline, and it
*is* executable — so the second half of this file drives it end to end through
the real CLI and asserts what it must **not** do.

The classes after those two pin the pipeline contracts the same skills carry and
the same graph enforces — how a finding is carried forward, what an attempt's
digests cover, what an integration's `case_ids` must equal, and what an attempt
is a unit of. Each pairs its exact-string pins with a run against the real code,
because a sentence about a rule and the rule are different artifacts.

Markdown assertions run against whitespace-normalized text (:func:`normalized`),
because the sentences below are wrapped differently in different skills and a
re-wrap is not a contract change.  Where a heading or a fenced token must match
byte-for-byte, the raw text is asserted instead and the test says so.
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from typing import Any

from lineage.cli import main as cli_main
from lineage.ingress import review_case_fingerprint
from lineage.model import GraphError, canonical_json, load_graph, sha256
from lineage.snapshot import file_digest

from tests.lineage_test_support import LedgerHarness, digest, ref_set
from tests.start_impl_test_support import (
    PHASE_PATHS as START_IMPL_PHASE_PATHS,
    compile_start_impl_worker_brief,
    read_start_impl_phase,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = "references/lineage-v4.md"
START_IMPL_ROUTING_PATH = START_IMPL_PHASE_PATHS["routing"]
START_IMPL_DISPATCH_PATH = START_IMPL_PHASE_PATHS["dispatch"]
START_IMPL_EXECUTION_PATH = START_IMPL_PHASE_PATHS["execution"]
START_IMPL_FINALIZATION_PATH = START_IMPL_PHASE_PATHS["finalization"]


def read_start_impl(phase: str) -> str:
    """Read exactly the phase whose contract a test pins."""

    return read_start_impl_phase(REPOSITORY_ROOT, phase)


def routing_contract_source(skill: str) -> tuple[str, str]:
    """Return the concrete source carrying a graph skill's routing contract."""

    if skill == "start-impl":
        return START_IMPL_ROUTING_PATH, normalized(read_start_impl("routing"))
    path = skill_path(skill)
    return path, normalized(read_repository_file(path))


# Named one by one on purpose.  A glob over `*/SKILL.md` would keep passing
# after a skill is renamed or dropped, which is the exact regression this file
# exists to catch.  The reference's own `### Who runs this` list is checked
# against this tuple below, so the two cannot drift apart silently.
GRAPH_TOUCHING_SKILLS = (
    "impl-guide",
    "start-impl",
    "impl-verify",
    "extended-code-review",
    "product-review",
    "ux-review",
    "conversion-review",
    "redo-code-review",
    "merge-reviews",
    "session-wrap-up",
    "open-threads",
)

# The other side of the same sentence, enumerated for the same reason: a skill
# that stops being outside must fail here rather than fall off both lists.
# Explicitness is what these two tuples buy; *completeness* is what the prose
# cannot assert and `test_the_two_lists_partition_every_skill_directory` can —
# it derives the expected set from the filesystem, so a skill added tomorrow
# fails until someone places it on one side.
OUTSIDE_THE_GRAPH_SKILLS = (
    "latest-changes-review",
    "legal-review",
    "vault-review",
    "design-prototype",
    "kickstart",
    "learn-project",
    "brain-memory",
)

# The criterion `### Who runs this` states before it enumerates.  Pinned because
# the enumerations are only maintainable while the rule that produced them is
# written down: without it the next editor guesses, which is how
# `design-prototype` came to be on neither list.
PLACEMENT_CRITERION = (
    "A skill is **graph-touching** when it invokes this routing preflight by "
    "name *and* appends or admits at least one graph event of its own"
)
OUTSIDE_CRITERION = (
    "A skill is **outside** when it writes no artifact the graph holds, however "
    "much else it produces"
)

# Every row of the routing table: the state a skill may detect, and the single
# action that state authorizes.  A state whose action is edited away is the
# failure mode worth catching — the table is the whole decision procedure.
ROUTING_TABLE_ROWS = (
    (
        "No graph (`GENESIS`), the invoked skill **is** a root review",
        "Proceed. Its ingest initializes the graph atomically.",
    ),
    (
        "No graph or no matching case, and a **finalized report exists** for this "
        "scope \u2014 review, verification, implementation, delta, or a session note",
        "Ingest that report (`### Partial start from what the invocation has`, "
        "`### Partial-bootstrap ingress`). "
        "It is the same atomic ingest a review performs, so it also initializes "
        "the graph, marking the root when the source is narrower than a review. "
        "Then continue the original request.",
    ),
    (
        "No graph or no matching case, and **no report exists**",
        "Run a review **scoped to what this invocation touches**, not a full "
        "audit, and let its ingest be the root. Then continue.",
    ),
    (
        "Graph and cases exist",
        "Continue into the flow's own preflight.",
    ),
    (
        "Graph and cases exist, but the flow's preflight returns `STALE_CODE_HEAD` "
        "on a ref-set field and the graph has exactly one head",
        "The code moved outside the pipeline. An ingress carries the head itself "
        "and needs nothing; every other flow records the movement "
        "(`### Out-of-pipeline code movement`), then continues on the new frontier.",
    ),
    (
        "Incompatible pre-hardening ledger",
        "Archive → fresh root (`### Incompatible pre-hardening V4 ledgers`).",
    ),
    (
        "Nothing to review yet — empty greenfield repo",
        "The one irreducible exception (`### The one state that cannot be routed`).",
    ),
)

# Each skill's own carve-out sentence.  Three wordings exist because the three
# families reach the stale result from different places; asserting the family
# sentence rather than a lowest common substring is what makes a dropped
# carve-out fail in the skill that dropped it.
PIPELINE_CARVE_OUT = (
    "One stale result has a route instead of a stop: `STALE_CODE_HEAD` on a "
    "ref-set field, with exactly one graph head, means the code moved outside "
    "the pipeline."
)
REVIEW_INGRESS_CARVE_OUT = (
    "`STALE_CODE_HEAD:source_ref_set` with exactly one graph head is the one "
    "such condition with a defined remedy rather than a stop: the code moved "
    "outside the pipeline since the last recorded head."
)
RUNNING_APP_CARVE_OUT = (
    "The one exception is `STALE_CODE_HEAD:source_ref_set` with exactly one "
    "graph head: the code moved outside the pipeline, so record it via "
    "`## Out-of-pipeline code movement` in `references/lineage-v4.md` and "
    "repeat the ingress on the new frontier with the same finalized bytes."
)
CARVE_OUT_BY_SKILL = {
    "impl-guide": PIPELINE_CARVE_OUT,
    "start-impl": PIPELINE_CARVE_OUT,
    "impl-verify": PIPELINE_CARVE_OUT,
    "merge-reviews": PIPELINE_CARVE_OUT,
    "redo-code-review": (
        "One stale result has a route instead of a stop: `STALE_CODE_HEAD` on a "
        "ref-set field, with exactly one graph head, means the code moved "
        "outside the pipeline — the ordinary state when anything was changed by "
        "hand or by a directly executed guide since the previous audit."
    ),
    "extended-code-review": REVIEW_INGRESS_CARVE_OUT,
    "product-review": REVIEW_INGRESS_CARVE_OUT,
    "ux-review": RUNNING_APP_CARVE_OUT,
    "conversion-review": RUNNING_APP_CARVE_OUT,
    "session-wrap-up": PIPELINE_CARVE_OUT,
    "open-threads": PIPELINE_CARVE_OUT,
}

# One sentence, identical in every skill.  The warning itself is produced
# centrally by the linter and resolver, so no skill implements its own check —
# but obtaining it and showing it to the operator are different obligations, and
# only the second one can be dropped silently.  Asserting the shared wording is
# what makes a dropped line fail in the skill that dropped it.
PARTIAL_ROOT_RECOMMENDATION = (
    "If the resolver or linter returns `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE`, "
    "surface it in one line with its source kind and recommend a full review: "
    "the root was admitted from material narrower than a review of the code, so "
    "debt nobody wrote into a findings table has no case on this graph."
)

# Sentences that belong to the reference and nowhere else.  A skill that
# restates the procedure instead of pointing at it will carry these; each is
# asserted present in the reference first, so the check cannot rot into a no-op
# by outliving the sentence it guards.
REFERENCE_ONLY_SENTENCES = (
    "`current_refs` is the last code head the graph actually recorded, and only "
    "four events move it",
    "It is not a deadlock, and the state is ordinary.",
    "Take a canonical snapshot of the current tree in the active root's exact "
    "repository/component scope and `verify-snapshot` it.",
    "The code moved outside the pipeline. An ingress carries the head itself",
)


def normalized(text: str) -> str:
    """Collapse every run of whitespace so a re-wrap is not a contract change."""

    return " ".join(text.split())


def read_repository_file(relative_path: str) -> str:
    return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")


def skill_path(skill: str) -> str:
    return f"{skill}/SKILL.md"


def start_impl_report_template(raw: str) -> str:
    """The fenced report body `start-impl` copies verbatim into every report.

    Bounded by its own markers rather than by a line count, so a section added
    inside the fence stays inside this slice and a paragraph added beside the
    fence stays outside it.  Several assertions below are meaningful only
    against one side or the other, and an unscoped `in` over the whole file
    cannot tell the two apart.
    """

    start = raw.index("Save the report body as:")
    end = raw.index("The `## Semantic retrieval` block is not a second report", start)
    return raw[start:end]


def _anchor(marker: str) -> str:
    """A heading only counts as a heading on its own line.

    Both of these documents cite their own headings inside prose, and the first
    version of :func:`section` sliced from the *citation* — which silently
    widened three scopes and made a fourth start above the section it named.
    An anchor that begins with ``#`` is therefore matched with its surrounding
    newlines; anything else is matched literally.
    """

    return f"\n{marker}\n" if marker.startswith("#") else marker


def section(raw: str, heading: str, next_heading: str) -> str:
    """The normalized text between two headings, exclusive of the second.

    These documents cite their own rules by heading, so a sentence pinned
    against the whole file is satisfied by the cross-reference that quotes it.
    Every assertion added for the "rules stated at the level they hold" round is
    scoped through here instead, so deleting the instruction fails even while
    the pointer to it survives.
    """

    opening, closing = _anchor(heading), _anchor(next_heading)
    start = raw.index(opening)
    end = raw.index(closing, start + len(opening))
    return normalized(raw[start:end])


def start_impl_lineage_block(raw: str) -> str:
    """The fenced `# Lineage` block of the implementation report template.

    Scoped for the same reason: the paragraph after the fence discusses the
    block's own labels, so every label it names appears twice in the file.
    """

    start = raw.index("```markdown\n# Lineage\n")
    end = raw.index("\n```\n", start)
    return raw[start:end]


def frontmatter_description(raw: str) -> str:
    """The normalized YAML frontmatter `description` field, closing fence excluded.

    Several of these skills reuse a phrase from their own frontmatter inside
    the body prose on its own account — impl-verify's body already says
    "detached legacy assessment" describing its own mechanics, on no account
    tied to the frontmatter — so an unscoped `in` check against the whole
    file would pass even if the frontmatter itself never named the capability.
    Scoping to this slice is what makes a pin against it load-bearing rather
    than decorative, the same reasoning :func:`section` documents for headings.
    """

    return section(raw, "description: >", "\n---\n")


class ContractTextAssertions(unittest.TestCase):
    """`assertIn` against a whole SKILL.md dumps the file into the failure.

    These two helpers assert the same thing and report only what was looked for
    and where, so a dropped sentence produces a readable failure instead of tens
    of kilobytes of prose.
    """

    def assert_states(
        self, source: str, text: str, fragment: str, explanation: str
    ) -> None:
        self.assertTrue(
            fragment in text, f"{source}: {explanation}\nmissing: {fragment}"
        )

    def assert_silent_on(
        self, source: str, text: str, fragment: str, explanation: str
    ) -> None:
        self.assertFalse(
            fragment in text, f"{source}: {explanation}\nfound: {fragment}"
        )


class RoutingPreflightContractTests(ContractTextAssertions):
    """The routing preflight, as the reference states it."""

    def setUp(self) -> None:
        self.raw = read_repository_file(CONTRACT_PATH)
        self.text = normalized(self.raw)

    def test_the_routing_preflight_is_one_named_section(self) -> None:
        # Raw, not normalized: skills cite this heading verbatim, so its exact
        # spelling and its uniqueness are both part of the contract.
        self.assertIn("\n## Routing preflight\n", self.raw)
        self.assertEqual(1, self.raw.count("\n## Routing preflight\n"))

    def test_it_runs_before_the_flows_own_preflight(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "Read-only, and run before the flow's own preflight in "
            "`## Required preflight and postflight`.",
            "the routing preflight no longer states when it runs",
        )

    def test_every_detected_state_keeps_its_action(self) -> None:
        for state, action in ROUTING_TABLE_ROWS:
            with self.subTest(state=state):
                self.assert_states(
                    CONTRACT_PATH,
                    self.text,
                    f"| {state} | {action} |",
                    "a routing state lost the action it authorizes",
                )

    def test_the_table_has_no_unpinned_state(self) -> None:
        # The routing table ends at the paragraph below it; counting its rows
        # catches a state added without a test rather than one edited in place.
        table = self.raw.split("| Detected state | Correct action |", 1)[1]
        table = table.split("\n\n", 1)[0]
        rows = [line for line in table.splitlines() if line.startswith("|")]
        self.assertEqual(len(ROUTING_TABLE_ROWS), len(rows) - 1)

    def test_the_default_is_to_bootstrap_from_the_entry_point(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**The default on a missing base is to bootstrap from the entry "
            "point and build up, out of what the invocation already has.**",
            "the default action on a missing base is no longer stated",
        )

    def test_admission_ingests_what_exists_before_commissioning_a_review(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**ingest what exists before commissioning anything new.**",
            "admission no longer prefers an existing report to a new review",
        )

    def test_who_runs_this_names_exactly_the_eleven_graph_touching_skills(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "Eleven skills touch the graph, and each invokes this procedure by name",
            "the reference no longer states how many skills run this procedure",
        )
        section = normalized(
            self.raw.split("### Who runs this", 1)[1].split("\n## ", 1)[0]
        )
        listed = section.split("rather than restating it:", 1)[1].split(".", 1)[0]
        self.assertEqual(
            sorted(GRAPH_TOUCHING_SKILLS),
            sorted(re.findall(r"`([a-z-]+)`", normalized(listed))),
        )

    def test_the_skills_outside_the_route_are_named_as_a_decision(self) -> None:
        section = normalized(
            self.raw.split("### Who runs this", 1)[1].split("\n## ", 1)[0]
        )
        self.assert_states(
            CONTRACT_PATH,
            section,
            "Outside it by design: `latest-changes-review` writes no artifact "
            "and is not a node; `legal-review` and `vault-review` emit no graph "
            "events today; `design-prototype` builds a design artifact, records "
            "no event and opens no case",
            "the skills deliberately outside the route are no longer named",
        )

    def test_the_outside_sentence_names_exactly_the_skills_outside(self) -> None:
        # Same extraction as the graph-touching list above, against the other
        # half of the sentence, so the two enumerations in the reference and the
        # two tuples here cannot drift apart in either direction.
        section = normalized(
            self.raw.split("### Who runs this", 1)[1].split("\n## ", 1)[0]
        )
        listed = section.split("Outside it by design:", 1)[1].split(".", 1)[0]
        self.assertEqual(
            set(OUTSIDE_THE_GRAPH_SKILLS),
            set(re.findall(r"`([a-z-]+)`", listed)),
        )

    def test_both_sides_state_the_criterion_that_places_a_skill(self) -> None:
        section = normalized(
            self.raw.split("### Who runs this", 1)[1].split("\n## ", 1)[0]
        )
        for criterion in (PLACEMENT_CRITERION, OUTSIDE_CRITERION):
            with self.subTest(criterion=criterion):
                self.assert_states(
                    CONTRACT_PATH,
                    section,
                    criterion,
                    "a side of `### Who runs this` lost the criterion behind its list",
                )

    def test_the_two_lists_partition_every_skill_directory(self) -> None:
        """The completeness check the prose cannot make.

        The expected set is read off the filesystem, never hard-coded: a
        hard-coded 17 would keep passing when a skill is added *and* the count
        is bumped, which is exactly the drift `design-prototype` produced.
        """

        discovered = {path.parent.name for path in REPOSITORY_ROOT.glob("*/SKILL.md")}
        # Guard the glob itself: an empty match must fail loudly rather than
        # make both assertions below vacuously true.
        self.assertGreater(
            len(discovered), 0, "no `*/SKILL.md` found — the glob is wrong"
        )
        inside = set(GRAPH_TOUCHING_SKILLS)
        outside = set(OUTSIDE_THE_GRAPH_SKILLS)
        self.assertEqual(
            discovered,
            inside | outside,
            "a skill is on neither list (or on a list but not on disk); "
            "place it in `### Who runs this` and in the tuple beside it",
        )
        self.assertEqual(
            set(),
            inside & outside,
            "a skill is claimed as both graph-touching and outside the graph",
        )

    def test_the_reference_says_the_two_lists_are_exhaustive(self) -> None:
        # Without this sentence the partition above is a private convention of
        # the test file rather than something the contract asserts.
        section = normalized(
            self.raw.split("### Who runs this", 1)[1].split("\n## ", 1)[0]
        )
        self.assert_states(
            CONTRACT_PATH,
            section,
            "**The two lists partition the skills: every directory holding a "
            "`SKILL.md` sits on exactly one side",
            "the reference no longer claims its two lists are exhaustive",
        )


class OutOfPipelineMovementContractTests(ContractTextAssertions):
    """The movement route: named, distinguished from its neighbours, and fenced."""

    def setUp(self) -> None:
        self.raw = read_repository_file(CONTRACT_PATH)
        self.text = normalized(self.raw)

    def test_the_movement_route_is_one_named_section(self) -> None:
        # Raw and unique for the same reason as the routing heading: every
        # skill in `GRAPH_TOUCHING_SKILLS` cites
        # `## Out-of-pipeline code movement` as a literal string.
        self.assertIn("\n### Out-of-pipeline code movement\n", self.raw)
        self.assertEqual(1, self.raw.count("\n### Out-of-pipeline code movement\n"))

    def test_one_head_and_a_differing_snapshot_is_movement(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**Exactly one graph head, and a verified snapshot of the working "
            "tree differs from `current_refs`** → out-of-pipeline movement. "
            "Record it, below.",
            "the state that qualifies as movement is no longer stated",
        )

    def test_more_than_one_head_is_reconciliation_not_movement(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**More than one graph head** → competing worktrees. That is "
            "reconciliation (`## CAS, worktrees, and manual changes`), not "
            "movement, and this route does not apply.",
            "several heads are no longer routed to reconciliation instead",
        )

    def test_any_other_stale_stays_blocked(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**`stale` for any other reason** — a wrong `expected_graph_heads`, "
            "a superseded artifact, an identity mismatch — stays BLOCKED. Only "
            "`STALE_CODE_HEAD` on a ref-set field qualifies.",
            "the carve-out no longer confines itself to STALE_CODE_HEAD",
        )

    def test_the_missing_thing_is_the_record_not_the_permission(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "What is missing is the record, not the permission.",
            "the movement route no longer says what the stale state actually is",
        )

    def test_the_procedure_names_manual_hotfix_with_an_empty_attempt_list(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "Append `integration_recorded` with `record-integration`, passing that same "
            "receipt file — the writer re-reads its raw bytes immediately before the head "
            "moves, which is the one check the graph cannot run for itself. Use "
            "`operation: manual_hotfix`, `expected_head_set` equal to the graph's current "
            "refs, `result_ref_set` equal to the verified snapshot refs, an empty "
            "`attempt_ids`, and a `reason` naming what moved the code.",
            "the movement event's own shape is no longer specified",
        )

    def test_the_record_claims_no_repair(self) -> None:
        # The behavioural half of this statement is the E2E below.
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "It claims no implementation, closes no case, and is not an attempt.",
            "the movement record no longer disclaims repair",
        )


class SkillInvocationContractTests(ContractTextAssertions):
    """Each graph-touching skill points at the procedure; none restates it."""

    def test_every_graph_touching_skill_invokes_the_routing_preflight_by_name(
        self,
    ) -> None:
        for skill in GRAPH_TOUCHING_SKILLS:
            with self.subTest(skill=skill):
                source, text = routing_contract_source(skill)
                self.assert_states(
                    source,
                    text,
                    "`## Routing preflight`",
                    "no longer invokes the routing preflight by name",
                )

    def test_every_graph_touching_skill_carries_its_stale_code_head_carve_out(
        self,
    ) -> None:
        for skill in GRAPH_TOUCHING_SKILLS:
            with self.subTest(skill=skill):
                source, text = routing_contract_source(skill)
                self.assert_states(
                    source,
                    text,
                    CARVE_OUT_BY_SKILL[skill],
                    "dropped its STALE_CODE_HEAD carve-out",
                )

    def test_every_carve_out_routes_to_the_movement_section_by_name(self) -> None:
        for skill in GRAPH_TOUCHING_SKILLS:
            with self.subTest(skill=skill):
                source, text = routing_contract_source(skill)
                self.assert_states(
                    source,
                    text,
                    "`## Out-of-pipeline code movement` in `references/lineage-v4.md`",
                    "names no movement section to route its carve-out to",
                )

    def test_every_graph_touching_skill_surfaces_the_partial_root_recommendation(
        self,
    ) -> None:
        for skill in GRAPH_TOUCHING_SKILLS:
            with self.subTest(skill=skill):
                source, text = routing_contract_source(skill)
                self.assert_states(
                    source,
                    text,
                    PARTIAL_ROOT_RECOMMENDATION,
                    "no longer surfaces the partial-root recommendation to the operator",
                )

    def test_no_skill_restates_the_procedure_it_should_point_at(self) -> None:
        contract = normalized(read_repository_file(CONTRACT_PATH))
        skill_files = sorted(REPOSITORY_ROOT.glob("*/SKILL.md"))
        # Guard the glob: it decides which files are searched, never which
        # skills are required, so an empty or truncated match must not pass.
        self.assertGreaterEqual(len(skill_files), len(GRAPH_TOUCHING_SKILLS))
        for sentence in REFERENCE_ONLY_SENTENCES:
            with self.subTest(sentence=sentence):
                self.assert_states(
                    CONTRACT_PATH,
                    contract,
                    sentence,
                    "the sentence this duplication check guards is gone",
                )
                for path in skill_files:
                    self.assert_silent_on(
                        f"{path.parent.name}/SKILL.md",
                        normalized(path.read_text(encoding="utf-8")),
                        sentence,
                        "restates the routing procedure instead of pointing at it",
                    )


class SkillDescriptionCapabilityContractTests(ContractTextAssertions):
    """IMPL-4, pipeline-contract process round (`case_f1ef2bc72386ee83175e9953`).

    Two skills' bodies documented a capability their frontmatter `description`
    never named for the router or the operator to read. `impl-verify` never
    mentioned its detached legacy assessment mode — fixed here. The source
    report also claimed `legal-review` never mentioned the self-delta re-run
    its two parallel siblings, `ux-review` and `conversion-review`, state
    verbatim in their own descriptions — that claim does not hold at this
    base: the sentence has been in `legal-review/SKILL.md` since the skill's
    own creation, so this suite pins it as a regression guard rather than as
    evidence of a fix, the same "carry, don't repair" shape `CLAUDE.md`
    documents for the triage that planned this card.
    """

    SELF_DELTA_SENTENCE = (
        "Re-running when a previous report exists produces a delta report."
    )

    def setUp(self) -> None:
        self.impl_verify_raw = read_repository_file(skill_path("impl-verify"))
        self.legal_review_raw = read_repository_file(skill_path("legal-review"))
        self.ux_review_raw = read_repository_file(skill_path("ux-review"))
        self.conversion_review_raw = read_repository_file(
            skill_path("conversion-review")
        )

    # -- impl-verify: detached legacy assessment -----------------------------

    def test_impl_verify_description_names_the_detached_legacy_assessment(self) -> None:
        self.assert_states(
            skill_path("impl-verify"),
            frontmatter_description(self.impl_verify_raw),
            "detached legacy assessment",
            "frontmatter description no longer names the detached legacy assessment mode",
        )

    def test_impl_verify_description_denies_graph_closure_for_the_detached_mode(
        self,
    ) -> None:
        self.assert_states(
            skill_path("impl-verify"),
            frontmatter_description(self.impl_verify_raw),
            "never lineage-graph closure",
            "frontmatter description no longer denies that the detached mode produces closure",
        )

    def test_impl_verify_frontmatter_scope_excludes_the_body(self) -> None:
        # Proves the scope above is load-bearing: "Detached legacy fallback" is
        # a body-only heading, so if `frontmatter_description` ever leaked past
        # the closing fence, the two pins above would keep passing without the
        # frontmatter naming anything — the vacuous-pin failure mode this
        # module's own docstring and `references/lineage-v4.md` both warn about.
        body_only_heading = (
            "Detached legacy fallback — explicit historical assessment only"
        )
        self.assert_silent_on(
            skill_path("impl-verify"),
            frontmatter_description(self.impl_verify_raw),
            body_only_heading,
            "frontmatter scope leaked past the closing fence into the body",
        )
        self.assert_states(
            skill_path("impl-verify"),
            self.impl_verify_raw,
            body_only_heading,
            "the body no longer carries the section this scope test assumes",
        )

    def test_impl_verify_pre_existing_triggers_all_survive(self) -> None:
        for trigger in (
            '"impl verify"',
            '"check implementation"',
            '"verify"',
            '"is everything implemented"',
            '"verify the plan"',
            '"is the plan done"',
            '"implementation audit"',
            '"implementation check"',
        ):
            with self.subTest(trigger=trigger):
                self.assert_states(
                    skill_path("impl-verify"),
                    frontmatter_description(self.impl_verify_raw),
                    trigger,
                    "dropped a pre-existing trigger while adding the detached-legacy sentence",
                )
        self.assert_states(
            skill_path("impl-verify"),
            frontmatter_description(self.impl_verify_raw),
            "a continued flow on the lineage graph never auto-detects `latest`",
            "dropped the pre-existing Argument sentence while adding the detached-legacy sentence",
        )

    # -- legal-review: self-delta re-run (carry-and-guard, not a repair) ----

    def test_legal_review_description_names_the_self_delta_rerun(self) -> None:
        self.assert_states(
            skill_path("legal-review"),
            frontmatter_description(self.legal_review_raw),
            self.SELF_DELTA_SENTENCE,
            "frontmatter description no longer names the self-delta re-run",
        )

    def test_legal_review_wording_matches_its_parallel_siblings_verbatim(self) -> None:
        for skill, raw in (
            ("ux-review", self.ux_review_raw),
            ("conversion-review", self.conversion_review_raw),
        ):
            with self.subTest(sibling=skill):
                self.assert_states(
                    skill_path(skill),
                    frontmatter_description(raw),
                    self.SELF_DELTA_SENTENCE,
                    "sibling no longer states the sentence this pin assumes as the shared wording",
                )

    def test_legal_review_pre_existing_triggers_all_survive(self) -> None:
        for trigger in (
            '"legal review"',
            '"compliance review"',
            '"compliance audit"',
            '"legal audit"',
            '"consumer law review"',
            '"regulatory review"',
            '"dark patterns audit"',
            '"gdpr audit"',
            '"cookie audit"',
            '"consent audit"',
            '"is this legal"',
            '"are we compliant"',
            '"przegląd prawny"',
            '"audyt prawny"',
            '"audyt zgodności"',
            '"przegląd compliance"',
            '"audyt RODO"',
            '"audyt cookies"',
            '"czy to jest legalne"',
            '"czy to jest zgodne z prawem"',
            '"ciemne wzorce"',
        ):
            with self.subTest(trigger=trigger):
                self.assert_states(
                    skill_path("legal-review"),
                    frontmatter_description(self.legal_review_raw),
                    trigger,
                    "dropped a pre-existing trigger",
                )


class AttemptlessMovementRouteTests(unittest.TestCase):
    """Drive `### Out-of-pipeline code movement` end to end through the CLI.

    The rule this test is written against is the one in the tree after IMPL-7:
    ``lineage/model.py`` rejects an empty ``integration.case_ids`` **only** when
    ``attempt_ids`` is non-empty, so a pure movement record may name no case at
    all.  ``references/lineage-v4.md`` step 4 now states that rule, and IMPL-17
    states its other half beside ``integration_recorded`` — with attempts
    attached, ``case_ids`` is their exact union.
    """

    project_id = "project-routing-movement"
    project_key = "example/routing-movement"
    repo_id = "repo-routing-movement"
    repo_key = "github.com/example/routing-movement"
    component = "toolkit"

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-routing-")
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.root = base / "repository"
        self.root.mkdir()
        self.source = self.root / "service.py"
        self.source.write_text("def run():\n    return 1\n", encoding="utf-8")
        # Manifests and receipts live outside the audited tree so writing them
        # does not perturb the snapshot they describe.
        self.workspace = base / "workspace"
        self.workspace.mkdir()

    def run_cli(self, *argv: str) -> tuple[int, dict[str, Any]]:
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(list(argv))
        return exit_code, json.loads(captured.getvalue())

    def write_json(self, name: str, value: Any) -> str:
        path = self.workspace / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return str(path)

    def snapshot(self, name: str) -> dict[str, Any]:
        output = self.workspace / f"{name}.json"
        exit_code, result = self.run_cli(
            "snapshot",
            "--root",
            str(self.root),
            "--repo-id",
            self.repo_id,
            "--repo-key",
            self.repo_key,
            "--component",
            self.component,
            "--output",
            str(output),
        )
        self.assertEqual(0, exit_code, result)
        verify_code, verified = self.run_cli(
            "verify-snapshot", "--root", str(self.root), "--manifest", str(output)
        )
        self.assertEqual(0, verify_code, verified)
        return json.loads(output.read_text(encoding="utf-8"))

    def graph_heads(self) -> list[str]:
        return list(load_graph(self.root).heads)

    def ingest_root_review(self, manifest: dict[str, Any]) -> dict[str, Any]:
        report = self.workspace / "code-review.md"
        report.write_text(
            "# Root review\n\nThe error path is unhandled.\n", encoding="utf-8"
        )
        request = self.write_json(
            "review-ingress.json",
            {
                "project_id": self.project_id,
                "project_key": self.project_key,
                "repo_id": self.repo_id,
                "repo_key": self.repo_key,
                "review_run_id": "run-routing-root-review",
                "artifact_id": "artifact-routing-root-review",
                "document_ref": (
                    f"repo:{self.repo_key}@{manifest['snapshot_digest']}"
                    ":docs/audits/code-review.md"
                ),
                "findings": [
                    {
                        "producer_key": "CR-A01-routing",
                        "fingerprint": review_case_fingerprint(
                            "extended-code-review",
                            {
                                "title": "The error path is unhandled",
                                "key": "CR-A01-routing",
                            },
                        ),
                        "title": "The error path is unhandled",
                    }
                ],
                "expected_graph_heads": ["GENESIS"],
            },
        )
        exit_code, result = self.run_cli(
            "ingest-review",
            "--root",
            str(self.root),
            "--snapshot",
            str(self.workspace / "initial.json"),
            "--request",
            request,
            "--artifact-file",
            str(report),
        )
        self.assertEqual(0, exit_code, result)
        return result

    def redo_review_preflight(
        self, label: str, review: dict[str, Any], ref_set: list[dict[str, Any]]
    ) -> tuple[int, dict[str, Any]]:
        request = self.write_json(
            f"redo-preflight-{label}.json",
            {
                "flow": "redo-code-review",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "expected_graph_heads": self.graph_heads(),
                "previous_review_artifact_id": review["artifact_id"],
                "previous_review_artifact_digest": review["artifact_digest"],
                "previous_review_run_id": review["review_run_id"],
                "audited_ref_set": ref_set,
                "case_ids": [review["case_mapping"][0]["case_id"]],
            },
        )
        return self.run_cli("resolve", "--root", str(self.root), "--request", request)

    def record_integration_proof(
        self, name: str, ref_set: list[dict[str, Any]]
    ) -> tuple[str, str, Path, str]:
        """Movement step 2: an integration run plus a receipt from real bytes."""

        run_id = f"run-{name}"
        artifact_id = f"artifact-{name}"
        scope = [
            {"repo_id": ref["repo_id"], "component": ref["component"]}
            for ref in ref_set
        ]
        run_event = self.write_json(
            f"{name}-run.json",
            {
                "event_id": f"evt-{name}-run",
                "event_type": "run_recorded",
                "project": {
                    "project_id": self.project_id,
                    "project_key": self.project_key,
                },
                "scope": scope,
                "payload": {
                    "run_id": run_id,
                    "run_type": "integration",
                    "ref_set": ref_set,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            },
        )
        exit_code, result = self.run_cli(
            "append",
            "--root",
            str(self.root),
            "--event",
            run_event,
            "--expect",
            ",".join(self.graph_heads()),
        )
        self.assertEqual(0, exit_code, result)

        receipt = self.workspace / f"{name}-receipt.md"
        receipt.write_text(
            f"# Movement receipt {name}\n\nThe working tree moved outside the pipeline.\n",
            encoding="utf-8",
        )
        receipt_digest = file_digest(receipt)
        artifact_event = self.write_json(
            f"{name}-artifact.json",
            {
                "event_id": f"evt-{name}-artifact",
                "event_type": "artifact_registered",
                "project": {
                    "project_id": self.project_id,
                    "project_key": self.project_key,
                },
                "scope": scope,
                "payload": {
                    "artifact_id": artifact_id,
                    "artifact_type": "integration_receipt",
                    "document_ref": (
                        f"repo:{self.repo_key}@{ref_set[0]['content_digest']}"
                        f":docs/impl-guides/{name}-receipt.md"
                    ),
                    "content_digest": receipt_digest,
                    "ref_set": ref_set,
                    "run_id": run_id,
                    "based_on": [],
                },
            },
        )
        exit_code, result = self.run_cli(
            "register-artifact",
            "--root",
            str(self.root),
            "--event",
            artifact_event,
            "--expect",
            ",".join(self.graph_heads()),
            "--artifact-file",
            str(receipt),
        )
        self.assertEqual(0, exit_code, result)
        return run_id, artifact_id, receipt, receipt_digest

    def movement_event(
        self,
        name: str,
        *,
        expected_ref_set: list[dict[str, Any]],
        result_ref_set: list[dict[str, Any]],
        proof: dict[str, Any],
    ) -> str:
        payload: dict[str, Any] = {
            "operation": "manual_hotfix",
            "expected_head_set": expected_ref_set,
            "result_ref_set": result_ref_set,
            "attempt_ids": [],
            "attempt_source_ref_sets": [],
            "case_ids": [],
            "reason": (
                "Movement record, not repair. The tree was edited outside the "
                "pipeline; this event asserts only that the code arrived."
            ),
        }
        payload.update(proof)
        return self.write_json(
            f"{name}-integration.json",
            {
                "event_id": f"evt-{name}-integration",
                "event_type": "integration_recorded",
                "project": {
                    "project_id": self.project_id,
                    "project_key": self.project_key,
                },
                "scope": [
                    {"repo_id": ref["repo_id"], "component": ref["component"]}
                    for ref in result_ref_set
                ],
                "payload": payload,
            },
        )

    def test_attemptless_movement_advances_the_head_and_closes_nothing(self) -> None:
        initial = self.snapshot("initial")
        review = self.ingest_root_review(initial)
        case_id = review["case_mapping"][0]["case_id"]
        before = load_graph(self.root)
        self.assertEqual("open", before.cases[case_id]["outcome"])
        self.assertEqual({}, before.attempts)

        # Work happens outside the pipeline: no attempt, no integration, just a
        # changed tree.  The graph's head is now behind it.
        self.source.write_text(
            "def run():\n    try:\n        return 1\n    except OSError:\n        return 0\n",
            encoding="utf-8",
        )
        moved = self.snapshot("moved")
        self.assertNotEqual(initial["snapshot_digest"], moved["snapshot_digest"])

        stale_code, stale = self.redo_review_preflight(
            "before-movement", review, moved["ref_set"]
        )
        self.assertEqual(11, stale_code, stale)
        self.assertEqual("stale", stale["status"])
        self.assertIn("STALE_CODE_HEAD:audited_ref_set", stale["reasons"])

        run_id, artifact_id, receipt, receipt_digest = self.record_integration_proof(
            "movement", moved["ref_set"]
        )
        event = self.movement_event(
            "movement",
            expected_ref_set=initial["ref_set"],
            result_ref_set=moved["ref_set"],
            proof={
                "integration_proof_run_id": run_id,
                "integration_proof_artifact_id": artifact_id,
                "integration_proof_digest": receipt_digest,
            },
        )
        exit_code, recorded = self.run_cli(
            "record-integration",
            "--root",
            str(self.root),
            "--event",
            event,
            "--expect",
            ",".join(self.graph_heads()),
            "--receipt-file",
            str(receipt),
        )
        self.assertEqual(0, exit_code, recorded)

        moved_graph = load_graph(self.root)
        self.assertEqual(
            {(ref["repo_id"], ref["component"]): ref for ref in moved["ref_set"]},
            moved_graph.current_refs,
        )
        # The point of the whole test: the movement moved the head and nothing
        # else.  Asserted here, directly after the event, so a state change made
        # by the movement itself fails on its own terms rather than surfacing
        # later as an unrelated preflight status.
        self.assertEqual(
            before.cases[case_id]["outcome"],
            moved_graph.cases[case_id]["outcome"],
            "the movement record changed a case outcome",
        )
        self.assertEqual(
            {}, moved_graph.attempts, "the movement record created an attempt"
        )

        complete_code, complete = self.redo_review_preflight(
            "after-movement", review, moved["ref_set"]
        )
        self.assertEqual(0, complete_code, complete)
        self.assertEqual("complete", complete["status"])

        after = load_graph(self.root)
        self.assertEqual("open", after.cases[case_id]["outcome"])
        self.assertEqual({}, after.attempts)
        self.assertEqual(0, self.run_cli("lint", "--root", str(self.root))[0])

    def test_the_generic_writer_refuses_the_movement_event(self) -> None:
        initial = self.snapshot("initial")
        self.ingest_root_review(initial)
        self.source.write_text("def run():\n    return 2\n", encoding="utf-8")
        moved = self.snapshot("moved")
        run_id, artifact_id, _, receipt_digest = self.record_integration_proof(
            "generic", moved["ref_set"]
        )
        event = self.movement_event(
            "generic",
            expected_ref_set=initial["ref_set"],
            result_ref_set=moved["ref_set"],
            proof={
                "integration_proof_run_id": run_id,
                "integration_proof_artifact_id": artifact_id,
                "integration_proof_digest": receipt_digest,
            },
        )
        exit_code, refused = self.run_cli(
            "append",
            "--root",
            str(self.root),
            "--event",
            event,
            "--expect",
            ",".join(self.graph_heads()),
        )
        self.assertEqual(13, exit_code, refused)
        self.assertIn(
            "PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:integration_recorded:record-integration",
            refused["reasons"],
        )
        self.assertEqual(
            {(ref["repo_id"], ref["component"]): ref for ref in initial["ref_set"]},
            load_graph(self.root).current_refs,
        )

    def assert_movement_rejected_without(
        self, name: str, omitted_field: str, expected_reason: str
    ) -> None:
        """Record a movement whose proof is complete except for one field."""

        initial = self.snapshot("initial")
        self.ingest_root_review(initial)
        self.source.write_text(
            f"def run():\n    return len({name!r})\n", encoding="utf-8"
        )
        moved = self.snapshot("moved")
        run_id, artifact_id, receipt, receipt_digest = self.record_integration_proof(
            name, moved["ref_set"]
        )
        proof = {
            "integration_proof_run_id": run_id,
            "integration_proof_artifact_id": artifact_id,
            "integration_proof_digest": receipt_digest,
        }
        del proof[omitted_field]
        event = self.movement_event(
            name,
            expected_ref_set=initial["ref_set"],
            result_ref_set=moved["ref_set"],
            proof=proof,
        )
        exit_code, rejected = self.run_cli(
            "record-integration",
            "--root",
            str(self.root),
            "--event",
            event,
            "--expect",
            ",".join(self.graph_heads()),
            "--receipt-file",
            str(receipt),
        )
        self.assertNotEqual(0, exit_code, rejected)
        self.assertIn(expected_reason, rejected["reasons"])
        # A rejected movement leaves the head exactly where it was.
        self.assertEqual(
            {(ref["repo_id"], ref["component"]): ref for ref in initial["ref_set"]},
            load_graph(self.root).current_refs,
        )

    def test_movement_without_an_integration_run_is_rejected(self) -> None:
        self.assert_movement_rejected_without(
            "no-run",
            "integration_proof_run_id",
            "MISSING_REF:integration.integration_proof_run_id",
        )

    def test_movement_without_a_receipt_artifact_is_rejected(self) -> None:
        self.assert_movement_rejected_without(
            "no-receipt",
            "integration_proof_artifact_id",
            "MISSING_REF:integration.integration_proof_artifact_id",
        )

    def test_movement_without_a_proof_digest_is_rejected(self) -> None:
        self.assert_movement_rejected_without(
            "no-digest",
            "integration_proof_digest",
            "MISSING_REF:integration.integration_proof_digest",
        )

    def test_movement_with_a_receipt_edited_after_registration_is_rejected(
        self,
    ) -> None:
        initial = self.snapshot("initial")
        self.ingest_root_review(initial)
        self.source.write_text("def run():\n    return 3\n", encoding="utf-8")
        moved = self.snapshot("moved")
        run_id, artifact_id, receipt, receipt_digest = self.record_integration_proof(
            "tampered", moved["ref_set"]
        )
        event = self.movement_event(
            "tampered",
            expected_ref_set=initial["ref_set"],
            result_ref_set=moved["ref_set"],
            proof={
                "integration_proof_run_id": run_id,
                "integration_proof_artifact_id": artifact_id,
                "integration_proof_digest": receipt_digest,
            },
        )
        receipt.write_text(
            "# Movement receipt, rewritten after registration\n", encoding="utf-8"
        )
        exit_code, rejected = self.run_cli(
            "record-integration",
            "--root",
            str(self.root),
            "--event",
            event,
            "--expect",
            ",".join(self.graph_heads()),
            "--receipt-file",
            str(receipt),
        )
        self.assertNotEqual(0, exit_code, rejected)
        self.assertIn("INTEGRATION_RECEIPT_BYTES_MISMATCH", rejected["reasons"])
        self.assertEqual(
            {(ref["repo_id"], ref["component"]): ref for ref in initial["ref_set"]},
            load_graph(self.root).current_refs,
        )


class CarryingAFindingForwardContractTests(ContractTextAssertions):
    """IMPL-3 — what it takes for a finding to survive into the next artifact.

    The rule is enforced by omission rather than by an error: `ingest-findings`
    reads a findings table and nothing else, so a finding written anywhere else
    is not refused, it is simply never seen.  Nothing can fail on the operator's
    behalf, which is why the obligation has to be stated.
    """

    def setUp(self) -> None:
        self.raw = read_repository_file(CONTRACT_PATH)
        self.text = normalized(self.raw)

    def test_carrying_a_finding_forward_is_defined_as_writing_a_row(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**Carrying a finding forward means writing it as a row in the "
            "receiving artifact's own findings table**, under the columns pinned "
            "above. Nothing else carries it.",
            "no longer defines what carrying a finding forward requires",
        )

    def test_prose_outside_the_table_is_named_as_carrying_nothing(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "A `Next step` paragraph, a recommendation, a bullet list or an "
            "appendix is prose this ingress never reads",
            "no longer names the sections that look like carrying but are not",
        )

    def test_the_column_set_is_pinned_exactly_once(self) -> None:
        # The rule above says "the columns pinned above" instead of repeating
        # them.  One statement of the column set is the contract; a second copy
        # is the thing that drifts.
        self.assertEqual(
            1,
            self.text.count('`{"type", "severity", "location", "problem"}`'),
            "the normalized-finding column set must appear exactly once",
        )

    def test_paraphrasing_is_explained_by_the_fingerprint_not_by_style(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**Paraphrasing is not carrying.** The fingerprint covers the "
            "producer plus those four values, so a reworded location or problem "
            "opens a *new* case beside the one it meant to continue.",
            "no longer explains why a paraphrase opens a different case",
        )

    def test_the_producer_half_of_the_fingerprint_is_stated(self) -> None:
        # `review_case_fingerprint` digests the producer alongside the finding,
        # so two producers describing one defect are two cases by construction.
        # A rule that mentioned only the four columns would read as though a
        # verbatim copy re-opens the original case.  It does not.
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "a defect first observed by `extended-code-review` and re-observed in "
            "an `impl-verify` report cannot fingerprint-match, so the carried row "
            "names the original in `related_case_ids` and admits as `related`",
            "no longer states that carrying across producers needs a relation",
        )

    def test_the_producer_is_really_part_of_the_digested_object(self) -> None:
        # Behaviour, not prose: the sentence above is only worth pinning while
        # the fingerprint actually depends on the producer.
        finding = {
            "type": "gap",
            "severity": "medium",
            "location": "a.py",
            "problem": "b",
        }
        self.assertNotEqual(
            review_case_fingerprint("extended-code-review", finding),
            review_case_fingerprint("impl-verify", finding),
        )
        self.assertEqual(
            review_case_fingerprint("extended-code-review", finding),
            review_case_fingerprint("Extended-Code-Review ", finding),
            "the producer is trimmed and lowercased before digesting",
        )

    def test_impl_verify_points_at_the_rule_rather_than_restating_it(self) -> None:
        skill = normalized(read_repository_file(skill_path("impl-verify")))
        self.assert_states(
            "impl-verify/SKILL.md",
            skill,
            "Every finding this run wants to reach the graph belongs in "
            "`## Findings` and nowhere else.",
            "no longer tells the report where a carried finding must land",
        )
        self.assert_states(
            "impl-verify/SKILL.md",
            skill,
            "`### Partial-bootstrap ingress` (`references/lineage-v4.md`)",
            "no longer names the contract section that owns the rule",
        )

    def test_impl_verifys_continuation_facts_disclaim_carrying(self) -> None:
        # The report's continuation-facts section is intentionally facts-only:
        # selection belongs to the shared terminal router.
        self.assert_states(
            "impl-verify/SKILL.md",
            normalized(read_repository_file(skill_path("impl-verify"))),
            "`## Continuation facts` contains no finding or action selection.",
            "no longer keeps continuation facts separate from findings and routing",
        )

    def test_the_rule_stays_out_of_the_report_template(self) -> None:
        # It is an instruction to the run, not a line for the deliverable: the
        # template is copied verbatim into every report, so a procedural
        # paragraph inside the fence ships to the reader as noise.
        skill = read_repository_file(skill_path("impl-verify"))
        template_start = skill.index("## REPORT FORMAT — NORMAL GRAPH FLOW ONLY")
        template_end = skill.index(
            "The `## Semantic retrieval` block makes", template_start
        )
        self.assert_silent_on(
            "impl-verify/SKILL.md",
            normalized(skill[template_start:template_end]),
            "Carrying a finding forward means writing it as a row",
            "states the carry rule inside the template instead of beside it",
        )

    def test_start_impl_gives_its_report_a_findings_table(self) -> None:
        # Positional, not an `in` over the whole file: `## Findings` is also the
        # section the carry paragraph *names*, so an unscoped check would stay
        # green with the table deleted and only the pointer left behind.
        raw = read_start_impl("finalization")
        template = start_impl_report_template(raw)
        self.assert_states(
            START_IMPL_FINALIZATION_PATH,
            normalized(template),
            "## Findings | # | Type | Severity | Location | Problem | Recommendation |",
            "the implementation report template has no findings table to carry a "
            "finding in",
        )
        self.assertLess(
            template.index("## Findings"),
            template.index("## Suggested Memory Updates"),
            f"{START_IMPL_FINALIZATION_PATH}: the findings table left its place in the template",
        )

    def test_start_impl_points_at_the_rule_rather_than_restating_it(self) -> None:
        skill = normalized(read_start_impl("finalization"))
        self.assert_states(
            START_IMPL_FINALIZATION_PATH,
            skill,
            "Every finding this run wants to reach the graph belongs in "
            "`## Findings` and nowhere else.",
            "no longer tells the report where a carried finding must land",
        )
        self.assert_states(
            START_IMPL_FINALIZATION_PATH,
            skill,
            "`### Partial-bootstrap ingress` (`references/lineage-v4.md`)",
            "no longer names the contract section that owns the rule",
        )
        self.assert_states(
            START_IMPL_FINALIZATION_PATH,
            skill,
            "`## Warnings`, `## Deviations from plan` and `## Continuation facts` "
            "state no finding of their own.",
            "no longer disclaims the sections of this report that look like carrying",
        )

    def test_the_rule_stays_out_of_the_start_impl_template(self) -> None:
        # Same reason as impl-verify's: the fence is copied verbatim into every
        # implementation report, so the instruction belongs beside it.
        raw = read_start_impl("finalization")
        self.assert_silent_on(
            START_IMPL_FINALIZATION_PATH,
            normalized(start_impl_report_template(raw)),
            "Carrying a finding forward means writing it as a row",
            "states the carry rule inside the template instead of beside it",
        )


class DigestInputContractTests(ContractTextAssertions):
    """IMPL-6 — the attempt digests, reproduced from the contract's own text.

    A stated convention that its own author cannot re-run is worse than none:
    the guide that planned this workstream published
    ``sha256(canonical_json({…}))`` and computed ``sha256({…})``, because
    :func:`lineage.model.sha256` already canonicalizes.  So these tests do not
    assert that a definition exists — they read the worked example out of the
    document and recompute it.
    """

    WORKED_EXAMPLE = re.compile(
        r'sha256\(\{"hypothesis": "(?P<statement>[^"]+)"\}\)'
        r"\s*=\s*(?P<digest>sha256:[0-9a-f]{64})"
        r"\s*→ hypothesis_id (?P<hypothesis_id>hyp_[0-9a-f]{16})"
    )
    APPROACH_WORKED_EXAMPLE = re.compile(
        r'sha256\(\{"approach": "(?P<statement>[^"]+)"\}\)'
        r"\s*=\s*(?P<digest>sha256:[0-9a-f]{64})"
    )

    def setUp(self) -> None:
        self.raw = read_repository_file(CONTRACT_PATH)
        self.text = normalized(self.raw)

    def test_each_digest_states_one_input(self) -> None:
        for definition in (
            'hypothesis_digest = sha256({"hypothesis": '
            "<the attempt's hypothesis statement>})",
            'root_cause_digest = sha256({"root_cause": '
            "<the attempt's root-cause statement>})",
            'approach_digest = sha256({"approach": '
            "<the attempt's Approach statement>})",
            'evidence_digest = sha256({"attempt_id": <this attempt\'s ID>, '
            '"work_state": <the work state this event records>, '
            '"evidence": <what was run and what it showed>})',
            'hypothesis_id = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]',
        ):
            with self.subTest(definition=definition[:40]):
                self.assert_states(
                    CONTRACT_PATH,
                    self.text,
                    definition,
                    "a digest lost its stated input",
                )

    def test_the_string_that_is_hashed_is_pinned_down_to_its_markers(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "A statement is the sentence as the guide or report prints it with "
            "its label and markers removed — `**Hypothesis:** `, `**Root cause:** `, "
            "`**Approach:** ` and the surrounding `**` are not part of the "
            "digested string — and nothing else changed: no trimming, no case "
            "folding, no re-wrapping.",
            "no longer says exactly which characters are digested",
        )

    def test_the_double_encoding_trap_is_named(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**`sha256` already applies `canonical_json` to its argument**, so "
            "passing `canonical_json(…)` into it digests the JSON text a second "
            "time and yields a value nobody else reproduces.",
            "no longer warns about the one call that broke every prior convention",
        )

    def test_the_worked_example_reproduces_from_the_document(self) -> None:
        match = self.WORKED_EXAMPLE.search(self.text)
        self.assertIsNotNone(
            match, f"{CONTRACT_PATH}: the worked example is gone or reshaped"
        )
        statement = match.group("statement")

        computed = sha256({"hypothesis": statement})

        self.assertEqual(
            match.group("digest"),
            computed,
            "the contract publishes a hypothesis_digest its own rule does not produce",
        )
        self.assertEqual(
            match.group("hypothesis_id"),
            "hyp_" + computed.removeprefix("sha256:")[:16],
            "the published hypothesis_id is not derived from the published digest",
        )

    def test_the_capability_worked_example_reproduces_from_the_document(self) -> None:
        match = self.APPROACH_WORKED_EXAMPLE.search(self.text)
        self.assertIsNotNone(
            match, f"{CONTRACT_PATH}: the approach example is gone or reshaped"
        )
        statement = match.group("statement")

        self.assertEqual(
            match.group("digest"),
            sha256({"approach": statement}),
            "the contract publishes an approach_digest its own rule does not produce",
        )

    def test_the_rejected_convention_really_produces_a_different_value(self) -> None:
        # Why the warning above is worth its space: the two spellings differ by
        # one function call and by every byte of their output.
        statement = "An attempt is one coherent repair strategy."
        self.assertNotEqual(
            sha256({"hypothesis": statement}),
            sha256(canonical_json({"hypothesis": statement})),
        )

    def test_the_unit_is_the_attempt_and_case_ids_stay_out(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**The unit is the attempt, not the card.**",
            "no longer states which unit the hypothesis digests belong to",
        )
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**`case_ids` is deliberately not digested.**",
            "no longer records that the case set is excluded on purpose",
        )

    def test_excluding_case_ids_is_what_keeps_a_narrowed_retry_caught(self) -> None:
        # `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` fires only when the hypothesis
        # and strategy digests repeat. Digesting the case set would give a
        # narrowed retry a fresh digest for an unchanged strategy and walk it
        # straight past the guard — the bypass `## Independent state axes`
        # already forbids in prose.
        statement = "One shared cause, attacked the same way twice."
        wide = sha256({"hypothesis": statement})
        narrowed = sha256({"hypothesis": statement})
        self.assertEqual(wide, narrowed, "the digest must not depend on case scope")

        with_scope_wide = sha256(
            {"case_ids": ["case-a", "case-b"], "hypothesis": statement}
        )
        with_scope_narrow = sha256({"case_ids": ["case-a"], "hypothesis": statement})
        self.assertNotEqual(
            with_scope_wide,
            with_scope_narrow,
            "if this ever becomes equal, the exclusion rule has lost its reason",
        )


class IntegrationCaseScopeContractTests(ContractTextAssertions):
    """IMPL-17 — an integration's `case_ids` is the attempts' exact union.

    `_apply_integration` has enforced this since it was written and no test
    covered it, so the first run to author a receipt before computing the union
    put a contradicted claim into an append-only ledger.
    """

    def setUp(self) -> None:
        self.raw = read_repository_file(CONTRACT_PATH)
        self.text = normalized(self.raw)

    def test_the_union_rule_is_stated_beside_integration_recorded(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**`case_ids` is the exact union of the attached attempts' case "
            "scopes** — not a subset, not a superset, and not a hand-written "
            "summary of what the round felt like it covered",
            "no longer states the integration case-scope rule",
        )

    def test_the_attemptless_case_is_distinguished_rather_than_forgotten(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "With `attempt_ids` empty there is no union to match and the check "
            "does not run",
            "no longer separates the movement record from a repair integration",
        )

    def test_the_ordering_consequence_is_stated(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "**So compute the union first, then write the receipt from it.**",
            "no longer orders the union before the receipt it describes",
        )

    def test_the_executing_skill_states_the_union_at_its_integration_step(self) -> None:
        # The contract owns the rule; the skill is where a run actually writes
        # the receipt, so the sentence has to be at that step and not merely
        # somewhere in the file.  Scoped to the round's post-merge procedure.
        raw = read_start_impl("dispatch")
        _, marker, procedure = raw.partition("**After merging all agents in a round:**")
        self.assertTrue(
            marker, f"{START_IMPL_DISPATCH_PATH}: the round procedure lost its heading"
        )
        procedure = normalized(
            procedure.partition("\n### Worktree loss incident reporting")[0]
        )
        self.assert_states(
            START_IMPL_DISPATCH_PATH,
            procedure,
            "Compute that union before you write anything: `case_ids` must equal "
            "it exactly — not a subset, not a superset "
            "(`INTEGRATION_CASE_SCOPE_MISMATCH`)",
            "the integration step no longer orders the union before the receipt",
        )
        self.assert_states(
            START_IMPL_DISPATCH_PATH,
            procedure,
            "`case_ids` equal to the exact union of the attached attempts' case scopes",
            "the integration event's own field list no longer states the union rule",
        )
        self.assert_silent_on(
            START_IMPL_DISPATCH_PATH,
            procedure,
            "all affected `case_ids`",
            "the superseded wording is back — 'all affected' is not the union",
        )

    def test_the_rule_the_sentence_describes_is_the_rule_the_code_enforces(
        self,
    ) -> None:
        # Pinning prose against an unexercised branch is how a document and its
        # implementation drift apart while every test stays green.
        harness = LedgerHarness()
        self.addCleanup(harness.close)
        case_a, case_b = "case-union-a", "case-union-b"
        for case_id in (case_a, case_b):
            harness.open_case(case_id)
        guide = harness.guide(
            "guide-union", harness.base_refs, case_ids=[case_a, case_b]
        )
        moved = ref_set(
            harness.primary_repo_id, harness.primary_component, "union-after"
        )

        harness.start_attempt(
            "attempt-union", guide, [case_a, case_b], harness.base_refs
        )
        harness.progress_attempt("attempt-union", moved)

        for label, case_ids in (
            ("subset", [case_a]),
            ("superset", [case_a, case_b, "case-union-unrelated"]),
        ):
            with self.subTest(shape=label):
                if label == "superset":
                    harness.open_case("case-union-unrelated")
                with self.assertRaisesRegex(
                    GraphError, "INTEGRATION_CASE_SCOPE_MISMATCH"
                ):
                    harness.integrate(
                        f"union-{label}",
                        operation="cherry_pick",
                        expected_refs=harness.base_refs,
                        result_refs=moved,
                        attempt_ids=["attempt-union"],
                        case_ids=case_ids,
                        reason=f"receipt written before the union was computed ({label})",
                    )

        # The exact union is the only accepted shape.
        harness.integrate(
            "union-exact",
            operation="cherry_pick",
            expected_refs=harness.base_refs,
            result_refs=moved,
            attempt_ids=["attempt-union"],
            case_ids=[case_a, case_b],
            reason="union computed first",
        )
        self.assertEqual(
            "cherry-picked",
            harness.graph.attempts["attempt-union"]["integration_state"],
        )


START_IMPL_PATH = "start-impl/SKILL.md"

# These documents count their own lists in words, and a list that grows without
# its count being updated is the drift this repository has already recorded
# twice.  Enough entries to outlive several more measurements; extend it rather
# than falling back to a literal.
NUMBER_WORDS = {
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
    11: "eleven",
    12: "twelve",
    13: "thirteen",
    14: "fourteen",
    15: "fifteen",
    16: "sixteen",
    17: "seventeen",
    18: "eighteen",
    19: "nineteen",
    20: "twenty",
    21: "twenty-one",
    22: "twenty-two",
    23: "twenty-three",
    24: "twenty-four",
    25: "twenty-five",
    26: "twenty-six",
    27: "twenty-seven",
    28: "twenty-eight",
    29: "twenty-nine",
    30: "thirty",
}


class AttemptUnitContractTests(ContractTextAssertions):
    """IMPL-9 — `start-impl` states what an attempt is a unit of.

    The definition itself belongs to the contract; what is pinned here is that
    the executing skill states it once, that the steps which open and report an
    attempt point at that one statement, and — the half prose cannot carry —
    that the failure mode the statement warns about is the one the code
    produces.
    """

    DEFINITION = (
        "**An attempt is one coherent repair strategy — in practice one "
        "workstream.** Not one per run, and not one per card."
    )

    def setUp(self) -> None:
        self.routing = read_start_impl("routing")
        self.dispatch = read_start_impl("dispatch")
        self.finalization = read_start_impl("finalization")
        self.routing_text = normalized(self.routing)

    def test_the_definition_is_stated_exactly_once(self) -> None:
        # Once, so there is no second place to drift.  The count is over the
        # sentence itself; references to the section by name are not copies.
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            self.routing_text,
            self.DEFINITION,
            "no longer states what an attempt is a unit of",
        )
        self.assertEqual(
            1,
            self.routing_text.count("An attempt is one coherent repair strategy"),
            f"{START_IMPL_ROUTING_PATH}: the definition is restated instead of referenced",
        )

    def test_the_definition_defers_to_the_contract_for_the_digest_inputs(self) -> None:
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            self.routing_text,
            "`references/lineage-v4.md` > `## Case-scoped attempts, integration "
            "proof, and partial verification` owns this definition and the exact "
            "bytes each attempt's hypothesis, strategy, and evidence digests cover.",
            "no longer names the contract that owns the digest inputs",
        )

    def test_the_preflight_and_the_append_steps_refer_to_it(self) -> None:
        for step, path, source, fragment in (
            (
                "1 — the IDs",
                START_IMPL_ROUTING_PATH,
                self.routing_text,
                "Collect these once **per attempt** (`#### The unit of an "
                "attempt`), not once per run",
            ),
            (
                "4 — the append",
                START_IMPL_ROUTING_PATH,
                self.routing_text,
                "Append **one `attempt_started` per attempt** (`#### The unit of "
                "an attempt`)",
            ),
            (
                "5 — the progress append",
                START_IMPL_ROUTING_PATH,
                self.routing_text,
                "Every `attempt_progressed` event names one attempt",
            ),
            (
                "the round procedure",
                START_IMPL_DISPATCH_PATH,
                normalized(self.dispatch),
                "**Open one attempt per workstream in the ready layer**",
            ),
        ):
            with self.subTest(step=step):
                self.assert_states(
                    path,
                    source,
                    fragment,
                    "no longer refers to the attempt unit where it opens an attempt",
                )

    def test_the_report_lineage_block_is_a_list(self) -> None:
        for fragment in (
            "- **Attempts:** one entry per attempt, in the order they were opened:",
            "- [... one such entry per attempt, including the deferral attempt "
            "if the round opened one]",
            "**The attempt list has one entry per attempt and never a merged one "
            "for the round**",
        ):
            with self.subTest(fragment=fragment[:40]):
                self.assert_states(
                    START_IMPL_FINALIZATION_PATH,
                    normalized(self.finalization),
                    fragment,
                    "the report template cannot express more than one attempt",
                )

    def test_the_lineage_block_keeps_the_anchor_impl_verify_reads(self) -> None:
        # `impl-verify/SKILL.md` scopes a verification from "the same anchors the
        # report prints on its `**Base / expected / result refs:**` line".  The
        # line moved inside the per-attempt entry; the label must not move with
        # it, or that instruction points at nothing.
        self.assert_states(
            START_IMPL_FINALIZATION_PATH,
            normalized(self.finalization),
            "**Base / expected / result refs:**",
            "dropped the ref-triple label impl-verify scopes from",
        )
        self.assert_states(
            "impl-verify/SKILL.md",
            normalized(read_repository_file("impl-verify/SKILL.md")),
            "**Base / expected / result refs:**",
            "no longer reads the label this test protects",
        )

    def test_one_attempt_over_the_whole_run_burns_the_worked_cards_hypothesis(
        self,
    ) -> None:
        # The reason the unit matters, executed rather than asserted: a single
        # attempt spanning two cards carries one work state, so the card that
        # failed marks the card that worked, and the narrowed retry — the
        # obvious next move — is refused.
        harness = LedgerHarness()
        self.addCleanup(harness.close)
        worked, failed = "case-card-worked", "case-card-failed"
        for case_id in (worked, failed):
            harness.open_case(case_id)
        guide = harness.guide(
            "guide-unit", harness.base_refs, case_ids=[worked, failed]
        )

        harness.start_attempt(
            "attempt-whole-run",
            guide,
            [worked, failed],
            harness.base_refs,
            hypothesis="one-strategy-for-everything",
            root_cause="one-root-cause-for-everything",
        )
        harness.append(
            "evt-progress-whole-run",
            "attempt_progressed",
            {
                "attempt_id": "attempt-whole-run",
                "case_ids": [failed, worked],
                "work_state": "blocked",
                "result_ref_set": harness.base_refs,
                "evidence_state": "failed",
                "evidence_digest": digest("whole-run-progress"),
            },
            scope=harness.scope(harness.base_refs),
        )

        graph = harness.graph
        self.assertEqual(
            "blocked",
            graph.cases[worked]["work_state"],
            "a card that worked must not inherit another card's failure",
        )

        # Narrowing to the card that worked does not clear the guard, because
        # `case_ids` is not part of either digest.
        with self.assertRaisesRegex(GraphError, "BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS"):
            harness.start_attempt(
                "attempt-retry-narrowed",
                guide,
                [worked],
                harness.base_refs,
                hypothesis="one-strategy-for-everything",
                root_cause="one-root-cause-for-everything",
            )

        # One attempt per repair strategy is the shape that keeps the working
        # card's strategy available.
        harness.start_attempt(
            "attempt-per-strategy",
            guide,
            [worked],
            harness.base_refs,
            hypothesis="the-strategy-that-worked",
            root_cause="the-cause-that-card-actually-had",
        )
        self.assertIn("attempt-per-strategy", harness.graph.attempts)


class CrossFileDeferralContractTests(ContractTextAssertions):
    """IMPL-11 — which instrument records cross-file work, and when.

    The v3 round invented a deferral attempt because it noticed the leftover
    too late.  The rule is therefore about timing, and the deadline the code
    actually enforces is earlier than the one the finding named: an attempt
    stops accepting records at `implemented`, not at integration.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("dispatch")
        self.text = normalized(self.raw)

    def test_the_deferral_attempt_is_a_named_step_with_its_scoping_rule(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "#### Cross-file work an agent could not apply",
            "the round procedure no longer names the cross-file case at all",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "open a **deferral attempt** at the end of the round: one attempt "
            "scoped to every case whose cross-file DoD was deferred, carrying its "
            "own hypothesis plus the applicable root cause or approach naming the "
            "deferral rather than the original repair.",
            "no longer scopes the deferral attempt",
        )

    def test_the_deferral_attempts_own_head_precondition_is_stated(self) -> None:
        # A deferral attempt is an attempt: it obeys the same head rule as any
        # other, so whether it can join this round's integration depends on
        # whether that integration has already moved the head.
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Opened before the round's `integration_recorded`, it joins that "
            "integration like any other attempt of the round; opened after, the "
            "head has already moved and it is simply the next round's first "
            "attempt",
            "does not say which integration a deferral attempt belongs to",
        )

    def test_the_instrument_is_chosen_by_timing_not_by_the_work_being_cross_file(
        self,
    ) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Which instrument records that work depends only on when you notice it**",
            "no longer says what decides between the two instruments",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Integration is not the deadline — `implemented` is, and it comes first.",
            "names the wrong deadline, or none",
        )

    def test_the_preferred_ordering_avoids_the_deferral_attempt(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**So order the round: merge → apply cross-file deferrals → progress "
            "each attempt → integrate.**",
            "no longer states the ordering that makes a deferral attempt unnecessary",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Every deferral applied before the progress append needs no deferral "
            "attempt.",
            "no longer says which orderings need no deferral attempt",
        )

    def test_the_rejected_alternative_is_recorded_with_its_reason(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Rejected alternative: hold an attempt's integration open until "
            "every DoD item it raised is applied.**",
            "no longer records the alternative that was rejected",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Blocking it on the slowest cross-file item stalls every workstream "
            "of the next round behind one sentence.",
            "records the rejected alternative without its reason",
        )

    def test_a_movement_record_never_substitutes_for_the_work(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**A movement record never substitutes for the work.**",
            "no longer forbids substituting a movement record for a repair",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "the honest ledger is that event **plus** a real attempt over the "
            "same cases afterwards.",
            "no longer says what an honest record of a movement-carried repair is",
        )

    def test_the_agent_reports_the_text_the_merge_applies(self) -> None:
        # Without this slot the preferred ordering has no input: the
        # orchestrator would have nothing to apply at merge time.
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Required sentences for files I do not own: {exact text + target "
            "file, or none}",
            "the workstream report has no slot for deferred cross-file text",
        )

    def test_implemented_closes_the_attempt_before_any_integration(self) -> None:
        harness = LedgerHarness()
        self.addCleanup(harness.close)
        case_id = "case-cross-file"
        harness.open_case(case_id)
        guide = harness.guide("guide-deferral", harness.base_refs, case_ids=[case_id])
        moved = ref_set(
            harness.primary_repo_id, harness.primary_component, "deferral-after"
        )

        harness.start_attempt("attempt-raiser", guide, [case_id], harness.base_refs)
        harness.progress_attempt("attempt-raiser", moved)

        # No integration has been recorded yet, and the attempt is already
        # closed to further records — which is why the deferral rule keys on
        # `implemented` and not on the merge.
        self.assertEqual(
            [], harness.graph.attempts["attempt-raiser"]["integration_records"]
        )
        with self.assertRaisesRegex(GraphError, "INVALID_WORK_STATE_TRANSITION"):
            harness.append(
                "evt-progress-raiser-leftover",
                "attempt_progressed",
                {
                    "attempt_id": "attempt-raiser",
                    "case_ids": [case_id],
                    "work_state": "implemented",
                    "result_ref_set": moved,
                    "evidence_state": "unverified",
                    "evidence_digest": digest("leftover-dod"),
                },
                scope=harness.scope(moved),
            )

        # The deferral attempt is the remaining instrument: same case, its own
        # hypothesis and root cause.
        harness.start_attempt(
            "attempt-deferral",
            guide,
            [case_id],
            harness.base_refs,
            hypothesis="the-deferred-sentence-itself",
            root_cause="exclusive-file-ownership-deferred-it",
        )
        self.assertIn("attempt-deferral", harness.graph.attempts)


class RoundAttemptLifecycleContractTests(ContractTextAssertions):
    """IMPL-21 — when a round's attempts come into existence, and why then.

    Both halves of the ordering are enforced, in two different places, and
    neither error message explains the other.  The expensive shape is the
    second one: the attempt starts cleanly and is refused only at its own
    round's integration, with the work already finished.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("dispatch")
        self.text = normalized(self.raw)

    def test_the_round_procedure_names_when_attempts_open(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "#### When attempts come into existence",
            "the round procedure no longer says when attempts are opened",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Open a round's attempts after the previous round's integration, "
            "never before.**",
            "no longer states the ordering itself",
        )

    def test_every_rule_that_forces_the_ordering_is_named(self) -> None:
        for rule in (
            "`attempt_started` requires `base_ref_set == head_ref_set == "
            "expected_head_set` and that set to be the graph's recorded code "
            "head, or it raises `STALE_CODE_HEAD:attempt`.",
            "`integration_recorded` requires its own `expected_head_set` to be "
            "that same recorded head, **and** every attached attempt's "
            "`expected_head_set` to equal it — `INTEGRATION_ATTEMPT_HEAD_MISMATCH`.",
            "A recorded integration then advances the head to its `result_ref_set`.",
        ):
            with self.subTest(rule=rule[:40]):
                self.assert_states(
                    START_IMPL_PATH,
                    self.text,
                    rule,
                    "one of the three rules that compose into the ordering is gone",
                )

    def test_the_expensive_failure_mode_is_stated(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "It starts cleanly and is refused at its own round's integration, "
            "after its work is done",
            "no longer says why opening early is worse than it looks",
        )

    def test_the_progress_append_is_ordered_inside_the_merge_protocol(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Append one `attempt_progressed` per attempt**, before the "
            "integration and after the round commit its `result_ref_set` names.",
            "the merge protocol no longer orders the progress append",
        )

    def test_an_attempt_opened_before_the_previous_integration_cannot_be_integrated(
        self,
    ) -> None:
        harness = LedgerHarness()
        self.addCleanup(harness.close)
        first, second = "case-round-one", "case-round-two"
        for case_id in (first, second):
            harness.open_case(case_id)
        guide = harness.guide(
            "guide-rounds", harness.base_refs, case_ids=[first, second]
        )
        after_round_one = ref_set(
            harness.primary_repo_id, harness.primary_component, "round-one-result"
        )
        after_round_two = ref_set(
            harness.primary_repo_id, harness.primary_component, "round-two-result"
        )

        # Opened too early: legal at this moment, and pinned to a head round 1
        # is about to leave.
        harness.start_attempt(
            "attempt-round-two-early",
            guide,
            [second],
            harness.base_refs,
            hypothesis="round-two-strategy",
            root_cause="round-two-cause",
        )

        harness.start_attempt("attempt-round-one", guide, [first], harness.base_refs)
        harness.progress_attempt("attempt-round-one", after_round_one)
        harness.integrate(
            "round-one",
            operation="merge",
            expected_refs=harness.base_refs,
            result_refs=after_round_one,
            attempt_ids=["attempt-round-one"],
            reason="round 1",
        )

        # Half one: a fresh attempt at the abandoned head is refused outright.
        with self.assertRaisesRegex(GraphError, "STALE_CODE_HEAD:attempt"):
            harness.start_attempt(
                "attempt-at-stale-head",
                guide,
                [second],
                harness.base_refs,
                hypothesis="opened-against-yesterdays-head",
                root_cause="round-two-cause",
            )

        # Half two, and the expensive one: the early attempt finishes its work
        # and is refused only at the integration that was supposed to carry it.
        harness.progress_attempt("attempt-round-two-early", after_round_two)
        with self.assertRaisesRegex(GraphError, "INTEGRATION_ATTEMPT_HEAD_MISMATCH"):
            harness.integrate(
                "round-two-early",
                operation="merge",
                expected_refs=after_round_one,
                result_refs=after_round_two,
                attempt_ids=["attempt-round-two-early"],
                reason="round 2 with an attempt opened before round 1 integrated",
            )

        # Opened after the previous integration, the same round integrates.
        harness.start_attempt(
            "attempt-round-two-late",
            guide,
            [second],
            after_round_one,
            hypothesis="round-two-strategy-opened-in-order",
            root_cause="round-two-cause",
        )
        harness.progress_attempt("attempt-round-two-late", after_round_two)
        harness.integrate(
            "round-two",
            operation="merge",
            expected_refs=after_round_one,
            result_refs=after_round_two,
            attempt_ids=["attempt-round-two-late"],
            reason="round 2",
        )
        self.assertEqual(
            "merged",
            harness.graph.attempts["attempt-round-two-late"]["integration_state"],
        )


class SnapshotOrderingContractTests(ContractTextAssertions):
    """IMPL-12 — the run's last snapshot follows the run's last in-scope write.

    The rule is prose, but the file list it depends on is not: it is derived
    from `DEFAULT_EXCLUSIONS`, which is code.  So the exact-string pins here are
    paired with a check that the tuple the prose enumerates is the tuple
    `lineage/snapshot.py` actually holds — the pairing that stops the skill from
    listing an exclusion set the snapshotter has since changed.
    """

    RULE = (
        "**The last snapshot a run takes must follow every write this run makes "
        "inside the audited tree.**"
    )
    ORDER = (
        "**So the run's last round is ordered: merge → apply cross-file "
        "deferrals → final check → update CLAUDE.md → version bump and changelog "
        "→ round commit → progress → integrate.**"
    )

    def setUp(self) -> None:
        self.raw = read_start_impl("finalization")
        self.dispatch = read_start_impl("dispatch")
        self.text = normalized(self.raw)

    def test_the_rule_is_one_named_section(self) -> None:
        # Raw, not normalized: the merge protocol cites this heading verbatim.
        self.assertIn(
            "\n### The last snapshot follows the last in-scope write\n", self.raw
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            self.RULE,
            "the ordering rule itself is gone",
        )

    def test_the_consequence_of_breaking_it_is_named(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "the recorded head describing a tree that no longer exists, and the "
            "next skill opens on `STALE_CODE_HEAD`",
            "no longer says what a late write costs",
        )

    def test_the_in_scope_files_are_listed(self) -> None:
        for path in ("`CLAUDE.md`", "`version.txt`", "`CHANGELOG.md`"):
            with self.subTest(path=path):
                self.assert_states(
                    START_IMPL_PATH,
                    self.text,
                    path,
                    "an in-scope file dropped out of the list",
                )

    def test_the_reader_is_told_how_to_derive_their_own_scope(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**The exclusion set is a per-project convention, not a constant**",
            "the file list reads as universal instead of derived",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "read that union once and treat every path it does not exclude as in scope",
            "no longer says how to derive the scope in another repository",
        )

    def test_the_order_is_stated_so_the_rule_holds_by_construction(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            self.ORDER,
            "the last round's order is no longer spelled out",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "by construction instead of by care",
            "the ordering reads as advice rather than as structure",
        )

    def test_the_merge_protocol_pulls_the_writes_before_the_round_commit(self) -> None:
        # Without this the rule is stated in a section the merge protocol never
        # reaches, which is exactly the defect: correct prose, wrong order.
        self.assert_states(
            START_IMPL_DISPATCH_PATH,
            normalized(self.dispatch),
            "**If this is the run's last round, do `## AFTER ALL CARDS`'s "
            "in-scope writes before this commit**",
            "the merge protocol no longer pulls the mandatory writes forward",
        )

    def test_the_rejected_alternative_is_recorded_with_its_reason(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "a movement record asserts that code moved outside the pipeline, and "
            "this code did not",
            "the second-snapshot alternative is no longer refused, or not explained",
        )

    def test_the_enumerated_exclusions_are_the_ones_the_snapshotter_holds(self) -> None:
        # The half prose cannot carry: the skill names the default exclusions to
        # derive its file list, so a change to the tuple must break this test
        # rather than silently leave the skill describing an older audited tree.
        from lineage.snapshot import DEFAULT_EXCLUSIONS

        self.assertEqual(
            (
                ".git",
                ".review-lineage",
                "__pycache__",
                ".pytest_cache",
                ".claude/worktrees",
                ".DS_Store",
            ),
            DEFAULT_EXCLUSIONS,
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "`.git`, `.review-lineage`, `__pycache__`, `.pytest_cache`, "
            "`.claude/worktrees` and `.DS_Store` from the defaults, plus "
            "`.claude/settings.local.json`, `docs/audits`, `docs/impl-guides` and bare "
            "`node_modules` directories from the recorded set",
            "the enumerated union drifted from DEFAULT_EXCLUSIONS",
        )
        # The second half the prose above now depends on: the recorded paths it
        # attributes to the recorded set must actually be in the recorded set,
        # or the sentence is pinned to a source that no longer says it.  Read
        # by containment, never by equality — the file is a project convention
        # and a fourth entry is a legitimate edit, not a regression.
        recorded = json.loads(
            read_repository_file(".review-lineage/snapshot-exclusions.json")
        )
        recorded_paths = {entry["path"] for entry in recorded["exclusions"]}
        self.assertLessEqual(
            {
                ".claude/settings.local.json",
                "docs/audits",
                "docs/impl-guides",
                "node_modules",
            },
            recorded_paths,
        )

    def test_the_run_exclusions_really_leave_the_reports_outside_the_tree(self) -> None:
        # `docs/impl-guides` must be excludable, or the implementation report
        # would itself be an in-scope write and the stated order unachievable.
        from lineage.snapshot import _normalise_exclusions

        union = set(_normalise_exclusions(["docs/audits", "docs/impl-guides"]))
        self.assertLessEqual(
            {
                ".git",
                ".review-lineage",
                "__pycache__",
                ".pytest_cache",
                ".claude/worktrees",
                ".DS_Store",
                "docs/audits",
                "docs/impl-guides",
            },
            union,
        )

    # IMPL-3 — the same section stated a rule and then generalized from this
    # repository's own union.  Everything below is scoped to the section, since
    # the merge protocol cites it by heading three screens earlier.
    def section_text(self) -> str:
        return section(
            self.raw,
            "### The last snapshot follows the last in-scope write",
            "### Final check",
        )

    def test_the_example_is_labelled_as_one_rather_than_stated_as_the_rule(
        self,
    ) -> None:
        body = self.section_text()
        self.assertIn(
            "**The rule is the derivation; everything below it is a worked example.**",
            body,
            f"{START_IMPL_PATH}: the rule and the example are fused again",
        )
        self.assertIn(
            "**Worked example, `docs/` excluded — this toolkit's own repository.**",
            body,
            f"{START_IMPL_PATH}: this repository's union is no longer marked as an example",
        )

    def test_the_variant_for_a_project_with_docs_in_scope_exists(self) -> None:
        body = self.section_text()
        self.assertIn(
            "**Worked example, `docs/` in scope — a project whose runs pass no "
            "exclusions of their own.**",
            body,
            f"{START_IMPL_PATH}: the defaults-only project has no worked variant",
        )
        self.assertIn(
            "**Order that run's last round: merge → apply cross-file deferrals → "
            "final check → update CLAUDE.md → version bump and changelog → write "
            "the integration receipt and the implementation report → round commit "
            "→ progress → integrate → register both on the ref set that commit "
            "produced.**",
            body,
            f"{START_IMPL_PATH}: the variant states no ordering of its own",
        )
        self.assertIn(
            "The round artifacts move ahead of the snapshot, and each is registered "
            "on a ref set that already contains it.",
            body,
            f"{START_IMPL_PATH}: the variant no longer says what makes it correct",
        )

    def test_the_two_orderings_are_told_apart_by_the_readers_own_union(self) -> None:
        # Distinguishability is the point: a reader who knows only their own
        # exclusion set must be able to pick a side without knowing this repo's.
        self.assertIn(
            "One question settles which example you are in: **is the directory "
            "this run writes its round artifacts to — the implementation report "
            "and the integration receipts — inside your union or outside it?**",
            self.section_text(),
            f"{START_IMPL_PATH}: nothing tells the reader which example applies to them",
        )

    def test_the_variant_states_why_registration_is_never_an_in_scope_write(
        self,
    ) -> None:
        self.assertIn(
            "**Registering an artifact is never an in-scope write, in any project.**",
            self.section_text(),
            f"{START_IMPL_PATH}: the variant no longer says which steps move and which stay",
        )

    def test_registration_really_cannot_enter_any_audited_tree(self) -> None:
        # The half prose cannot carry.  The variant leaves the registrations
        # where they are *because* `.review-lineage` is undroppable; if a caller
        # could drop it, the variant would be wrong rather than merely unproven.
        from lineage.snapshot import _normalise_exclusions

        for attempt in ([], ["docs"], [".review-lineage"], ["src", "docs/audits"]):
            with self.subTest(exclusions=attempt):
                self.assertIn(".review-lineage", _normalise_exclusions(attempt))

    def test_the_self_reference_trap_of_the_variant_is_named(self) -> None:
        self.assertIn(
            "**A document inside the audited tree cannot print the digest of the "
            "ref set that contains it**",
            self.section_text(),
            f"{START_IMPL_PATH}: the variant leaves its own fixpoint unstated",
        )


class WorktreeTeardownContractTests(ContractTextAssertions):
    """IMPL-13 — the round procedure removes the worktrees it created."""

    def setUp(self) -> None:
        self.raw = read_start_impl("dispatch")
        self.text = normalized(self.raw)

    def test_the_round_procedure_removes_worktrees(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Remove the round's worktrees.** For each path under "
            "`.claude/worktrees`, run `git worktree remove --force {path}`, then "
            "`git worktree prune` once.",
            "the round procedure no longer removes the worktrees it created",
        )

    def test_removal_is_ordered_after_the_commits_are_safe(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "removing a worktree deletes its branch too",
            "no longer says why the removal cannot come earlier",
        )

    def test_the_exclusion_is_kept_as_defence_in_depth(self) -> None:
        # The card is explicit that this step must not be sold as the fix for
        # snapshot poisoning; `DEFAULT_EXCLUSIONS` still owns that.
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "that exclusion stays where it is as defence in depth",
            "the teardown step reads as a replacement for the exclusion",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "this step exists because worktrees otherwise accumulate across rounds",
            "the reason for the teardown drifted back to snapshot correctness",
        )

    def test_the_snapshotter_still_excludes_worktrees_itself(self) -> None:
        from lineage.snapshot import DEFAULT_EXCLUSIONS

        self.assertIn(".claude/worktrees", DEFAULT_EXCLUSIONS)


class MergePreconditionContractTests(ContractTextAssertions):
    """IMPL-14 — what must be true of the tree before agents branch from it.

    Two failures, one cause.  The dirty-tree half is recoverable and merely
    expensive; the untracked-input half hands an agent a prompt naming a file
    its worktree does not contain, and is not recoverable from inside the
    agent.  Both are pinned, because a fix that covers only the named half
    leaves the worse one unstated.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("dispatch")
        self.text = normalized(self.raw)

    def test_the_precondition_is_a_named_section_in_before_you_start(self) -> None:
        self.assertIn("### The tree the agents branch from\n", self.raw)
        before, _, after = self.raw.partition("\n## PARALLEL EXECUTION\n")
        self.assertIn("### The tree the agents branch from", before)
        self.assertNotIn("### The tree the agents branch from", after)

    def test_the_dirty_tree_half_states_the_refusal(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Uncommitted work on the paths a pick touches blocks the merge.**",
            "the dirty-tree precondition is gone",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "`git cherry-pick` does not merge into a dirty path — it refuses outright",
            "no longer says that cherry-pick refuses rather than merging",
        )

    def test_committing_is_named_as_the_operators_decision(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Whether to commit is the operator's decision, not yours**",
            "the skill now commits someone else's pending work on its own authority",
        )

    def test_the_untracked_input_half_is_stated(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Untracked files are invisible inside a worktree.**",
            "the invisible-input half is gone — the half no agent can recover from",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Compile the worker brief in the main checkout before launch; never "
            "work around an unavailable guide or source report by passing its "
            "path to a worker.",
            "no longer keeps guide and source-report paths out of a worker",
        )
        brief = compile_start_impl_worker_brief(REPOSITORY_ROOT)
        rendered = json.dumps(brief, sort_keys=True, separators=(",", ":"))
        for forbidden in ("guide_path", "source_report", "phase_document"):
            with self.subTest(field=forbidden):
                self.assert_silent_on(
                    "compiled start-impl worker JSON",
                    rendered,
                    forbidden,
                    "an unavailable orchestration input leaked into a worker brief",
                )

    def test_the_fallback_carries_its_loss_warning_at_the_point_of_use(self) -> None:
        # Point of use, not a general caveat elsewhere: the paragraph must
        # follow the `cp` block it is warning about.
        _, _, after_cp = self.raw.partition(
            "cp <worktree_path>/<changed_file> <main_path>/<changed_file>"
        )
        self.assertIn("**This fallback is lossy by construction.**", after_cp[:900])
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "it runs no three-way merge",
            "the fallback no longer says what is lost",
        )

    def test_the_fallback_is_refused_as_a_way_around_a_refusal(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "never as a way around a cherry-pick that refused",
            "the fallback is no longer fenced off from the dirty-tree case",
        )


class AgentBaseVerificationContractTests(ContractTextAssertions):
    """IMPL-15 — the expected base, stated to the agent and checked by the merge.

    The two `git merge-base --is-ancestor` uses in this skill are not
    interchangeable, and the file now says which is which.  Pinned here so a
    later edit cannot quietly reintroduce the ancestry test into the sweep.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("dispatch")
        self.routing = read_start_impl("routing")
        self.text = normalized(self.raw)
        self.brief = compile_start_impl_worker_brief(REPOSITORY_ROOT)

    def test_the_agent_briefing_block_is_a_named_section(self) -> None:
        self.assertIn("\n### The expected base in the compiler input\n", self.raw)

    def test_the_agent_prompt_list_carries_the_block(self) -> None:
        exact_base = self.brief["exact_base"]
        self.assertIsInstance(exact_base, dict)
        assert isinstance(exact_base, dict)
        verification = exact_base["verification"]
        self.assertIsInstance(verification, dict)
        assert isinstance(verification, dict)
        self.assertEqual("a798670", exact_base["git_commit"])
        self.assertEqual(
            "Started from base: {the commit the agent verified BASE_OK against}",
            verification["report_field"],
            "the compiled worker JSON no longer carries the expected-base report field",
        )

    def test_the_agent_verifies_before_writing(self) -> None:
        exact_base = self.brief["exact_base"]
        self.assertIsInstance(exact_base, dict)
        assert isinstance(exact_base, dict)
        verification = exact_base["verification"]
        self.assertIsInstance(verification, dict)
        assert isinstance(verification, dict)
        self.assertEqual(
            [
                "git rev-parse HEAD",
                'test -z "$(git status --porcelain)" || { echo BASE_DIRTY; exit 1; }',
                "git merge-base --is-ancestor a798670 HEAD && echo BASE_OK || { echo BASE_STALE; exit 1; }",
            ],
            verification["before_writing_commands"],
            "the compiled worker JSON no longer carries its base verification",
        )
        self.assertEqual(
            "Proceed only when git status --porcelain is empty; any output is "
            "BASE_DIRTY and must stop the worker before it writes.",
            verification["clean_worktree_rule"],
            "the compiled worker JSON no longer refuses a dirty base",
        )

    def test_the_non_destructive_recovery_comes_first(self) -> None:
        # Measured: `git reset --hard` is denied in this harness, and both
        # recoveries that worked were non-destructive.  Order is the contract.
        exact_base = self.brief["exact_base"]
        self.assertIsInstance(exact_base, dict)
        assert isinstance(exact_base, dict)
        verification = exact_base["verification"]
        self.assertIsInstance(verification, dict)
        assert isinstance(verification, dict)
        self.assertEqual(
            ["git merge --ff-only a798670", "git checkout a798670"],
            verification["if_stale_without_own_commits"],
            "the compiled worker JSON no longer orders non-destructive recovery",
        )
        self.assertEqual(
            "Do not use git reset --hard; it discards work silently.",
            verification["prohibition"],
            "the compiled worker JSON no longer refuses destructive recovery",
        )

    def test_the_measured_failure_rate_is_kept(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**five were created 24 commits behind** and one was current",
            "the measurement that justifies this check was dropped",
        )

    def test_the_orchestrator_checks_each_commit_before_picking_it(self) -> None:
        # Scoped to the merge protocol on purpose.  The same sentence appears
        # again as a cross-reference in the agent-briefing section, so an
        # unscoped `in` check stays green when the instruction itself is
        # deleted and only the pointer to it survives.
        _, marker, protocol = self.raw.partition(
            "**How to merge after agents complete:**"
        )
        self.assertTrue(
            marker, f"{START_IMPL_PATH}: the merge protocol lost its heading"
        )
        protocol = protocol.partition("\nPrimary path — cherry-pick")[0]
        self.assertIn("**Before each pick, verify the commit's base.**", protocol)
        self.assertIn(
            "git merge-base --is-ancestor <expected-base> <agent-commit>", protocol
        )

    def test_the_failure_branch_is_named_and_is_not_conflict_resolution(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Do not pick it.**",
            "the check has no failure branch",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "a wrong-base commit is precisely the case that produces *no* conflicts",
            "no longer explains why conflict resolution does not cover this",
        )

    def test_the_sweep_asks_whether_the_work_landed_not_whether_it_is_an_ancestor(
        self,
    ) -> None:
        # The unplanned occurrence: `git cherry-pick` mints new hashes, so the
        # ancestry test cannot answer the sweep's question at all.
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            normalized(self.routing),
            "**Do not test this with `git merge-base --is-ancestor {tag} main`.**",
            "the sweep's ancestry test was reintroduced",
        )
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            normalized(self.routing),
            "which mints a **new commit hash** for every commit it replays",
            "no longer says why the ancestry test cannot work there",
        )
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            normalized(self.routing),
            "git cherry main {tag}",
            "the sweep lost the command that actually answers its question",
        )

    def test_the_two_ancestry_uses_are_told_apart(self) -> None:
        self.assert_states(
            START_IMPL_DISPATCH_PATH,
            self.text,
            "That is what makes it sound here and unsuitable for the patch-identity "
            "inventory",
            "the correct and incorrect uses of the same command are no longer distinguished",
        )

    def test_the_conservative_false_alarm_is_disclosed(self) -> None:
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            normalized(self.routing),
            "a commit whose content was edited during conflict resolution has a "
            "different patch id and reports `+`",
            "the replacement is presented as exact when it is conservative",
        )

    # IMPL-6 — the block was a recommendation carrying one round's anecdote.
    # Scoped to the briefing section: the merge protocol and the report format
    # both cite this rule, so an unscoped check survives its deletion.
    def briefing(self) -> str:
        return section(
            self.raw,
            "### The expected base in the compiler input",
            "### The ledger rule in the compiler input",
        )

    def test_the_block_is_a_condition_of_a_correct_round(self) -> None:
        self.assertIn(
            "**A round in which any agent was not given and did not verify its "
            "expected base is not a correct round.**",
            self.briefing(),
            f"{START_IMPL_PATH}: the expected base is a recommendation again",
        )
        self.assertIn(
            "This is a condition, not a recommendation",
            self.briefing(),
            f"{START_IMPL_PATH}: nothing says the block is not advice",
        )

    def test_the_rate_is_stated_as_a_characteristic_across_three_runs(self) -> None:
        briefing = self.briefing()
        self.assertIn(
            "**characteristic of the harness, not one round's anecdote**",
            briefing,
            f"{START_IMPL_PATH}: the rate reads as one round's anecdote again",
        )
        for measurement in (
            "**3 of 3** agents stale",
            "**5 of 6** agents stale",
            "**9 of 9** agents stale",
        ):
            with self.subTest(measurement=measurement):
                self.assertIn(
                    measurement,
                    briefing,
                    f"{START_IMPL_PATH}: one of the three measurements was dropped",
                )

    def test_the_harness_side_fix_is_named_as_out_of_reach_and_not_promised(
        self,
    ) -> None:
        # Half of this defect cannot be fixed from this repository.  Saying so is
        # the card's deliverable; promising the fix would be the failure.
        briefing = self.briefing()
        self.assertIn(
            "**The durable fix is not available to this toolkit.**",
            briefing,
            f"{START_IMPL_PATH}: the block implies the toolkit could fix the base assignment",
        )
        self.assertIn(
            "assigned by the Claude Code harness, and nothing in this repository "
            "can set it or read it back",
            briefing,
            f"{START_IMPL_PATH}: no longer says who owns the unfixable half",
        )
        self.assertIn(
            "What follows is the **mitigation**",
            briefing,
            f"{START_IMPL_PATH}: the block is presented as the fix rather than the mitigation",
        )

    def test_the_agents_field_and_the_orchestrators_check_are_one_rule(self) -> None:
        self.assertIn(
            "**`Started from base` and the orchestrator's pre-pick check are two "
            "halves of one rule, not two instructions.**",
            self.briefing(),
            f"{START_IMPL_PATH}: the two halves are separate instructions again",
        )
        self.assertIn(
            "the check without the field leaves a refusal with no diagnosis, and "
            "the field without the check is a self-report nothing tests",
            self.briefing(),
            f"{START_IMPL_PATH}: no longer says why neither half is sufficient",
        )

    def test_started_from_base_is_a_field_of_the_report_format(self) -> None:
        # Scoped to the fenced format block: the field is discussed in prose in
        # three other places, so only the fence proves it is a *field*.
        report_format = section(
            self.raw,
            "### Workstream report format (returned by each agent)",
            "### Single-workstream fallback",
        )
        self.assertIn(
            "Started from base: {the commit the agent verified BASE_OK against}",
            report_format,
            f"{START_IMPL_PATH}: the mandatory base field is not in the report format",
        )
        self.assertIn(
            "`Started from base` is mandatory",
            report_format,
            f"{START_IMPL_PATH}: the field is optional again",
        )

    def test_the_merge_protocol_treats_a_missing_field_as_a_failed_check(self) -> None:
        protocol = self.raw.partition("**How to merge after agents complete:**")[2]
        protocol = normalized(protocol.partition("\nPrimary path — cherry-pick")[0])
        self.assertIn(
            "a report missing it fails this step as surely as a nonzero exit status",
            protocol,
            f"{START_IMPL_PATH}: a report with no stated base is picked anyway",
        )

    # IMPL-7 — the same block, guarded by shape rather than by count.  The three
    # rates above are immutable historical measurements and stay pinned
    # literally; a fourth is expected, and what must not drift when it lands is
    # the prose that counts them.  Everything below is derived from the bullets.
    RATE = re.compile(r"\*\*(\d+) of (\d+)\*\* agents stale")

    def rates(self) -> list[tuple[int, int]]:
        found = [(int(a), int(b)) for a, b in self.RATE.findall(self.briefing())]
        self.assertGreaterEqual(
            len(found),
            3,
            f"{START_IMPL_PATH}: the briefing lost a measured stale-base rate",
        )
        return found

    def test_every_stated_rate_is_a_rate(self) -> None:
        # A numerator above its denominator is a typo that reads as a stronger
        # measurement than the one taken, which is this card's whole subject.
        for stale, launched in self.rates():
            with self.subTest(rate=f"{stale}/{launched}"):
                self.assertLessEqual(
                    stale,
                    launched,
                    f"{START_IMPL_PATH}: more agents were stale than were launched",
                )

    def test_the_count_the_prose_states_is_the_number_of_rates_it_lists(self) -> None:
        # The enumeration-drift guard.  Adding a fourth bullet without touching
        # "Three independent measurements" leaves the block miscounting itself.
        stated = re.search(
            r"(\w+) independent measurements, in (\w+) different runs",
            self.briefing(),
        )
        self.assertIsNotNone(
            stated,
            f"{START_IMPL_PATH}: the briefing no longer counts its own measurements",
        )
        assert stated is not None  # for mypy; the assertion above is the real check
        expected = NUMBER_WORDS[len(self.rates())]
        for group in (1, 2):
            with self.subTest(group=group):
                self.assertEqual(
                    stated.group(group).lower(),
                    expected,
                    f"{START_IMPL_PATH}: the stated count disagrees with the rates listed",
                )

    def test_the_recovered_total_is_the_sum_of_the_rates(self) -> None:
        # "Every one of those seventeen agents recovered" is the sentence that
        # carries the argument.  It is 3 + 5 + 9 and nothing keeps it that way.
        stated = re.search(
            r"Every one of those (\w+) agents recovered", self.briefing()
        )
        self.assertIsNotNone(
            stated,
            f"{START_IMPL_PATH}: the briefing stopped saying that every stale agent recovered",
        )
        assert stated is not None  # for mypy; the assertion above is the real check
        self.assertEqual(
            stated.group(1).lower(),
            NUMBER_WORDS[sum(stale for stale, _ in self.rates())],
            f"{START_IMPL_PATH}: the recovered total is not the sum of the stated rates",
        )


class PriorAttemptHistoryContractTests(ContractTextAssertions):
    """IMPL-16 — the history step reads `project-cases`, not the event files.

    The instruction was correct when written and nothing revisited it when the
    command arrived, so the pins here are two-sided: the command must be named
    at the step, and the hand-parsing must be gone from it.  The behavioural
    half checks that the fields the block interpolates are fields the command
    actually returns — a rename in `lineage/projection.py` must break the skill
    that reads it, not sit undetected in prose.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("routing")
        self.dispatch = read_start_impl("dispatch")
        self.text = normalized(self.dispatch)
        _, marker, step = self.raw.partition(
            "8. **Collect prior attempt history for the scoped cases.**"
        )
        self.assertTrue(marker, f"{START_IMPL_PATH}: the history step lost its heading")
        # Scoped to the step: `.review-lineage` is also named legitimately in the
        # snapshot-scope section, so an unscoped `not in` could never pass and an
        # unscoped `in` would keep passing after the step itself was gutted.
        self.step = normalized(step.partition("\n9. ")[0])

    def test_the_step_calls_the_read_only_projection(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.step,
            "python3 references/lineage-v4.py project-cases --root . --case-id "
            "{case_id}",
            "the history step no longer names the command that answers it",
        )

    def test_the_step_no_longer_hand_parses_the_event_log(self) -> None:
        self.assert_silent_on(
            START_IMPL_PATH,
            self.step,
            "read the content-addressed event files",
            "the hand-parsing instruction came back",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.step,
            "**Do not read the event files under `.review-lineage/v4/events` "
            "yourself.**",
            "the step no longer refuses the hand-parsing it replaced",
        )

    def test_the_step_names_the_command_as_the_only_read_path(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.step,
            "`project-cases` is the graph's only read path for per-case history; "
            "it appends nothing and takes no writer lock",
            "no longer says why the projection replaces the event files",
        )

    def test_the_three_answers_that_are_not_history_are_told_apart(self) -> None:
        for label, fragment in (
            (
                "no attempts",
                "`attempt_count: 0` with `NO_ATTEMPT_RECORDED` in `absent` is a "
                "real answer",
            ),
            (
                "wrong id",
                "`unavailable` with `MISSING_REF:case:{id}` means the ID is wrong",
            ),
            (
                "graphless",
                "`unavailable` from a missing ledger is the graphless root: skip "
                "this step and launch without the block, silently.",
            ),
        ):
            with self.subTest(answer=label):
                self.assert_states(
                    START_IMPL_PATH,
                    self.step,
                    fragment,
                    "an empty answer can be misread as attempt history again",
                )

    def test_reading_before_the_append_is_what_excludes_this_runs_attempt(self) -> None:
        # The old step filtered its own attempt out of the parse.  Ordering the
        # read before `attempt_started` removes the filter instead of restating
        # it, so the ordering sentence is the thing to pin.
        self.assert_states(
            START_IMPL_PATH,
            self.step,
            "Run it **before** appending this round's `attempt_started` events "
            "and everything it returns is prior history by construction",
            "the step no longer orders the read before the append",
        )

    def test_the_briefing_block_sources_its_fields_from_the_projection(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "filling every field from the `project-cases` response collected in "
            'step 8 of "Read the plan and establish a baseline" — that response '
            "is the block's only source.",
            "the dead-ends block no longer says where its fields come from",
        )

    def test_every_field_the_block_interpolates_is_one_the_command_returns(
        self,
    ) -> None:
        # The half prose cannot carry.  `project-cases` is run against a real
        # ledger and the placeholder names in the block are matched against the
        # keys it answers with, so a rename in the projection breaks this rather
        # than silently leaving the skill interpolating a field nobody returns.
        from lineage.projection import project_cases

        harness = LedgerHarness()
        self.addCleanup(harness.close)
        case_id = "case-dead-ends"
        harness.open_case(case_id)
        guide = harness.guide("guide-dead-ends", harness.base_refs, case_ids=[case_id])
        harness.start_attempt("attempt-dead-end", guide, [case_id], harness.base_refs)

        projected = project_cases(harness.root, [case_id])
        self.assertEqual("complete", projected["status"], projected)
        case = projected["cases"][0]
        attempt = case["attempts"][0]

        _, _, block = self.dispatch.partition("Known dead ends — {case_id}:")
        block = block.partition("\n```\n")[0]
        for field in (
            "attempt_id",
            "hypothesis_id",
            "hypothesis_digest",
            "root_cause_digest",
            "work_state",
            "evidence_state",
        ):
            with self.subTest(field=field):
                self.assertIn(
                    field, attempt, "project-cases stopped returning this field"
                )
                self.assertIn(
                    "{" + field + "}",
                    block,
                    f"{START_IMPL_PATH}: the block stopped interpolating {field}",
                )
        self.assertIn(
            "attempt_count", case, "project-cases stopped returning the total"
        )
        self.assertIn(
            "{attempt_count}",
            block,
            f"{START_IMPL_PATH}: the block's total is not the projection's field",
        )
        self.assert_states(
            START_IMPL_PATH,
            normalized(block),
            "strategy digest: {root_cause_digest} (root cause for defect history; "
            "approach for capability history)",
            "the historical projection key is no longer rendered with its capability meaning",
        )

    def test_a_case_with_no_attempts_still_answers_rather_than_omitting(self) -> None:
        # The silent branch the skill relies on: `attempt_count: 0` plus a
        # stated reason, never a missing key a reader could take for unknown.
        from lineage.projection import NO_ATTEMPT_RECORDED, project_cases

        harness = LedgerHarness()
        self.addCleanup(harness.close)
        harness.open_case("case-untried")

        case = project_cases(harness.root, ["case-untried"])["cases"][0]
        self.assertEqual(0, case["attempt_count"])
        self.assertEqual([], case["attempts"])
        self.assertIn(NO_ATTEMPT_RECORDED, case["absent"])

        self.assert_states(
            START_IMPL_DISPATCH_PATH,
            self.text,
            "For a case with no prior attempts, emit no `prior_attempt` entry — "
            "no empty block, no note that history is missing.",
            "the skill no longer stays silent on a fresh case",
        )


class CompactProjectCasesTransportContractTests(ContractTextAssertions):
    """IMPL-1 — large read projections have a lossless bounded transport."""

    def setUp(self) -> None:
        self.contract = normalized(read_repository_file(CONTRACT_PATH))
        self.routing = normalized(read_start_impl("routing"))
        self.verify = normalized(read_repository_file("impl-verify/SKILL.md"))

    def test_the_core_contract_keeps_default_stdout_and_names_the_external_mode(
        self,
    ) -> None:
        for fragment in (
            "The default is the complete canonical JSON on stdout and remains "
            "byte-compatible for callers that do not opt in.",
            "`--compact-output /absolute/path/project-cases.json`",
            "rejects a target inside `--root` before it writes any evidence",
            "an `ALREADY_EXISTS` refusal, never followed or replaced.",
            "atomically publishes the same full canonical projection outside the "
            "checkout.",
            "it never copies case rows, graph heads, warnings, or reasons.",
            "external file's path, raw-byte `content_digest`, and `byte_count`",
        ):
            with self.subTest(fragment=fragment):
                self.assert_states(
                    CONTRACT_PATH,
                    self.contract,
                    fragment,
                    "the compact project-cases transport lost a bounded or lossless boundary",
                )

    def test_start_impl_reads_the_full_external_projection_after_digest_check(
        self,
    ) -> None:
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            self.routing,
            "Verify the compact receipt's `content_digest`, then read the full "
            "projection from that external file",
            "start-impl could treat the bounded receipt as attempt history",
        )

    def test_impl_verify_reads_attempt_rows_from_the_external_projection(self) -> None:
        self.assert_states(
            "impl-verify/SKILL.md",
            self.verify,
            "stdout receipt is not a substitute for the attempt rows: verify the "
            "receipt's `content_digest` and read those rows from the external full projection.",
            "impl-verify could derive attempt history from the compact receipt",
        )


class RepeatableLineageBlockContractTests(ContractTextAssertions):
    """IMPL-18 — the Lineage block expresses a multi-round run without improvising.

    The attempt half landed with IMPL-9; what is pinned here is the other two
    axes.  Every label these tests look for is also discussed in the paragraph
    that follows the fence, so each assertion is scoped to the fenced block —
    an unscoped `in` would keep passing with the whole template deleted and
    only the commentary left.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("finalization")
        self.text = normalized(self.raw)
        self.block = normalized(start_impl_lineage_block(self.raw))

    def test_the_integration_entry_is_a_list_with_one_entry_per_event(self) -> None:
        for fragment in (
            "- **Integrations:** one entry per `integration_recorded` that bound "
            "an attempt, in the order they were appended:",
            "- [... one such entry per integration, or `none` with reason if this "
            "run appended none]",
        ):
            with self.subTest(fragment=fragment[:40]):
                self.assert_states(
                    START_IMPL_PATH,
                    self.block,
                    fragment,
                    "the template cannot express more than one integration",
                )
        self.assert_silent_on(
            START_IMPL_PATH,
            self.block,
            "- **Integration proof:** {integration_proof_run_id}",
            "the single run-level proof line is back outside the list",
        )

    def test_each_integration_entry_carries_what_the_event_carries(self) -> None:
        for label, fragment in (
            (
                "operation",
                "operation {merge | cherry_pick | rebase | revert | rollback | override}",
            ),
            ("heads", "**Heads:** {expected_head_set} → {result_ref_set}"),
            (
                "scope",
                "**Attempts bound:** {attempt_ids}; **cases:** {case_ids} — the "
                "exact union of those attempts' scopes",
            ),
            (
                "proof",
                "**Integration proof:** {integration_proof_run_id} / "
                "{integration_proof_artifact_id} at {integration_proof_digest}",
            ),
        ):
            with self.subTest(field=label):
                self.assert_states(
                    START_IMPL_PATH,
                    self.block,
                    fragment,
                    "an integration entry lost a field the event carries",
                )

    def test_the_movement_record_has_its_own_named_slot(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.block,
            "- **Movement records:** one entry per attemptless `manual_hotfix` "
            "this run appended, or `none`:",
            "the movement record has no slot and must be improvised again",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.block,
            "`attempt_ids` and `case_ids` both empty",
            "the movement entry no longer shows what makes it attemptless",
        )

    def test_the_movement_slot_is_kept_when_the_answer_is_none(self) -> None:
        # The run that wrote this template appended zero movement records.  A
        # slot that only appears when it is used is a slot the next run invents.
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Keep the slot when the answer is `none`: it is what distinguishes a "
            "run that moved no code from a run that forgot to say.",
            "the movement slot became conditional on having used it",
        )

    def test_the_amended_paragraph_explains_both_new_lists(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**The integration list has one entry per event, and the proof triple "
            "lives inside it.**",
            "the proof triple's move into the list is unexplained",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**A movement record gets its own list, not a row in the integration "
            "one.**",
            "no longer says why a movement is not an integration row",
        )
        self.assert_silent_on(
            START_IMPL_PATH,
            self.text,
            "`**Integration proof:**` stays outside the list because one "
            "integration binds several attempts.",
            "the superseded sentence survived the change it describes",
        )

    def test_the_template_expresses_this_runs_actual_shape(self) -> None:
        # The DoD is a scale claim, so it is checked as one: fill the template's
        # repeated entries the way a report would and assert the result needs no
        # structure the template does not provide.  Eight attempts and three
        # integrations is what the run that wrote this card actually had.
        block = start_impl_lineage_block(self.raw)
        rendered = []
        for line in block.splitlines():
            stripped = line.strip()
            if stripped.startswith(("- [...", "[...")):
                # The continuation marker is the only thing standing in for
                # repetition; a template without one cannot scale at all.
                rendered.append(("repeat", line))
            else:
                rendered.append(("once", line))
        repeats = [line for kind, line in rendered if kind == "repeat"]
        self.assertEqual(
            3,
            len(repeats),
            "each of attempts, integrations and movement records needs a "
            f"repetition marker; found {repeats}",
        )
        for axis, count, marker in (
            ("attempts", 8, "one such entry per attempt"),
            ("integrations", 3, "one such entry per integration"),
            ("movement records", 1, "one such entry per movement record"),
        ):
            with self.subTest(axis=axis):
                self.assertTrue(
                    any(marker in line for line in repeats),
                    f"{START_IMPL_PATH}: {axis} cannot repeat — no marker for {count} of them",
                )

    def test_the_measured_improvisation_is_kept_as_the_reason(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "eight attempts, three integrations and four code heads reported "
            "under one label, as `Round 1 — … Rounds 2–3 — …`",
            "the measurement that justifies the repeatable block was dropped",
        )


class AgentLedgerScopeContractTests(ContractTextAssertions):
    """IMPL-19 — the ledger in a worktree is not the ledger, and agents are told so.

    The check that matters is negative: the agent-facing material must run no
    graph command.  That is asserted over the section the skill copies into
    every prompt rather than over the file, because the orchestrator's own
    `lint` is legitimate and lives a few hundred lines away.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("dispatch")
        self.execution = read_start_impl("execution")
        self.routing = read_start_impl("routing")
        self.text = normalized(self.raw)
        self.brief = compile_start_impl_worker_brief(REPOSITORY_ROOT)

    def worker_json(self) -> str:
        """The canonical payload, not a phase document, is worker-facing."""

        return json.dumps(self.brief, sort_keys=True, separators=(",", ":"))

    def test_the_block_is_a_named_section(self) -> None:
        self.assertIn("\n### The ledger rule in the compiler input\n", self.raw)

    def test_the_agent_prompt_list_carries_the_block(self) -> None:
        ledger = self.brief["ledger_prohibition"]
        self.assertIsInstance(ledger, dict)
        assert isinstance(ledger, dict)
        self.assertFalse(
            ledger["may_write"],
            "the compiled worker JSON lets a worktree mutate the ledger",
        )
        self.assertEqual(
            "Workers do not write .review-lineage.",
            ledger["rule"],
            "the compiled worker JSON dropped the ledger rule",
        )

    def test_the_pasted_block_refuses_the_graph_commands(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "`.review-lineage/` in your worktree is absent or a stale copy. Do "
            "not run `python3 references/lineage-v4.py lint` / `resolve` / "
            "`append` / `snapshot` or any other graph command",
            "the block no longer names the commands an agent must not run",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "do not treat a result from one as meaningful",
            "an agent may still quote a worktree lint as evidence",
        )

    def test_reading_the_source_is_kept_available(self) -> None:
        # Over-broad refusal is the failure mode on the other side: IMPL-16's
        # own DoD needed the agent to read `lineage/projection.py`.
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Reading `lineage/*.py` as source is a different thing and is "
            "expected: it is how you confirm what a command actually returns.",
            "the ban widened from running the graph to reading the code",
        )

    def test_no_agent_facing_instruction_runs_the_lineage_lint(self) -> None:
        for command in (
            "lineage-v4.py lint",
            "lineage-v4.py resolve",
            "lineage-v4.py append",
        ):
            with self.subTest(command=command):
                self.assert_silent_on(
                    "compiled start-impl worker JSON",
                    self.worker_json(),
                    command,
                    "the actual worker payload runs a graph command",
                )

    def test_the_project_linter_is_told_apart_from_the_graph_lint(self) -> None:
        # The worker is told to run only its card rung; this source phase explains
        # why that is the project linter rather than a worktree graph command.
        self.assert_states(
            START_IMPL_EXECUTION_PATH,
            normalized(self.execution),
            "**Run the project's linter** only when it appears in that card rung.",
            "the project linter instruction was removed instead of disambiguated",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            '**The "linter" of `## HOW TO IMPLEMENT A CARD` is the project\'s '
            "code linter, not this one.**",
            "nothing tells the two lint instructions apart",
        )

    def test_the_orchestrators_own_check_is_declared_unchanged(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "The orchestrator's own checks are unchanged and stay where they are",
            "the block reads as removing the orchestrator's check too",
        )
        # And it really is still there.
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            normalized(self.routing),
            "then run the shared `lint`. Continue only on `complete`.",
            "the orchestrator's preflight lint was removed with the agents'",
        )

    def test_the_measured_failure_is_kept_as_the_reason(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "two agents reported `lint` → `complete` against a five-event ledger "
            "while the main checkout held twenty-seven",
            "the measurement that justifies the block was dropped",
        )


class QualityTierDetectionContractTests(ContractTextAssertions):
    """IMPL-20 — the tier is detected once and carried, not re-derived per prompt.

    Two consumers read the detected line and neither may detect for itself, so
    the pins are positional: the detection must be in `BEFORE YOU START`, and
    the agent-copied step must defer to the prompt rather than re-run the
    Fallback Hierarchy.
    """

    def setUp(self) -> None:
        self.routing = read_start_impl("routing")
        self.execution = read_start_impl("execution")
        self.finalization = read_start_impl("finalization")
        self.text = normalized(self.routing)
        self.brief = compile_start_impl_worker_brief(REPOSITORY_ROOT)

    def test_the_tier_is_detected_in_before_you_start(self) -> None:
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            self.text,
            "**Run existing tests and detect the quality tier — once, here.**",
            "the tier is no longer detected before the first agent launches",
        )
        for path, phase in (
            (START_IMPL_DISPATCH_PATH, read_start_impl("dispatch")),
            (START_IMPL_EXECUTION_PATH, self.execution),
            (START_IMPL_FINALIZATION_PATH, self.finalization),
        ):
            with self.subTest(phase=path):
                self.assert_silent_on(
                    path,
                    normalized(phase),
                    "**Run existing tests and detect the quality tier — once, here.**",
                    "the detection was duplicated outside routing",
                )

    def test_the_detection_defers_to_the_shared_reference(self) -> None:
        # `references/quality-feedback-loop.md` owns the detection procedure;
        # copying it here is the duplication this repo's convention forbids.
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            self.text,
            "following `## How to Detect Quality Scripts` in "
            "`references/quality-feedback-loop.md`",
            "the skill re-implements detection instead of pointing at the reference",
        )

    def test_the_stated_line_has_a_slot_for_every_gate(self) -> None:
        for gate in ("tests:", "lint:", "coverage:", "mutation:"):
            with self.subTest(gate=gate):
                self.assert_states(
                    START_IMPL_ROUTING_PATH,
                    self.text,
                    f"{gate} {{exact command, or `none`}}",
                    "a gate has no slot, so its absence cannot be stated",
                )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "A gate marked `none` is absent by fact, not by omission: do not "
            "install, configure or invent one to satisfy a step below.",
            "an absent gate reads as a task again",
        )

    def test_the_prompt_template_interpolates_the_line(self) -> None:
        ladder = self.brief["quality_ladder"]
        self.assertIsInstance(ladder, dict)
        assert isinstance(ladder, dict)
        self.assertEqual(
            ["python3 -m unittest tests.test_fixture"],
            ladder["card"],
            "the compiled worker JSON no longer carries the targeted quality rung",
        )
        self.assertEqual(
            ["card"],
            ladder["worker_runnable_rungs"],
            "a worker can again mistake a merged or final gate for a card gate",
        )
        self.assertEqual(
            ["after_merged_workstream", "finalization_or_cross_cutting_boundary"],
            ladder["orchestrator_only_rungs"],
            "merged and final gates are no longer explicitly orchestrator-only",
        )

    def test_the_agent_copied_step_reads_the_line_instead_of_re_detecting(self) -> None:
        quality_step = section(
            self.execution,
            "### Step 5: Quality feedback loop",
            "### Step 6: Commit",
        )
        self.assert_states(
            START_IMPL_EXECUTION_PATH,
            quality_step,
            "**The `quality_ladder.card` rung is in your brief.** It was derived "
            "once for this project and is not yours to re-detect, raise, or fill in.",
            "the per-card step detects the tier again",
        )
        self.assert_silent_on(
            START_IMPL_EXECUTION_PATH,
            quality_step,
            "**Determine what's available** — follow Fallback Hierarchy",
            "the per-card step still re-runs the detection that already happened",
        )

    def test_a_tier_one_project_needs_no_hand_written_exception(self) -> None:
        # The card rung carries only actual commands; an absent gate stays absent
        # rather than turning into work a worker must invent.
        self.assert_states(
            START_IMPL_EXECUTION_PATH,
            normalized(self.execution),
            "Its absence is a complete fact, not a task to install coverage.",
            "the per-card quality rung turns an absent gate into new work",
        )
        self.assert_states(
            START_IMPL_FINALIZATION_PATH,
            normalized(self.finalization),
            "At tier 1 that is the test suite and nothing else, and that is a "
            "complete final check rather than a degraded one.",
            "tier 1 has no stated answer in the final check",
        )

    def test_the_hand_written_cost_is_kept_as_the_reason(self) -> None:
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            self.text,
            "the exception was written by hand into all seven worker briefs of a "
            "single round",
            "the measurement that justifies detecting once was dropped",
        )

    def test_the_tiers_the_skill_names_are_the_tiers_the_reference_defines(
        self,
    ) -> None:
        # The half prose cannot carry: the skill summarises the three tiers in
        # one clause, so a tier renamed or re-scoped in the shared reference must
        # break this rather than leave the skill describing an older model.
        reference = normalized(
            read_repository_file("references/quality-feedback-loop.md")
        )
        for heading in (
            "### Tier 1 — Fundamentals (always set up)",
            "### Tier 2 — Coverage Feedback (projects with meaningful business logic)",
            "### Tier 3 — Deep Quality (mature/production projects, optional)",
        ):
            with self.subTest(tier=heading[:12]):
                self.assertIn(heading, reference)
        self.assert_states(
            START_IMPL_ROUTING_PATH,
            self.text,
            "tier 1 is tests, lint and build; tier 2 adds coverage; tier 3 adds "
            "mutation",
            "the skill's tier summary drifted from the shared reference",
        )


class ProcessFindingCollectionContractTests(ContractTextAssertions):
    """IMPL-22 — process findings are gathered before the bytes are bound.

    The step is only worth anything where it sits, so every assertion here is
    positional: before the finalization section, and pointing at the findings
    table IMPL-3 added rather than at prose.
    """

    SECTION = "\n### Collect the process findings before you finalize\n"

    def setUp(self) -> None:
        self.raw = read_start_impl("finalization")
        self.text = normalized(self.raw)

    def test_the_step_exists_and_precedes_finalization(self) -> None:
        self.assertIn(self.SECTION, self.raw)
        self.assertLess(
            self.raw.index(self.SECTION),
            self.raw.index("\n### Implementation report and lineage postflight\n"),
            f"{START_IMPL_PATH}: the collection step no longer comes before finalization",
        )

    def test_the_deadline_is_named_and_is_the_binding_of_the_bytes(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "**Do this while the report is still editable — which is before it "
            "exists.**",
            "the step no longer says when it is too late",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "`register-artifact` digests the finished file, so the report is "
            "immutable the moment it is bound",
            "no longer names the mechanism that makes the ordering matter",
        )

    def test_it_names_what_to_capture(self) -> None:
        for label, fragment in (
            (
                "unreproducible convention",
                "**A stated convention that could not be reproduced**",
            ),
            ("undercounted card", "**A card that named one site and had two**"),
            (
                "wrong question",
                "**A skill instruction whose check answers the wrong question**",
            ),
            ("lost agent", "**An agent that ended with nothing recoverable**"),
            ("second defect", "**A fix that introduced a second defect**"),
            ("invention", "**Anything this run had to invent**"),
        ):
            with self.subTest(category=label):
                self.assert_states(
                    START_IMPL_PATH,
                    self.text,
                    fragment,
                    "the step lists no structure, so what to capture is left to taste",
                )

    def test_the_step_routes_into_the_findings_table(self) -> None:
        # The wiring both cards exist for: a collection step that does not name
        # the table produces observations that reach no case.
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Then write each one as a row in this report's `## Findings` table, "
            "under the four columns `**Producer keys and fingerprints**` pins in "
            "`### Partial-bootstrap ingress` (`references/lineage-v4.md`).",
            "the collected findings have no stated destination",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "a process finding written into `## Warnings`, `## Deviations from "
            "plan` or the summary reaches no case",
            "no longer says which sections look like carrying and are not",
        )

    def test_the_destination_it_names_exists_in_the_template(self) -> None:
        # Scoped to the fence: `## Findings` is also the section this step
        # names, so an unscoped check passes with the table deleted.
        template = start_impl_report_template(self.raw)
        self.assertIn(
            "## Findings", template, f"{START_IMPL_PATH}: the step routes nowhere"
        )
        self.assertIn(
            "| # | Type | Severity | Location | Problem | Recommendation |",
            template,
            f"{START_IMPL_PATH}: the destination table lost the columns the ingress reads",
        )

    def test_the_columns_it_promises_are_the_ones_the_ingress_reads(self) -> None:
        # The half prose cannot carry: the four normalized columns are what
        # `review_case_fingerprint` digests, so a column renamed in the template
        # silently opens different cases.  The header is read out of the
        # template — comparing two literals here would assert nothing.
        contract = normalized(read_repository_file(CONTRACT_PATH))
        self.assertIn('`{"type", "severity", "location", "problem"}`', contract)

        template = start_impl_report_template(self.raw)
        table = template.partition("## Findings")[2]
        header = next(line for line in table.splitlines() if line.startswith("| # |"))
        columns = {cell.strip().lower() for cell in header.strip("|").split("|")}
        self.assertLessEqual(
            {"type", "severity", "location", "problem"},
            columns,
            f"{START_IMPL_PATH}: the findings table lost a column the fingerprint digests",
        )

        # And those really are the values the fingerprint depends on.
        finding = {
            "type": "gap",
            "severity": "medium",
            "location": "a.py",
            "problem": "b",
        }
        for column in ("type", "severity", "location", "problem"):
            with self.subTest(column=column):
                altered = dict(finding, **{column: "changed"})
                self.assertNotEqual(
                    review_case_fingerprint("start-impl", finding),
                    review_case_fingerprint("start-impl", altered),
                )

    def test_it_does_not_disturb_the_in_scope_write_ordering(self) -> None:
        # IMPL-12 fixed that order by construction; a step added into AFTER ALL
        # CARDS has to say why it is not part of it.
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "Collecting writes no file, so this step sits outside `### The last "
            "snapshot follows the last in-scope write` and does not move in the "
            "ordering that section fixes.",
            "the new step reads as another in-scope write",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            SnapshotOrderingContractTests.ORDER,
            "the last round's stated order changed when this step was added",
        )

    def test_the_measured_volume_is_kept_as_the_reason(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.text,
            "eighteen such observations by the time this section was written",
            "the measurement that justifies collecting as you go was dropped",
        )


class StartImplPostflightWindowContractTests(ContractTextAssertions):
    """IMPL-7 — `start-impl`'s postflight `resolve` has a window, now stated.

    Route (a) of the card: documentation, not a third resolver mode.  The prose
    pins are paired with a run against the real resolver, because a sentence
    claiming a window and a window are different artifacts — and because the
    sentence has to be derived from the code rather than the other way round.
    `_resolve_start` gates `expected_head_set` against `current_refs` *and*
    against the attempt's own recorded head, and the round's integration is
    exactly what separates those two values.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("dispatch")
        self.finalization = read_start_impl("finalization")
        self.contract = section(
            read_repository_file(CONTRACT_PATH),
            "## Required preflight and postflight",
            "### Artifact document names",
        )

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def _round(self, h: LedgerHarness) -> tuple[str, str]:
        case_id = "case-postflight-window"
        h.open_case(case_id)
        guide = h.guide("guide-postflight-window", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-postflight-window", guide, [case_id], h.base_refs)
        return guide, case_id

    def _resolve(
        self, h: LedgerHarness, guide: str, case_id: str, refs: list
    ) -> dict[str, Any]:
        from lineage.resolver import resolve

        return resolve(
            h.root,
            h.request(
                "start-impl",
                [case_id],
                guide_artifact_id=guide,
                attempt_id="attempt-postflight-window",
                mode="resume",
                expected_head_set=refs,
            ),
        )

    def test_the_contract_states_the_window_and_the_event_that_closes_it(self) -> None:
        self.assertIn(
            "**`start-impl`'s postflight `resolve` has a window, and the round's "
            "integration closes it.**",
            self.contract,
            f"{CONTRACT_PATH}: the postflight window is unstated again",
        )
        self.assertIn(
            "**after the round's `attempt_started` and `attempt_progressed` events "
            "and before its `integration_recorded`**",
            self.contract,
            f"{CONTRACT_PATH}: the window has no stated bounds",
        )

    def test_the_contract_names_both_gates_that_produce_the_window(self) -> None:
        for reason in (
            "`STALE_CODE_HEAD:expected_head_set`",
            "`ATTEMPT_EXPECTED_HEAD_MISMATCH`",
        ):
            with self.subTest(reason=reason):
                self.assertIn(
                    reason,
                    self.contract,
                    f"{CONTRACT_PATH}: the window is asserted without naming the gate",
                )

    def test_the_rejected_route_is_recorded_with_its_reason(self) -> None:
        # Route (b) was a third resolver mode.  Saying why it was not taken is
        # half the card; without it the next reader re-proposes it.
        self.assertIn(
            "Verifying a closed attempt against a carried-forward ref set is "
            "`impl-verify`'s flow and its `verified_ref_set`; `start-impl` may not "
            "verify",
            self.contract,
            f"{CONTRACT_PATH}: no reason is given for not adding a closed-attempt mode",
        )

    def test_the_contract_names_the_checks_that_work_outside_the_window(self) -> None:
        self.assertIn(
            "`lint`, `verify-artifact` on the registered bytes, and `project-cases` "
            "for the affected cases",
            self.contract,
            f"{CONTRACT_PATH}: the real postflight outside the window is unnamed",
        )

    def test_the_skill_runs_its_postflight_inside_the_window(self) -> None:
        protocol = section(
            self.raw,
            "**After merging all agents in a round:**",
            "### Worktree loss incident reporting",
        )
        self.assertIn(
            "**Run the postflight `resolve` here, before the integration**",
            protocol,
            f"{START_IMPL_PATH}: the postflight is not ordered into its window",
        )
        window = protocol.index(
            "**Run the postflight `resolve` here, before the integration**"
        )
        integration = protocol.index("Then append the event with `record-integration`")
        self.assertLess(
            window,
            integration,
            f"{START_IMPL_PATH}: the postflight is ordered after the integration again",
        )

    def test_the_finalization_step_stops_demanding_a_resolve_that_always_fails(
        self,
    ) -> None:
        finalization = section(
            self.finalization,
            "### Implementation report and lineage postflight",
            "```markdown\n# Lineage\n",
        )
        self.assertIn(
            "**The order's last step is `resolve`, and for this flow it already ran.**",
            finalization,
            f"{START_IMPL_PATH}: the finalization step still ends on a resolve that cannot pass",
        )
        self.assertIn(
            "the read-only three that work at any frontier: `lint`, "
            "`verify-artifact` on the bytes just registered, and `project-cases` "
            "for the cases this run touched",
            finalization,
            f"{START_IMPL_PATH}: the agent is left with no postflight it can actually run",
        )

    def test_inside_the_window_the_postflight_really_returns_complete(self) -> None:
        h = self.harness()
        guide, case_id = self._round(h)

        opened = self._resolve(h, guide, case_id, h.base_refs)
        self.assertEqual("complete", opened["status"], opened)

        # `attempt_progressed` does not move `current_refs`, so the window is
        # still open after it — which is what lets the skill run it at step 8.
        h.progress_attempt("attempt-postflight-window", h.base_refs)
        progressed = self._resolve(h, guide, case_id, h.base_refs)
        self.assertEqual("complete", progressed["status"], progressed)

    def test_after_the_integration_no_ref_set_returns_complete(self) -> None:
        h = self.harness()
        guide, case_id = self._round(h)
        h.progress_attempt("attempt-postflight-window", h.base_refs)
        integrated_refs = ref_set(
            h.primary_repo_id, h.primary_component, "postflight-integrated"
        )
        h.integrate(
            "postflight-window",
            operation="merge",
            expected_refs=h.base_refs,
            result_refs=integrated_refs,
            attempt_ids=["attempt-postflight-window"],
        )

        current = self._resolve(h, guide, case_id, integrated_refs)
        self.assertEqual("stale", current["status"], current)
        self.assertIn("ATTEMPT_EXPECTED_HEAD_MISMATCH", current["reasons"])

        opening = self._resolve(h, guide, case_id, h.base_refs)
        self.assertEqual("stale", opening["status"], opening)
        self.assertIn("STALE_CODE_HEAD:expected_head_set", opening["reasons"])


class FinalizationFindingHomeContractTests(ContractTextAssertions):
    """IMPL-8 — the finalization order and the collection deadline, reconciled.

    The two texts contradicted each other: `start-impl` said to collect findings
    "while the report is still editable — which is before it exists", and the
    order it then mandates runs two steps after the bytes are bound.  The
    resolution has to be readable from either file alone, so both halves are
    pinned in the file that carries them.
    """

    def setUp(self) -> None:
        self.contract = section(
            read_repository_file(CONTRACT_PATH),
            "### Artifact finalization order",
            "## CAS, worktrees, and manual changes",
        )
        self.skill = section(
            read_start_impl("finalization"),
            "### Collect the process findings before you finalize",
            "### Implementation report and lineage postflight",
        )

    def test_the_contract_names_the_contradiction_it_resolves(self) -> None:
        self.assertIn(
            "**`lint` and the postflight `resolve` run after the bytes are bound, "
            "so nothing they surface can enter the artifact that surfaced it.**",
            self.contract,
            f"{CONTRACT_PATH}: the order no longer admits what its last two steps cost",
        )

    def test_the_contract_gives_those_findings_a_home(self) -> None:
        self.assertIn(
            "**A finding either step surfaces belongs to the next artifact this "
            "loop produces that has a `## Findings` table**",
            self.contract,
            f"{CONTRACT_PATH}: findings from lint and the postflight have no destination",
        )
        self.assertIn(
            "a scoped review commissioned to observe it",
            self.contract,
            f"{CONTRACT_PATH}: the case where the loop closes first is unhandled",
        )

    def test_the_contract_says_a_read_only_step_may_move_earlier(self) -> None:
        self.assertIn(
            "**Both steps are read-only, so a flow that can run one earlier should.**",
            self.contract,
            f"{CONTRACT_PATH}: the read-only escape is gone",
        )
        self.assertIn(
            "against that frontier before its document's bytes are finalized",
            self.contract,
            f"{CONTRACT_PATH}: says a step may move but not against which frontier",
        )

    def test_the_contract_states_the_direction_rather_than_the_tension(self) -> None:
        self.assertIn(
            "The deadline governs what a run observed **while executing**; this "
            "order governs what the graph **confirms after the append**.",
            self.contract,
            f"{CONTRACT_PATH}: the two texts are left contradicting each other",
        )

    def test_the_skill_carries_the_same_resolution(self) -> None:
        self.assertIn(
            "**This deadline and `### Artifact finalization order` do not "
            "contradict each other, and this is the reconciliation.**",
            self.skill,
            f"{START_IMPL_PATH}: the collection step still implies an impossible deadline",
        )
        self.assertIn(
            "A defect only `lint` can surface belongs to the next artifact with a "
            "findings table",
            self.skill,
            f"{START_IMPL_PATH}: the skill states no home for what the append reveals",
        )

    def test_the_skill_says_its_own_postflight_is_not_in_that_position(self) -> None:
        self.assertIn(
            "it runs per round in its own window, before the integration, so its "
            "result is already in hand when this report is written",
            self.skill,
            f"{START_IMPL_PATH}: the collection step and the postflight window disagree",
        )

    def test_the_order_itself_is_unchanged(self) -> None:
        # The resolution is where the findings go, not a reordered contract.
        # `tests/test_lineage_v4_code_product_contract.py` owns the exact string;
        # this asserts only that the reconciliation did not quietly rewrite it.
        self.assertIn(
            "preflight complete → finalize the bytes → record the run → register "
            "those exact bytes on the frontier the run left → append the events "
            "that resolve the artifact → lint → postflight resolve",
            self.contract,
            f"{CONTRACT_PATH}: the finalization order was rewritten instead of reconciled",
        )


IMPL_GUIDE_PATH = "impl-guide/SKILL.md"


class OrchestratorOwnedDoDContractTests(ContractTextAssertions):
    """IMPL-5 — a DoD item the executing agent's worktree cannot satisfy.

    Two skills and three readers, so every pin here is scoped and the marker
    itself is never written twice in this file: it is **read out of**
    `impl-guide`'s card format and asserted in `start-impl`'s slices.  Two
    literals would let the pair drift apart while both tests stayed green, which
    is precisely the failure the card's third DoD bullet names.
    """

    def setUp(self) -> None:
        self.guide_raw = read_repository_file(IMPL_GUIDE_PATH)
        self.dispatch = read_start_impl("dispatch")
        self.execution = read_start_impl("execution")

    def card_format(self) -> str:
        return section(
            self.guide_raw,
            "## IMPLEMENTATION CARD FORMAT",
            "## GUIDE RETRIEVAL HEADER",
        )

    def ledger_briefing(self) -> str:
        return section(
            self.dispatch,
            "### The ledger rule in the compiler input",
            "### Worktree merge protocol",
        )

    def merge_procedure(self) -> str:
        return section(
            self.dispatch,
            "**After merging all agents in a round:**",
            "### Worktree loss incident reporting",
        )

    def implement_step(self) -> str:
        return section(
            self.execution,
            "### Step 4: Implement",
            "### Step 5: Quality feedback loop",
        )

    def markers(self) -> tuple[str, ...]:
        """The markers as `impl-guide` writes them, taken from its own text.

        Derived rather than restated: `start-impl` has to read the marker this
        file emits, and a test that spells both sides out asserts only that two
        constants exist somewhere.
        """

        found = tuple(
            sorted(
                set(re.findall(r"\*\*\(orchestrator[a-z-]*\)\*\*", self.card_format()))
            )
        )
        self.assertEqual(
            found,
            ("**(orchestrator-confirms)**", "**(orchestrator-only)**"),
            f"{IMPL_GUIDE_PATH}: the card format no longer defines both markers",
        )
        return found

    def test_the_card_format_carries_the_marker_on_the_item(self) -> None:
        # A note beside the card is what the finding rejected; the marker has to
        # be on the DoD line itself, inside the fenced template a planner copies.
        fence = self.guide_raw.partition("### IMPL-{NR}: {Title}")[2].partition(
            "\n```\n"
        )[0]
        for marker in self.markers():
            with self.subTest(marker=marker):
                self.assertIn(
                    f"- [ ] {marker}",
                    fence,
                    f"{IMPL_GUIDE_PATH}: the marker is not on a DoD item of the card template",
                )

    def test_the_criterion_is_the_missing_state_and_not_the_difficulty(self) -> None:
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "**Mark a DoD item orchestrator-owned when satisfying it reads state "
            "the executing agent's worktree does not have**",
            "the marker has no stated criterion, so it is applied by feel",
        )
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "The criterion is the missing state, not the difficulty",
            "a merely hard item can be marked orchestrator-owned again",
        )
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "a graph command run against a ledger copy is reachable, so naming a "
            "command never places an item here by itself",
            "the rule binds to command names again rather than to the state",
        )

    def test_the_partly_owned_item_is_expressible(self) -> None:
        # The observed case: the agent has an in-process equivalent and the
        # orchestrator has the real check.  One marker cannot express it.
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "the agent satisfies its half in-process (a unit test, a fixture, a "
            "dry run) and the orchestrator runs the same check against the real "
            "state. Both halves are required, and the agent's half alone is not "
            "the item.",
            "the partly orchestrator-owned item has no expression",
        )

    def test_the_marker_impl_guide_writes_is_the_marker_start_impl_reads(self) -> None:
        # The card's third DoD bullet, asserted as agreement rather than as two
        # matching literals: both slices are searched for the string this test
        # extracted from the other file.
        merge, implement = self.merge_procedure(), self.implement_step()
        for marker in self.markers():
            with self.subTest(marker=marker):
                self.assertIn(
                    marker,
                    merge,
                    f"{START_IMPL_PATH}: the merge step does not collect this marker",
                )
                self.assertIn(
                    marker,
                    implement,
                    f"{START_IMPL_PATH}: the agent is not told what this marker means",
                )

    def test_start_impl_collects_them_at_a_named_step(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.merge_procedure(),
            "**Run the DoD items only you can run.**",
            "the marked items are collected by agent initiative again",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.merge_procedure(),
            "no report can carry a result nobody produced",
            "no longer says why reading the workstream reports cannot replace this step",
        )

    def test_the_step_is_ordered_before_the_round_commit(self) -> None:
        # Running the real checks after the tree is committed and integrated
        # would put the result outside the ref set the round records.
        procedure = self.merge_procedure()
        self.assertLess(
            procedure.index("**Run the DoD items only you can run.**"),
            procedure.index("Commit the merged result as a round-level commit"),
            f"{START_IMPL_PATH}: the marked items now run after the round commit",
        )

    def test_a_graphless_root_leaves_the_item_satisfiable(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.merge_procedure(),
            "a graphless root has no ledger at all — is recorded `not applicable` "
            "with that reason, and counts as neither met nor unmet",
            "a marked item is unsatisfiable where its state does not exist",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.merge_procedure(),
            "Marking an item never makes it unsatisfiable; it moves who satisfies it.",
            "the marker reads as a way to opt out of a criterion",
        )

    def test_an_item_whose_state_this_round_produces_runs_where_it_exists(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.merge_procedure(),
            "An item whose state **this round's own appends produce** — the ledger "
            "`lint`, the postflight `resolve` — runs at the step below that "
            "produces it",
            "an item is run before the state it reads exists",
        )

    def test_the_agent_does_not_count_a_marked_item_against_itself(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.implement_step(),
            "`DoD: 4/4 met, 1 orchestrator-owned` rather than `4/5`",
            "a marked item reads as a criterion the agent failed",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.implement_step(),
            "reporting the item without it is a false report",
            "the agent may report a confirms-item done without doing its half",
        )

    def test_the_ledger_block_routes_an_unmarked_item_rather_than_absorbing_it(
        self,
    ) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.ledger_briefing(),
            "**When a guide hands you an unmarked item of this class, add the "
            "marker to that card's bounded compiler instruction before launch**",
            "an unmarked item still reaches the agent with nothing to do about it",
        )

    def test_the_cross_references_are_outside_the_scopes_that_pin_the_rules(
        self,
    ) -> None:
        # The shape this repository requires past plain anchoring: each slice
        # cites the other, so a pin that a citation could satisfy pins nothing.
        for path, phase in (
            (START_IMPL_DISPATCH_PATH, self.dispatch),
            (START_IMPL_EXECUTION_PATH, self.execution),
        ):
            with self.subTest(phase=path):
                self.assert_silent_on(
                    path,
                    normalized(phase),
                    "**Mark a DoD item orchestrator-owned when satisfying it reads state",
                    "start-impl restates the criterion impl-guide owns",
                )
        self.assert_silent_on(
            IMPL_GUIDE_PATH,
            normalized(self.guide_raw),
            "**Run the DoD items only you can run.**",
            "impl-guide restates the step start-impl owns",
        )
        self.assert_silent_on(
            START_IMPL_PATH,
            self.ledger_briefing(),
            "no report can carry a result nobody produced",
            "the ledger block's pointer would satisfy the merge step's pin",
        )


class BreakingChangeOwnershipContractTests(ContractTextAssertions):
    """IMPL-6 — the one edit an agent may make outside its own files.

    Scoped to the deferral section and the report format, because the agent
    prompt list and the report prose both cite this rule.  The narrowing clause
    is pinned as hard as the permission: without it the card would have widened
    exclusive ownership instead of giving it an exit.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("dispatch")
        self.text = normalized(self.raw)
        self.brief = compile_start_impl_worker_brief(REPOSITORY_ROOT)

    def deferral(self) -> str:
        return section(
            self.raw,
            "#### Cross-file work an agent could not apply",
            "### Known dead ends in compiler evidence",
        )

    def report_format(self) -> str:
        return section(
            self.raw,
            "### Workstream report format (returned by each agent)",
            "### Single-workstream fallback",
        )

    def test_the_rule_covers_the_case_where_reporting_alone_is_impossible(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "**The one edit an agent may make in a file it does not own is the "
            "one that restores a build or an import its own change broke.**",
            "the ownership model still has no route for a breaking removal",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "Reporting instead of editing assumes the reporting workstream can "
            "still be green, and removing an API makes that false",
            "no longer says why the report-do-not-edit rule fails here",
        )

    def test_the_measured_collision_is_kept_as_the_reason(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "dropped `append_event` from `lineage/__init__.py`'s `__all__` and "
            "`tests/test_lineage_v4_merge.py`, owned by workstream F, stopped "
            "importing",
            "the observation that produced this rule was dropped",
        )

    def test_the_permission_is_bound_to_build_or_import_and_nothing_wider(self) -> None:
        # The card's own edge case.  Without this the round would have replaced
        # exclusive ownership with a preference.
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "**The trigger is build or import, never convenience.** A file that "
            "still compiles is reported and left alone.",
            "the exception became general permission to edit another owner's file",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "**Apply the minimal edit that restores the build or the import, and "
            "nothing else**",
            "the edit is no longer bounded to what restores the build",
        )

    def test_an_unbounded_collision_is_routed_to_the_scope_rule(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "If the minimal edit is not obvious, this is not a collision but a "
            "bigger change, and `### Step 7: If the root cause is massive` applies.",
            "an unbounded collision edit has no stop",
        )

    def test_the_report_has_a_named_slot_for_the_collision(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.report_format(),
            "Ownership collision: {file I do not own + the minimal edit I applied "
            "+ what it broke, or none}",
            "the collision has no field, so the merge cannot re-check it",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.report_format(),
            "A collision line that names no build or import failure is an "
            "ownership violation wearing the exception's name",
            "the field can be used to launder an ordinary ownership violation",
        )

    def test_the_slot_is_distinguished_from_the_required_sentences_slot(self) -> None:
        # They are opposite instruments — one is applied at merge, one is
        # already applied — and conflating them loses the re-check.
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "The `Required sentences` line is unaffected and still carries what "
            "the merge must *add*; the collision line says what is already applied.",
            "the two report slots are no longer told apart",
        )

    def test_the_merge_states_what_it_does_with_a_reported_collision(self) -> None:
        for fragment, explanation in (
            (
                "**What the merge does with a reported collision.** Re-check the "
                "region once every pick of the round has landed",
                "the merge does nothing with the collision, so the report is a note",
            ),
            (
                "both resolve in the owner's favour",
                "the merge has no rule for the owner having made the same edit",
            ),
            (
                "the collision edit was written against a tree that did not yet "
                "hold the owner's commit",
                "no longer says why the suite has to be re-run",
            ),
        ):
            with self.subTest(fragment=fragment[:40]):
                self.assert_states(
                    START_IMPL_PATH, self.deferral(), fragment, explanation
                )

    def test_the_merge_protocol_itself_reaches_the_collision_rule(self) -> None:
        # The card's third DoD bullet names the merge protocol, and the merge
        # protocol is a numbered list an orchestrator follows without reading
        # the section that holds the rule.  Scoped to the list, and pointing
        # rather than restating, so the pins above stay the only statement.
        procedure = section(
            self.raw,
            "**After merging all agents in a round:**",
            "### Worktree loss incident reporting",
        )
        self.assert_states(
            START_IMPL_PATH,
            procedure,
            "**Then re-check every `Ownership collision:` the reports name**",
            "the merge follows its list and never learns a collision was reported",
        )
        self.assert_silent_on(
            START_IMPL_PATH,
            procedure,
            "**What the merge does with a reported collision.**",
            "the merge protocol restates the rule instead of pointing at it",
        )

    def test_mutual_collisions_are_named_as_a_guide_defect_and_given_a_side(
        self,
    ) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "Two workstreams each reporting a collision that names the other is a "
            "defect in the guide's workstream grouping, not something the merge "
            "repairs; the merge is where it surfaces",
            "a mutual collision has no side that surfaces it",
        )

    def test_an_unowned_file_is_covered_rather_than_left_undefined(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.deferral(),
            "A collision in a file **no** workstream owns is handled identically",
            "a collision outside every ownership map is undefined",
        )

    def test_the_agent_prompt_carries_the_exception_with_the_rule(self) -> None:
        # Workers receive the compiled JSON, not this orchestration phase.
        safeguards = self.brief["safeguards"]
        self.assertIsInstance(safeguards, list)
        assert isinstance(safeguards, list)
        worker_exception = (
            "Edit only owned paths; the sole exception is a minimal build/import "
            "restoration that your change broke, reported as Ownership collision."
        )
        self.assertIn(
            worker_exception,
            safeguards,
            "the actual worker JSON no longer carries the ownership exception",
        )

    def test_the_prompt_bullet_does_not_satisfy_the_sections_own_pins(self) -> None:
        worker_exception = (
            "Edit only owned paths; the sole exception is a minimal build/import "
            "restoration that your change broke, reported as Ownership collision."
        )
        self.assert_silent_on(
            START_IMPL_DISPATCH_PATH,
            self.deferral(),
            worker_exception,
            "the worker safeguard sits inside the orchestration rule it summarizes",
        )


class BaselineOutputCaptureContractTests(ContractTextAssertions):
    """IMPL-8 — the baseline is captured whole, outside the tree, and bounded.

    The card is about the capture, not about the flake it lost.  All four pins
    are scoped to the baseline step: `### Step 5: Quality feedback loop` is the
    per-card sibling and must *not* pick this up, since it runs inside a
    worktree where a capture would be discarded with the worktree.
    """

    def setUp(self) -> None:
        self.routing = read_start_impl("routing")
        self.finalization = read_start_impl("finalization")
        self.execution = read_start_impl("execution")

    def baseline(self) -> str:
        return normalized(
            self.routing.partition("### Read the plan and establish a baseline\n")[2]
        )

    def test_the_step_requires_full_output_rather_than_a_summary(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "**Capture every baseline run whole, into a file outside the audited "
            "tree.**",
            "the baseline records a count again and loses the failure's identity",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "`unittest`'s tail reads `FAILED (errors=1)` and names no test",
            "no longer says what the summary line fails to carry",
        )

    def test_the_measured_flake_is_kept_as_the_reason(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "one error in the first of seven runs",
            "the observation that produced this rule was dropped",
        )

    def test_the_destination_is_named_and_is_outside_the_audited_tree(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            'BASELINE_LOG="${TMPDIR:-/tmp}/impl-baseline-$(date +%Y%m%dT%H%M%S)-tests.log"',
            "the capture has no named destination",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "the snapshot walks the tree without reading `.gitignore`, so a log "
            "written inside it moves the recorded code head",
            "no longer says why the destination cannot be in the repository",
        )

    def test_the_capture_path_is_recorded_rather_than_left_to_be_rediscovered(
        self,
    ) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "an orchestrator who did not record it has the capture and cannot find it",
            "the capture path is written nowhere, so the capture is unreachable",
        )

    def test_the_bound_is_stated_and_is_retention_rather_than_truncation(self) -> None:
        # The card asks for a bound; a byte cap would be the defect again.
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "**The bound is on how long a capture is kept, not on how much of it "
            "is written.**",
            "the capture is unbounded, or bounded in the dimension that lost the flake",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "Delete the round's captures once the implementation report is finalized",
            "the bound has no stated end",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "Truncation is the defect this rule exists to fix",
            "a byte cap can be reintroduced without contradicting anything",
        )

    def test_a_blocked_round_and_a_flake_are_told_apart_by_one_action(self) -> None:
        baseline = self.baseline()
        self.assert_states(
            START_IMPL_PATH,
            baseline,
            "**One re-run tells a blocked round from a flake; judgement does not.**",
            "the two failures are told apart by feel",
        )
        for branch, explanation in (
            (
                "Fails again → **stop**: this is a blocked round rather than a "
                "flake. Report the failure with both capture paths and launch no agent.",
                "a reproducing baseline failure has no stated stop",
            ),
            (
                "Green → **record and continue**",
                "an unreproducible failure has no stated continuation",
            ),
        ):
            with self.subTest(branch=branch[:24]):
                self.assert_states(START_IMPL_PATH, baseline, branch, explanation)

    def test_the_recorded_flake_reaches_a_case_rather_than_a_note(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.baseline(),
            "carry it as a row in the implementation report's `## Findings` table",
            "a recorded flake stops at the round notes and reaches no case",
        )

    def test_the_sibling_site_that_runs_the_same_suite_captures_it_too(self) -> None:
        # Not named by the card.  `### Final check` runs the same suite under the
        # same load and compares against the baseline, so a summary line there
        # loses the same identity — the under-counted-sites trap this repository
        # has hit four times.  It points rather than restates, so the pins above
        # stay the only statement of the rule.
        final = section(
            self.finalization,
            "### Final check",
            "### Update CLAUDE.md (mandatory)",
        )
        self.assert_states(
            START_IMPL_PATH,
            final,
            "**Capture it the same way the baseline was captured**",
            "the final check runs the same suite and keeps only a summary",
        )
        self.assert_states(
            START_IMPL_PATH,
            final,
            "the baseline capture is still on disk at this point, and the "
            "retention rule is what keeps it there until the report is written",
            "the retention rule and the baseline-vs-final comparison contradict each other",
        )
        self.assert_silent_on(
            START_IMPL_PATH,
            final,
            "**The bound is on how long a capture is kept",
            "the final check restates the rule instead of pointing at it",
        )

    def test_the_per_card_quality_step_does_not_pick_this_up(self) -> None:
        # The sibling that would make this wrong: step 5 runs inside a worktree,
        # where a capture is deleted with the worktree it was written from.
        per_card = section(
            self.execution,
            "### Step 5: Quality feedback loop",
            "### Step 6: Commit",
        )
        self.assert_silent_on(
            START_IMPL_PATH,
            per_card,
            "**Capture every baseline run whole, into a file outside the audited tree.**",
            "the per-card loop was told to capture a baseline it does not run",
        )


class FilesChangedFromDiffContractTests(ContractTextAssertions):
    """IMPL-1, verify-round-debt guide (`case_2b2500b718c6d3c90f70ab52`).

    The 2026-07-28 round's implementation report listed files per card, taken
    from each card's own stated scope, and two files the round actually
    changed appeared in neither: `lineage/legacy_bootstrap.py` (an ownership
    collision) and `merge-reviews/SKILL.md` (a round-3 merge edit).
    `impl-verify/SKILL.md` §3e scopes coverage and mutation from that same
    column, so the gap was not cosmetic. Pinned here against the subsection
    that replaces card-scope attribution with a real `git diff`.
    """

    def setUp(self) -> None:
        self.raw = read_start_impl("finalization")

    def diff_rule(self) -> str:
        return section(
            self.raw,
            "### The Files changed column is derived from the diff, not from "
            "card scope",
            "Save the report body as:",
        )

    def collision_forwarding_rule(self) -> str:
        # The paragraph that requires an `Ownership collision:` line to reach
        # `## Deviations from plan` sits after the fenced template (which ends
        # at the `## Semantic retrieval` sentence) and before the next real
        # heading — the same two anchors `start_impl_report_template` already
        # proves are unique elsewhere in this file.
        return section(
            self.raw,
            "The `## Semantic retrieval` block is not a second report",
            "### Summary to user",
        )

    def test_the_column_is_derived_from_a_real_git_diff_not_card_scope(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.diff_rule(),
            "**Compute the `## Results` table's Files changed column from a "
            "real `git diff`, never from what each card's own Scope section "
            "claims.**",
            "the Files changed column is derived from card scope again",
        )

    def test_ref_set_digests_are_named_as_unusable_for_a_git_diff(self) -> None:
        # This project's own `create_snapshot` never produces a git commit —
        # `head` is always the content digest — so the card's premise that the
        # ref set is directly diffable does not hold here; the rule has to say
        # what to use instead rather than repeat the premise.
        self.assert_states(
            START_IMPL_PATH,
            self.diff_rule(),
            "The ref sets in the Lineage block above are content digests "
            "(`sha256:…`) from `create_snapshot`, not git revisions, so "
            "they cannot be passed to `git diff` directly",
            "no longer says why the recorded ref set cannot be diffed directly",
        )

    def test_the_real_git_commits_are_named_by_where_they_were_recorded(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.diff_rule(),
            "`{base}` is the commit this run's first round filled into `### "
            "The expected base in the compiler input`, and `{result}` is "
            "`git rev-parse HEAD` on the main checkout at the moment this "
            "report is written",
            "the base/result commits are no longer derived from the run's own bookkeeping",
        )

    def test_review_lineage_churn_is_excluded_explicitly(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.diff_rule(),
            "git diff {base}..{result} --name-only -- . ':!.review-lineage'",
            "the diff command no longer excludes .review-lineage",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.diff_rule(),
            "`.review-lineage/` is excluded explicitly — its churn is "
            "graph bookkeeping, not code, and would dominate a naive diff",
            "no longer says why .review-lineage is excluded",
        )

    def test_documentation_written_after_the_snapshot_is_left_in(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.diff_rule(),
            "A file this run wrote after its last snapshot (this report, the "
            "integration receipts) is still a file the diff finds; leave it "
            "in rather than special-casing it out.",
            "no longer decides what happens to docs written after the snapshot",
        )

    def test_a_file_claimed_by_no_card_is_attributed_to_the_round_not_dropped(
        self,
    ) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.diff_rule(),
            "a file the diff contains that no card's own Scope claims still "
            "appears in the table",
            "an unclaimed file is silently dropped again",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.diff_rule(),
            "in the Files changed column of a row attributed `(round — "
            "no card claims this)` rather than silently dropped",
            "no longer names the attribution an unclaimed file gets",
        )

    def test_the_report_template_carries_the_unclaimed_files_line(self) -> None:
        # Positional: `## Results` also appears in the prose rule above the
        # fence, so an unscoped `in` would stay green with the template's own
        # line deleted.
        raw = read_start_impl("finalization")
        template = start_impl_report_template(raw)
        self.assert_states(
            START_IMPL_PATH,
            normalized(template),
            "**Files changed by the round, claimed by no card:** {list of "
            "paths, or `none`}",
            "the report template has no line to carry an unclaimed file",
        )
        self.assertLess(
            template.index("Fix level: inline"),
            template.index("Files changed by the round, claimed by no card"),
            f"{START_IMPL_PATH}: the unclaimed-files line moved above the Results table",
        )

    def test_ownership_collisions_are_required_to_reach_deviations_from_plan(
        self,
    ) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.collision_forwarding_rule(),
            "Every workstream report's `Ownership collision:` line — the "
            "file it does not own, the minimal edit it applied, and the "
            "failure that made reporting without editing impossible (`#### "
            "Cross-file work an agent could not apply`) — must reach "
            "this report's `## Deviations from plan`, one bullet per "
            "collision naming the same file and edit.",
            "an ownership collision is no longer required to reach the implementation report",
        )

    def test_the_collision_rule_stays_out_of_the_report_template(self) -> None:
        # Same reason as the findings-carry rule beside it: the fence ships
        # verbatim as the report body, so an instruction inside it reaches the
        # reader as noise rather than governing the writer.
        raw = read_start_impl("finalization")
        self.assert_silent_on(
            START_IMPL_PATH,
            normalized(start_impl_report_template(raw)),
            "Every workstream report's `Ownership collision:` line",
            "states the collision-forwarding rule inside the template instead of beside it",
        )

    def test_the_diff_derivation_rule_stays_out_of_the_report_template(self) -> None:
        raw = read_start_impl("finalization")
        self.assert_silent_on(
            START_IMPL_PATH,
            normalized(start_impl_report_template(raw)),
            "Compute the `## Results` table's Files changed column from a "
            "real `git diff`",
            "states the diff-derivation rule inside the template instead of beside it",
        )


class RecordRequiredDoDContractTests(ContractTextAssertions):
    """IMPL-2, verify-round-debt guide (`case_c25f6650f2b5f0a740705e2a`).

    Two DoD bullets of the v5-process-debt round asked for a scan result and a
    demonstration to be reported; both conclusions were correct and neither
    reached a registered artifact. Mirrors `OrchestratorOwnedDoDContractTests`
    exactly: the marker is read out of `impl-guide`'s card format and asserted
    in `start-impl`'s slices, never written twice, so the two cannot silently
    drift apart.
    """

    MARKER = "**(record-required)**"

    def setUp(self) -> None:
        self.guide_raw = read_repository_file(IMPL_GUIDE_PATH)
        self.dispatch = read_start_impl("dispatch")
        self.execution = read_start_impl("execution")

    def card_format(self) -> str:
        return section(
            self.guide_raw,
            "## IMPLEMENTATION CARD FORMAT",
            "## GUIDE RETRIEVAL HEADER",
        )

    def implement_step(self) -> str:
        return section(
            self.execution,
            "### Step 4: Implement",
            "### Step 5: Quality feedback loop",
        )

    def merge_procedure(self) -> str:
        return section(
            self.dispatch,
            "**After merging all agents in a round:**",
            "### Worktree loss incident reporting",
        )

    def test_the_card_format_carries_the_marker_on_the_item(self) -> None:
        fence = self.guide_raw.partition("### IMPL-{NR}: {Title}")[2].partition(
            "\n```\n"
        )[0]
        self.assertIn(
            f"- [ ] {self.MARKER}",
            fence,
            f"{IMPL_GUIDE_PATH}: the marker is not on a DoD item of the card template",
        )

    def test_the_criterion_is_the_deliverable_not_the_difficulty(self) -> None:
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "**Mark a DoD item `**(record-required)**` when its deliverable "
            "is a record, not a change** — a scan result, a "
            "measurement, a reproduction, or an explicit negative "
            '("checked, found none").',
            "the marker has no stated criterion",
        )
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "The criterion is that **the deliverable itself is the record**: "
            "nothing about the finished code proves the item was satisfied, "
            "only the pasted output does",
            "the criterion no longer names the deliverable itself as the record",
        )

    def test_an_ordinary_item_does_not_qualify_for_being_important(self) -> None:
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "which is why an ordinary item, already checkable by reading the "
            "diff or running the tests, does not qualify merely for being "
            "important",
            "the marker can now be applied to any bullet the planner cares about",
        )

    def test_a_bullet_needing_both_a_change_and_a_record_is_two_bullets(self) -> None:
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "A bullet that needs both a change and a record is two DoD "
            "bullets, one plain and one `**(record-required)**`, never one "
            "bullet the marker has to describe half of.",
            "a mixed bullet has no stated resolution",
        )

    def test_the_source_round_is_kept_as_the_reason(self) -> None:
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "Two DoD bullets of the v5-process-debt round asked for a result "
            "to be reported — a scan for other inlined figures of the "
            "same kind, and a demonstration of both code paths — and "
            "both conclusions were correct, but neither result reached any "
            "registered artifact",
            "the observation that produced this marker was dropped",
        )
        self.assert_states(
            IMPL_GUIDE_PATH,
            self.card_format(),
            "A bullet that asks for a *change* is checked by the change "
            "existing; a bullet that asks for a *record* was checked by "
            "nothing.",
            "no longer states why a record bullet needs a guard a change bullet does not",
        )

    def test_start_impl_requires_pasted_output_at_the_agents_own_dod_step(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.implement_step(),
            "A criterion marked `**(record-required)**` is yours to close, "
            "but only with the actual output pasted beside the checkbox "
            "— the scan result, the measurement, the reproduction, or "
            'the explicit negative ("scanned `tests/` for X, found none").',
            "the agent's own DoD step no longer requires pasted output",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.implement_step(),
            "Checking the box on a bare conclusion does not close it; the "
            "merge step re-reads this and reopens an item that has no pasted "
            "output.",
            "a bare conclusion is accepted again",
        )

    def test_oversized_output_reuses_the_baseline_retention_rule(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.implement_step(),
            "Output too large to paste whole follows the baseline capture's "
            "own rule (`### Read the plan and establish a baseline`, step "
            "6) — retention, not a byte cap: keep the full run outside "
            "the tree and paste the relevant stanza, never a summary line.",
            "oversized output is capped by bytes instead of reusing the retention rule",
        )

    def test_the_merge_step_collects_and_names_itself(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.merge_procedure(),
            "**Confirm every `**(record-required)**` DoD item closed with "
            "pasted output.**",
            "the merge no longer has a named step collecting this marker",
        )
        self.assert_states(
            START_IMPL_PATH,
            self.merge_procedure(),
            "a checked box with no pasted scan result, measurement, "
            "reproduction, or explicit negative is not closed",
            "the merge step no longer refuses a bare checkbox",
        )

    def test_the_negative_case_is_covered_at_the_merge_step_too(self) -> None:
        self.assert_states(
            START_IMPL_PATH,
            self.merge_procedure(),
            'A negative ("scanned X, found none") is output and satisfies '
            "this; a restated conclusion with no scan shown does not.",
            "the merge step no longer distinguishes a negative from a bare conclusion",
        )

    def test_the_step_is_ordered_before_the_round_commit(self) -> None:
        procedure = self.merge_procedure()
        self.assertLess(
            procedure.index(
                "**Confirm every `**(record-required)**` DoD item closed "
                "with pasted output.**"
            ),
            procedure.index("Commit the merged result as a round-level commit"),
            f"{START_IMPL_PATH}: the record-required check now runs after the round commit",
        )

    def test_the_marker_impl_guide_writes_is_the_marker_start_impl_reads(self) -> None:
        self.assertIn(
            self.MARKER,
            self.card_format(),
            f"{IMPL_GUIDE_PATH}: the card format no longer defines this marker",
        )
        for procedure, name in (
            (self.implement_step(), "Step 4"),
            (self.merge_procedure(), "merge step"),
        ):
            with self.subTest(section=name):
                self.assertIn(
                    self.MARKER,
                    procedure,
                    f"{START_IMPL_PATH}: the {name} does not name this marker",
                )

    def test_the_cross_references_are_outside_the_scopes_that_pin_the_rules(
        self,
    ) -> None:
        # Mirrors `OrchestratorOwnedDoDContractTests`: each file names the
        # marker but neither restates the other's defining sentence, so a
        # pointer cannot satisfy the pin that belongs to the other file.
        for path, phase in (
            (START_IMPL_DISPATCH_PATH, self.dispatch),
            (START_IMPL_EXECUTION_PATH, self.execution),
        ):
            with self.subTest(phase=path):
                self.assert_silent_on(
                    path,
                    normalized(phase),
                    "**Mark a DoD item `**(record-required)**` when its deliverable "
                    "is a record, not a change**",
                    "start-impl restates the criterion impl-guide owns",
                )
        self.assert_silent_on(
            IMPL_GUIDE_PATH,
            normalized(self.guide_raw),
            "**Confirm every `**(record-required)**` DoD item closed with "
            "pasted output.**",
            "impl-guide restates the step start-impl owns",
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
