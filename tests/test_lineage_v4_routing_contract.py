"""Contract and behaviour coverage for the routing preflight and its movement route.

Two things are pinned here, and they are two halves of one contract.

`## Routing preflight` in `references/lineage-v4.md` is prose wired by name into
nine skills; nothing executes it, so only an exact-string assertion can notice
when a skill quietly stops invoking it.  `### Out-of-pipeline code movement` is
the one route back onto the graph after work done outside the pipeline, and it
*is* executable — so the second half of this file drives it end to end through
the real CLI and asserts what it must **not** do.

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
from lineage.model import load_graph
from lineage.snapshot import file_digest


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = "references/lineage-v4.md"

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
        "The code moved outside the pipeline. Record that movement "
        "(`### Out-of-pipeline code movement`), then continue on the new frontier.",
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
    "The code moved outside the pipeline. Record that movement",
)


def normalized(text: str) -> str:
    """Collapse every run of whitespace so a re-wrap is not a contract change."""

    return " ".join(text.split())


def read_repository_file(relative_path: str) -> str:
    return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")


def skill_path(skill: str) -> str:
    return f"{skill}/SKILL.md"


class ContractTextAssertions(unittest.TestCase):
    """`assertIn` against a whole SKILL.md dumps the file into the failure.

    These two helpers assert the same thing and report only what was looked for
    and where, so a dropped sentence produces a readable failure instead of tens
    of kilobytes of prose.
    """

    def assert_states(self, source: str, text: str, fragment: str, explanation: str) -> None:
        self.assertTrue(fragment in text, f"{source}: {explanation}\nmissing: {fragment}")

    def assert_silent_on(self, source: str, text: str, fragment: str, explanation: str) -> None:
        self.assertFalse(fragment in text, f"{source}: {explanation}\nfound: {fragment}")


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

    def test_who_runs_this_names_exactly_the_ten_graph_touching_skills(self) -> None:
        self.assert_states(
            CONTRACT_PATH,
            self.text,
            "Ten skills touch the graph, and each invokes this procedure by name",
            "the reference no longer states how many skills run this procedure",
        )
        section = normalized(self.raw.split("### Who runs this", 1)[1].split("\n## ", 1)[0])
        listed = section.split("rather than restating it:", 1)[1].split(".", 1)[0]
        self.assertEqual(
            sorted(GRAPH_TOUCHING_SKILLS),
            sorted(re.findall(r"`([a-z-]+)`", normalized(listed))),
        )

    def test_the_skills_outside_the_route_are_named_as_a_decision(self) -> None:
        section = normalized(self.raw.split("### Who runs this", 1)[1].split("\n## ", 1)[0])
        self.assert_states(
            CONTRACT_PATH,
            section,
            "Outside it by design: `latest-changes-review` writes no artifact "
            "and is not a node; `legal-review` and `vault-review` emit no graph "
            "events today",
            "the skills deliberately outside the route are no longer named",
        )


class OutOfPipelineMovementContractTests(ContractTextAssertions):
    """The movement route: named, distinguished from its neighbours, and fenced."""

    def setUp(self) -> None:
        self.raw = read_repository_file(CONTRACT_PATH)
        self.text = normalized(self.raw)

    def test_the_movement_route_is_one_named_section(self) -> None:
        # Raw and unique for the same reason as the routing heading: nine skills
        # cite `## Out-of-pipeline code movement` as a literal string.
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
    """Each of the nine skills points at the procedure; none restates it."""

    def test_every_graph_touching_skill_invokes_the_routing_preflight_by_name(self) -> None:
        for skill in GRAPH_TOUCHING_SKILLS:
            with self.subTest(skill=skill):
                self.assert_states(
                    skill_path(skill),
                    normalized(read_repository_file(skill_path(skill))),
                    "`## Routing preflight`",
                    "no longer invokes the routing preflight by name",
                )

    def test_every_graph_touching_skill_carries_its_stale_code_head_carve_out(self) -> None:
        for skill in GRAPH_TOUCHING_SKILLS:
            with self.subTest(skill=skill):
                self.assert_states(
                    skill_path(skill),
                    normalized(read_repository_file(skill_path(skill))),
                    CARVE_OUT_BY_SKILL[skill],
                    "dropped its STALE_CODE_HEAD carve-out",
                )

    def test_every_carve_out_routes_to_the_movement_section_by_name(self) -> None:
        for skill in GRAPH_TOUCHING_SKILLS:
            with self.subTest(skill=skill):
                self.assert_states(
                    skill_path(skill),
                    normalized(read_repository_file(skill_path(skill))),
                    "`## Out-of-pipeline code movement` in `references/lineage-v4.md`",
                    "names no movement section to route its carve-out to",
                )

    def test_every_graph_touching_skill_surfaces_the_partial_root_recommendation(self) -> None:
        for skill in GRAPH_TOUCHING_SKILLS:
            with self.subTest(skill=skill):
                self.assert_states(
                    skill_path(skill),
                    normalized(read_repository_file(skill_path(skill))),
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


class AttemptlessMovementRouteTests(unittest.TestCase):
    """Drive `### Out-of-pipeline code movement` end to end through the CLI.

    The rule this test is written against is the one in the tree after IMPL-7:
    ``lineage/model.py`` rejects an empty ``integration.case_ids`` **only** when
    ``attempt_ids`` is non-empty, so a pure movement record may name no case at
    all.  ``references/lineage-v4.md`` step 4 still describes the pre-IMPL-7
    rule; the code is the contract until that paragraph is updated.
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
            "--root", str(self.root),
            "--repo-id", self.repo_id,
            "--repo-key", self.repo_key,
            "--component", self.component,
            "--output", str(output),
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
        report.write_text("# Root review\n\nThe error path is unhandled.\n", encoding="utf-8")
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
                            {"title": "The error path is unhandled", "key": "CR-A01-routing"},
                        ),
                        "title": "The error path is unhandled",
                    }
                ],
                "expected_graph_heads": ["GENESIS"],
            },
        )
        exit_code, result = self.run_cli(
            "ingest-review",
            "--root", str(self.root),
            "--snapshot", str(self.workspace / "initial.json"),
            "--request", request,
            "--artifact-file", str(report),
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
        scope = [{"repo_id": ref["repo_id"], "component": ref["component"]} for ref in ref_set]
        run_event = self.write_json(
            f"{name}-run.json",
            {
                "event_id": f"evt-{name}-run",
                "event_type": "run_recorded",
                "project": {"project_id": self.project_id, "project_key": self.project_key},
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
            "--root", str(self.root),
            "--event", run_event,
            "--expect", ",".join(self.graph_heads()),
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
                "project": {"project_id": self.project_id, "project_key": self.project_key},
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
            "--root", str(self.root),
            "--event", artifact_event,
            "--expect", ",".join(self.graph_heads()),
            "--artifact-file", str(receipt),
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
                "project": {"project_id": self.project_id, "project_key": self.project_key},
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
        self.source.write_text("def run():\n    try:\n        return 1\n    except OSError:\n        return 0\n", encoding="utf-8")
        moved = self.snapshot("moved")
        self.assertNotEqual(initial["snapshot_digest"], moved["snapshot_digest"])

        stale_code, stale = self.redo_review_preflight("before-movement", review, moved["ref_set"])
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
            "--root", str(self.root),
            "--event", event,
            "--expect", ",".join(self.graph_heads()),
            "--receipt-file", str(receipt),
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
        self.assertEqual({}, moved_graph.attempts, "the movement record created an attempt")

        complete_code, complete = self.redo_review_preflight("after-movement", review, moved["ref_set"])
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
            "--root", str(self.root),
            "--event", event,
            "--expect", ",".join(self.graph_heads()),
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

    def assert_movement_rejected_without(self, name: str, omitted_field: str, expected_reason: str) -> None:
        """Record a movement whose proof is complete except for one field."""

        initial = self.snapshot("initial")
        self.ingest_root_review(initial)
        self.source.write_text(f"def run():\n    return len({name!r})\n", encoding="utf-8")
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
            "--root", str(self.root),
            "--event", event,
            "--expect", ",".join(self.graph_heads()),
            "--receipt-file", str(receipt),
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

    def test_movement_with_a_receipt_edited_after_registration_is_rejected(self) -> None:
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
        receipt.write_text("# Movement receipt, rewritten after registration\n", encoding="utf-8")
        exit_code, rejected = self.run_cli(
            "record-integration",
            "--root", str(self.root),
            "--event", event,
            "--expect", ",".join(self.graph_heads()),
            "--receipt-file", str(receipt),
        )
        self.assertNotEqual(0, exit_code, rejected)
        self.assertIn("INTEGRATION_RECEIPT_BYTES_MISMATCH", rejected["reasons"])
        self.assertEqual(
            {(ref["repo_id"], ref["component"]): ref for ref in initial["ref_set"]},
            load_graph(self.root).current_refs,
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
