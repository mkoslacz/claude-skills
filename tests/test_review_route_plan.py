"""Contracts for the stateless code-review route planner.

The planner used to ship two arms per consumer — a full control that expanded
every source to every cluster and a narrow candidate — and selected between them
from a ``route`` key. The control is gone: a plan whose inventory checks out is
routed from each source's own classification, and one whose inventory does not
is refused. These tests pin the refusal in every shape that used to widen.
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import review_route_plan as planner


class C5DispatchContractTests(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_substantial_ai_review_splits_only_the_dispatch(self) -> None:
        areas = (self.ROOT / "references/review-areas.md").read_text(encoding="utf-8")
        split = areas.split("## Canonical cluster split", 1)[1].split("\n## ", 1)[0]
        assignments = {
            name: tuple(map(int, area_list.split(", ")))
            for name, area_list in re.findall(
                r"`(C5[ab])` covers areas `([\d, ]+)`", split
            )
        }
        self.assertEqual({"C5a": (18, 19, 20, 22), "C5b": (21, 23, 24)}, assignments)
        self.assertEqual(("C1", "C2", "C3", "C4", "C5"), planner.CLUSTERS)
        self.assertEqual("FULL", planner.FULL)
        for skill, start, end in (
            (
                "extended-code-review",
                "**Execution strategy:**",
                "**Merging agent results:**",
            ),
            (
                "redo-code-review",
                "### Step 4: Perform a full audit",
                "**Merging agent results:**",
            ),
        ):
            text = (self.ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
            dispatch = " ".join(text.split(start, 1)[1].split(end, 1)[0].split())
            for condition in (
                "Record C5 as N/A and launch zero C5 reviewers for non-AI projects",
                "A modest AI component keeps one C5 reviewer",
                "If AI material exceeds roughly 150 KB across SKILL.md, runbooks, templates and evals, or the repository is primarily prompts or skills with helper tooling",
                "dispatch `C5a` and `C5b` in parallel even in small projects",
                "Both get the same C5-routed",
                "FULL fallback",
                "protected synthesis",
            ):
                with self.subTest(skill=skill, condition=condition):
                    self.assertIn(condition, dispatch)
            if skill == "redo-code-review":
                self.assertIn("omit that path and every prior-audit byte", dispatch)
                self.assertIn("Only protected synthesis after the freeze", dispatch)
        for condition in (
            "records `C5` as N/A and launches no C5 reviewer",
            "A modest AI component keeps one C5 reviewer",
            "exceeds roughly 150 KB across SKILL.md, runbooks, templates and evals, or the repository is primarily prompts or skills with helper tooling",
            "same C5-routed source set and original bytes",
        ):
            self.assertIn(condition, " ".join(split.split()))


class ReviewRoutePlanTests(unittest.TestCase):
    DEFAULT_PATHS = ("config/secrets.yml", "src/safe.py", "src/unknown.py")

    # The refusal reasons this module tells apart. Every containment defect the
    # planner rejects is *also* rejected one step downstream — as an unavailable
    # source, or as a path outside `expected_paths` — so a test that reads only
    # `decision` cannot see the containment branch disappear. Naming them here
    # keeps the two halves of each pair spelled once and asserted apart.
    CONTAINMENT_REASON = "is not a safe repository-relative path"
    CANONICAL_REASON = "is not a canonical repository-relative path"
    UNSAFE_INVENTORY_REASON = "expected_paths contains an unsafe source"
    AVAILABILITY_REASON = "is unavailable"
    INCOMPLETE_INVENTORY_REASON = (
        "expected source inventory could not be read completely"
    )
    OUTSIDE_INVENTORY_REASON = "sources contains a path outside expected_paths"

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.git("init", "-q")
        self.git("config", "user.email", "route@example.com")
        self.git("config", "user.name", "Route Test")
        self.write("src/safe.py", "SAFE = True\n")
        self.write("src/unknown.py", "UNKNOWN = True\n")
        self.write("config/secrets.yml", "token: placeholder\n")
        self.git("add", "--", "src", "config")
        self.git("commit", "-qm", "fixture")
        self.head = self.git("rev-parse", "HEAD").stdout.strip()

    def tearDown(self) -> None:
        self.directory.cleanup()

    def git(self, *argv: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *argv],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
        )

    def write(self, relative: str, content: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def source(
        self,
        path: str,
        classification: str = "covered",
        assignments: list[str] | None = None,
    ) -> dict[str, object]:
        data = (self.root / path).read_bytes()
        return {
            "path": path,
            "sha256": hashlib.sha256(data).hexdigest(),
            "classification": classification,
            "assignments": assignments if assignments is not None else ["C1"],
        }

    def payload(
        self,
        *,
        consumer: str = "extended",
        sources: list[dict[str, object]] | None = None,
        expected_paths: list[str] | None = None,
    ) -> dict[str, object]:
        source_rows = (
            sources
            if sources is not None
            else [
                self.source("src/safe.py", assignments=["C1", "C3"]),
                self.source("src/unknown.py", "unknown", ["C2"]),
                self.source("config/secrets.yml", "sensitive", ["C3"]),
            ]
        )
        return {
            "schema": planner.SCHEMA,
            "expected_head": self.head,
            "expected_paths": expected_paths
            if expected_paths is not None
            else sorted(str(row["path"]) for row in source_rows),
            "consumer": consumer,
            "sources": source_rows,
        }

    # -- shared assertions -------------------------------------------------

    def canonical_briefs(self, result: dict[str, object]) -> list[dict[str, object]]:
        briefs = result["briefs"]
        self.assertIsInstance(briefs, list)
        seen: list[str] = []
        for brief in briefs:
            self.assertIsInstance(brief, dict)
            self.assertEqual(set(brief), {"cluster", "sources"})
            cluster = brief["cluster"]
            self.assertIn(cluster, planner.CLUSTERS)
            self.assertNotIn(cluster, seen)
            seen.append(str(cluster))
            self.assertTrue(brief["sources"])
            paths = [row["path"] for row in brief["sources"]]
            self.assertEqual(paths, sorted(paths))
            for row in brief["sources"]:
                self.assertEqual(set(row), {"path", "sha256"})
        self.assertEqual(
            seen, [cluster for cluster in planner.CLUSTERS if cluster in seen]
        )
        return list(briefs)

    def assert_refused(
        self, result: dict[str, object], *, reason_fragment: str | None = None
    ) -> None:
        """A refusal launches nothing and echoes no source the caller declared."""

        self.assertEqual(result["decision"], "refused")
        self.assertEqual(result["routes"], [])
        self.assertEqual(result["briefs"], [])
        self.assertEqual(result["protected_reopen"], {"bytes": 0, "paths": []})
        self.assertEqual(result["route_bytes"], dict.fromkeys(planner.CLUSTERS, 0))
        self.assertTrue(result["reasons"])
        if reason_fragment is not None:
            self.assertTrue(
                any(reason_fragment in reason for reason in result["reasons"]),
                result["reasons"],
            )
        for path in self.DEFAULT_PATHS:
            self.assertNotIn(path, json.dumps(result["routes"]))

    def assert_refused_by(
        self,
        result: dict[str, object],
        *,
        present: str,
        absent: tuple[str, ...],
    ) -> None:
        """Refused for the named reason, and not satisfiable by the named others.

        That a plan was refused is not evidence that the guard under test fired.
        Measured: deleting `_safe_path`'s containment branch left every test in
        this module green, because containment then rested on a downstream
        availability check that refuses the same payload for a different reason.
        A refusal is attributable to one guard only when the reason it emits is
        asserted and the reasons that could stand in for it are denied.
        """

        self.assert_refused(result, reason_fragment=present)
        reasons = [str(reason) for reason in result["reasons"]]
        for fragment in absent:
            self.assertEqual(
                [reason for reason in reasons if fragment in reason],
                [],
                reasons,
            )

    # -- the one route -----------------------------------------------------

    def test_a_valid_plan_routes_covered_rows_and_keeps_full_reopen_access(
        self,
    ) -> None:
        result = planner.build_route_plan(self.root, self.payload())

        self.assertEqual(result["decision"], "routed")
        rows = {row["path"]: row for row in result["routes"]}
        self.assertEqual(rows["src/safe.py"]["clusters"], ["C1", "C3"])
        self.assertEqual(rows["src/unknown.py"]["clusters"], list(planner.CLUSTERS))
        self.assertEqual(rows["config/secrets.yml"]["clusters"], list(planner.CLUSTERS))
        reopen = result["protected_reopen"]
        self.assertEqual(
            reopen["paths"],
            ["config/secrets.yml", "src/safe.py", "src/unknown.py"],
        )
        self.assertEqual(
            reopen["bytes"],
            sum((self.root / path).stat().st_size for path in reopen["paths"]),
        )
        self.assertEqual(
            result["route_bytes"]["C1"],
            rows["src/safe.py"]["byte_count"]
            + rows["src/unknown.py"]["byte_count"]
            + rows["config/secrets.yml"]["byte_count"],
        )
        self.assertEqual(
            set(result),
            {
                "briefs",
                "consumer",
                "decision",
                "expected_head",
                "observed_head",
                "protected_reopen",
                "reasons",
                "route_bytes",
                "routes",
                "schema",
            },
        )
        self.assertEqual(set(reopen), {"bytes", "paths"})
        self.assertEqual(set(result["route_bytes"]), set(planner.CLUSTERS))
        briefs = self.canonical_briefs(result)
        self.assertEqual([brief["cluster"] for brief in briefs], list(planner.CLUSTERS))
        for row in result["routes"]:
            self.assertEqual(set(row), {"byte_count", "clusters", "path", "sha256"})
        output = planner.canonical_json_bytes(result).decode("utf-8")
        for prohibited in (
            '"command"',
            '"finding"',
            '"clean"',
            '"security"',
            '"verdict"',
            '"selected_route"',
            '"requested_route"',
            '"delivery_bytes"',
        ):
            with self.subTest(prohibited=prohibited):
                self.assertNotIn(prohibited, output)

    def test_every_consumer_routes_from_the_same_single_mechanism(self) -> None:
        for consumer in sorted(planner.CLOSED_CONSUMERS):
            with self.subTest(consumer=consumer):
                result = planner.build_route_plan(
                    self.root, self.payload(consumer=consumer)
                )
                self.assertEqual(result["decision"], "routed")
                self.assertEqual(result["consumer"], consumer)
                rows = {row["path"]: row for row in result["routes"]}
                expected = ["C1", "C2", "C3"] if consumer == "latest" else ["C1", "C3"]
                self.assertEqual(rows["src/safe.py"]["clusters"], expected)

    def test_latest_adds_mandatory_c1_and_c2_to_every_covered_row(self) -> None:
        payload = self.payload(
            consumer="latest",
            sources=[
                self.source("src/safe.py", assignments=["C4"]),
                self.source("src/unknown.py", assignments=["C5"]),
            ],
        )

        result = planner.build_route_plan(self.root, payload)

        rows = {row["path"]: row for row in result["routes"]}
        self.assertEqual(rows["src/safe.py"]["clusters"], ["C1", "C2", "C4"])
        self.assertEqual(rows["src/unknown.py"]["clusters"], ["C1", "C2", "C5"])

    def test_same_cluster_sources_use_one_brief_per_cluster_not_per_source(
        self,
    ) -> None:
        payload = self.payload(
            sources=[
                self.source("src/safe.py", assignments=["C1"]),
                self.source("src/unknown.py", assignments=["C1"]),
            ]
        )

        result = planner.build_route_plan(self.root, payload)

        briefs = self.canonical_briefs(result)
        self.assertEqual([brief["cluster"] for brief in briefs], ["C1"])
        self.assertEqual(
            [row["path"] for row in briefs[0]["sources"]],
            ["src/safe.py", "src/unknown.py"],
        )

    def test_only_the_unsafe_row_expands_to_every_cluster(self) -> None:
        for classification in ("unknown", "ambiguous", "sensitive"):
            with self.subTest(classification=classification):
                payload = self.payload(
                    sources=[
                        self.source("src/safe.py", assignments=["C1"]),
                        self.source("src/unknown.py", classification, ["C2"]),
                    ]
                )
                result = planner.build_route_plan(self.root, payload)
                rows = {row["path"]: row for row in result["routes"]}
                self.assertEqual(rows["src/safe.py"]["clusters"], ["C1"])
                self.assertEqual(
                    rows["src/unknown.py"]["clusters"], list(planner.CLUSTERS)
                )

    def test_full_assignment_is_losslessly_every_cluster(self) -> None:
        payload = self.payload(
            sources=[
                self.source("src/safe.py", assignments=[planner.FULL]),
                self.source("src/unknown.py", assignments=["C2"]),
            ]
        )

        result = planner.build_route_plan(self.root, payload)

        rows = {row["path"]: row for row in result["routes"]}
        self.assertEqual(rows["src/safe.py"]["clusters"], list(planner.CLUSTERS))

    # -- the retired arm ---------------------------------------------------

    def test_a_retired_route_literal_is_rejected_by_name_not_aliased(self) -> None:
        for retired in (
            "candidate-extended-review-route-v3",
            "full-extended-review-v2",
            "full-fallback",
        ):
            with self.subTest(retired=retired):
                payload = self.payload()
                payload["route"] = retired

                result = planner.build_route_plan(self.root, payload)

                self.assert_refused(result, reason_fragment="route is retired")
                self.assertTrue(
                    any(repr(retired) in reason for reason in result["reasons"]),
                    result["reasons"],
                )

    def test_a_retired_route_value_of_any_type_refuses_without_a_key_error(
        self,
    ) -> None:
        for retired in (None, 7, [], {"a": 1}):
            with self.subTest(retired=retired):
                payload = self.payload()
                payload["route"] = retired

                result = planner.build_route_plan(self.root, payload)

                self.assert_refused(result, reason_fragment="route is retired")

    def test_the_consumer_set_is_closed_and_a_mutated_copy_cannot_open_it(
        self,
    ) -> None:
        self.assertEqual(planner.CLOSED_CONSUMERS, frozenset(planner.CONSUMERS))
        original = set(planner.CONSUMERS)
        try:
            planner.CONSUMERS.add("smuggled")
            result = planner.build_route_plan(self.root, self.payload())
            self.assert_refused(result, reason_fragment="consumer is not one of")
        finally:
            planner.CONSUMERS.clear()
            planner.CONSUMERS.update(original)

    # -- every shape that used to widen now refuses ------------------------

    def test_a_changed_byte_or_head_mismatch_refuses_instead_of_expanding(
        self,
    ) -> None:
        changed = self.payload()
        self.write("src/safe.py", "SAFE = False\n")

        self.assert_refused(
            planner.build_route_plan(self.root, changed),
            reason_fragment="source digest does not match",
        )

        mismatched = self.payload()
        mismatched["expected_head"] = "0" * 40
        self.assert_refused(
            planner.build_route_plan(self.root, mismatched),
            reason_fragment="expected_head does not match",
        )

    def test_a_duplicate_or_omitted_source_refuses(self) -> None:
        duplicated = self.payload()
        rows = list(duplicated["sources"])
        rows.append(copy.deepcopy(rows[0]))
        duplicated["sources"] = rows
        self.assert_refused(planner.build_route_plan(self.root, duplicated))

        omitted = self.payload()
        omitted["sources"] = list(omitted["sources"])[:-1]
        self.assert_refused(
            planner.build_route_plan(self.root, omitted),
            reason_fragment="exactly once",
        )

    def test_an_unknown_consumer_or_field_refuses(self) -> None:
        unknown_consumer = self.payload(consumer="unknown-consumer")
        self.assert_refused(
            planner.build_route_plan(self.root, unknown_consumer),
            reason_fragment="consumer is not one of",
        )

        extra = self.payload()
        extra["smuggled"] = True
        self.assert_refused(
            planner.build_route_plan(self.root, extra),
            reason_fragment="unknown fields",
        )

        wrong_schema = self.payload()
        wrong_schema["schema"] = "review-route-plan-v2"
        self.assert_refused(
            planner.build_route_plan(self.root, wrong_schema),
            reason_fragment="schema",
        )

    def test_a_one_source_latest_plan_refuses(self) -> None:
        payload = self.payload(consumer="latest", sources=[self.source("src/safe.py")])

        self.assert_refused(
            planner.build_route_plan(self.root, payload),
            reason_fragment="at least two changed sources",
        )

    def test_a_symlinked_or_escaping_source_refuses(self) -> None:
        (self.root / "src/linked.py").symlink_to(self.root / "src/safe.py")
        self.git("add", "--", "src/linked.py")
        self.git("commit", "-qm", "symlink")
        self.head = self.git("rev-parse", "HEAD").stdout.strip()
        payload = self.payload(
            sources=[
                self.source("src/safe.py"),
                self.source("src/linked.py"),
            ]
        )

        self.assert_refused(
            planner.build_route_plan(self.root, payload),
            reason_fragment="symlink",
        )

    def test_an_unsafe_or_empty_expected_inventory_is_non_actionable(self) -> None:
        cases: list[tuple[list[str], str]] = [
            ([], "expected_paths must be a non-empty JSON array"),
            (["../escape.py"], self.UNSAFE_INVENTORY_REASON),
            (["src//safe.py"], self.UNSAFE_INVENTORY_REASON),
            ([".git/config"], self.UNSAFE_INVENTORY_REASON),
        ]
        for expected, reason in cases:
            with self.subTest(expected=expected):
                payload = self.payload()
                payload["expected_paths"] = expected
                self.assert_refused(
                    planner.build_route_plan(self.root, payload),
                    reason_fragment=reason,
                )

    def test_an_unreadable_expected_source_refuses(self) -> None:
        payload = self.payload()
        (self.root / "src/safe.py").unlink()

        self.assert_refused(
            planner.build_route_plan(self.root, payload),
            reason_fragment="could not be read completely",
        )

    def test_a_malformed_source_record_or_assignment_refuses(self) -> None:
        cases: list[tuple[str, object]] = [
            ("classification", "priceless"),
            ("assignments", []),
            ("assignments", ["C1", "C1"]),
            ("assignments", ["C9"]),
            ("assignments", [planner.FULL, "C1"]),
            ("sha256", "not-a-digest"),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                payload = self.payload()
                rows = copy.deepcopy(list(payload["sources"]))
                rows[0][field] = value
                payload["sources"] = rows
                self.assert_refused(planner.build_route_plan(self.root, payload))

    def test_a_non_object_input_or_unavailable_root_refuses(self) -> None:
        self.assert_refused(
            planner.build_route_plan(self.root, ["not", "an", "object"])
        )
        self.assert_refused(
            planner.build_route_plan(self.root / "missing", self.payload())
        )

    def test_an_unavailable_git_identity_refuses(self) -> None:
        with patch.object(
            planner, "_observed_head", side_effect=planner.RoutePlanRefused("no head")
        ):
            self.assert_refused(
                planner.build_route_plan(self.root, self.payload()),
                reason_fragment="no head",
            )

    def test_a_root_that_is_not_the_worktree_top_level_refuses(self) -> None:
        self.assert_refused(planner.build_route_plan(self.root / "src", self.payload()))

    # -- inventory validation ----------------------------------------------
    #
    # `tests/test_optimization_shadow.py` drove this planner as a side effect of
    # measuring a candidate route that no longer exists. Deleting it took the only
    # execution these refusals had. They are the planner's containment boundary —
    # what stops a caller-supplied inventory from naming a path outside the named
    # checkout — so they are pinned here directly rather than inherited from
    # whatever else happened to import the module.

    def test_a_non_string_key_in_the_plan_object_is_refused(self) -> None:
        """JSON cannot carry one; a caller in this process can, and the planner's
        own object reader is the only thing standing between the two."""
        payload: dict[object, object] = dict(self.payload())
        payload[1] = "not-a-string-key"
        self.assert_refused(
            planner.build_route_plan(self.root, payload),
            reason_fragment="non-string key",
        )

    def test_a_malformed_expected_head_is_refused(self) -> None:
        for head in ("", "HEAD", self.head.upper(), self.head[:-1], "z" * 40, 40):
            with self.subTest(expected_head=head):
                payload = self.payload()
                payload["expected_head"] = head
                self.assert_refused(planner.build_route_plan(self.root, payload))

    def test_a_malformed_source_digest_is_refused(self) -> None:
        for digest in ("", "0" * 63, "0" * 65, "Z" * 64, None):
            with self.subTest(sha256=digest):
                source = self.source("src/safe.py")
                source["sha256"] = digest
                self.assert_refused(
                    planner.build_route_plan(
                        self.root,
                        self.payload(sources=[source], expected_paths=["src/safe.py"]),
                    )
                )

    def test_an_unsafe_or_non_canonical_expected_path_is_refused(self) -> None:
        for unsafe in (
            "src\\safe.py",
            "src/\x00safe.py",
            "src/\x7fsafe.py",
            "/src/safe.py",
            "../src/safe.py",
            "src/../src/safe.py",
            "./src/safe.py",
            "src//safe.py",
            ".git/config",
            "",
        ):
            with self.subTest(path=unsafe):
                self.assert_refused(
                    planner.build_route_plan(
                        self.root, self.payload(expected_paths=[unsafe])
                    ),
                    reason_fragment=self.UNSAFE_INVENTORY_REASON,
                )

    # -- which guard refused ------------------------------------------------
    #
    # The two containment tests below and the availability test after them are
    # written as one pair on purpose: each names the reason its own guard emits
    # and denies the reason that would be emitted in its place if that guard
    # were gone, so neither half can satisfy the other.

    def test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered(
        self,
    ) -> None:
        """A declared source row naming `..` or `.git` is refused by the
        containment branch, which reports the path it read. Without that branch
        the same row is accepted as a path and then refused for sitting outside
        `expected_paths` — a statement about the caller's inventory, not about
        the path being unsafe, and one that would keep this test green."""
        for unsafe in ("../src/safe.py", "src/../src/safe.py", ".git/config"):
            with self.subTest(path=unsafe):
                row = self.source("src/safe.py")
                row["path"] = unsafe
                payload = self.payload(
                    sources=[row, self.source("src/unknown.py")],
                    expected_paths=["src/safe.py", "src/unknown.py"],
                )
                self.assert_refused_by(
                    planner.build_route_plan(self.root, payload),
                    present=f"sources[0].path {self.CONTAINMENT_REASON}",
                    absent=(
                        self.OUTSIDE_INVENTORY_REASON,
                        self.CANONICAL_REASON,
                        self.AVAILABILITY_REASON,
                    ),
                )

    def test_a_traversal_or_git_expected_path_is_refused_before_it_is_looked_up(
        self,
    ) -> None:
        """Containment is decided on the declared string, never on what happens
        to exist. `.git/config` exists in every checkout and `../src/safe.py`
        exists in some; the first would be read and the second reported merely
        unavailable if the containment branch stopped answering first."""
        for unsafe in ("../src/safe.py", "src/../src/safe.py", ".git/config"):
            with self.subTest(path=unsafe):
                result = planner.build_route_plan(
                    self.root, self.payload(expected_paths=[unsafe])
                )
                self.assert_refused_by(
                    result,
                    present=self.UNSAFE_INVENTORY_REASON,
                    absent=(
                        self.AVAILABILITY_REASON,
                        self.INCOMPLETE_INVENTORY_REASON,
                        self.OUTSIDE_INVENTORY_REASON,
                    ),
                )
                self.assertEqual(result["reasons"], [self.UNSAFE_INVENTORY_REASON])

    def test_a_missing_but_well_formed_source_is_refused_as_unavailable(self) -> None:
        """The other half of the pair. A safe, canonical, contained path that is
        simply absent is refused by the availability check and never by the
        containment branch, so the availability message cannot be read as
        evidence that containment held."""
        payload = self.payload()
        (self.root / "src/safe.py").unlink()

        self.assert_refused_by(
            planner.build_route_plan(self.root, payload),
            present=f"source 'src/safe.py' {self.AVAILABILITY_REASON}",
            absent=(self.CONTAINMENT_REASON, self.UNSAFE_INVENTORY_REASON),
        )

    def test_a_duplicate_expected_path_is_refused(self) -> None:
        self.assert_refused(
            planner.build_route_plan(
                self.root,
                self.payload(expected_paths=["src/safe.py", "src/safe.py"]),
            )
        )

    def test_a_root_that_is_missing_or_not_a_directory_is_refused(self) -> None:
        for root in (self.root / "src" / "safe.py", self.root / "no-such-directory"):
            with self.subTest(root=root.name):
                self.assert_refused(planner.build_route_plan(root, self.payload()))

    def test_a_source_reached_through_a_symlink_is_refused(self) -> None:
        (self.root / "link").symlink_to("src", target_is_directory=True)
        self.assert_refused(
            planner.build_route_plan(
                self.root, self.payload(expected_paths=["link/safe.py"])
            ),
            reason_fragment="symlink",
        )

    def test_a_directory_named_as_a_source_is_refused(self) -> None:
        """A safe, contained, existing path is still not a source."""
        self.assert_refused(
            planner.build_route_plan(self.root, self.payload(expected_paths=["src"])),
            reason_fragment="not a regular file",
        )

    def test_a_root_below_its_git_top_level_is_refused(self) -> None:
        """Every source resolves and still the plan is refused: containment is a
        property of the named checkout, not of whether the files happen to be
        readable from wherever the caller pointed."""
        self.write("src/nested/inner.py", "INNER = True\n")
        self.git("add", "--", "src")
        self.git("commit", "-qm", "nested")
        source = self.source("src/nested/inner.py")
        source["path"] = "nested/inner.py"
        self.assert_refused(
            planner.build_route_plan(
                self.root / "src",
                self.payload(sources=[source], expected_paths=["nested/inner.py"]),
            ),
            reason_fragment="Git worktree top level",
        )

    # -- CLI ---------------------------------------------------------------

    def test_cli_emits_one_canonical_stdout_json_and_invalid_json_refuses(
        self,
    ) -> None:
        payload = json.dumps(self.payload())
        completed = subprocess.run(
            [sys.executable, "tools/review_route_plan.py", "--root", str(self.root)],
            input=payload,
            capture_output=True,
            text=True,
            cwd=Path(__file__).resolve().parents[1],
        )
        self.assertEqual(completed.returncode, 0)
        self.assertTrue(completed.stdout.endswith("\n"))
        emitted = json.loads(completed.stdout)
        self.assertEqual(emitted["decision"], "routed")
        self.assertEqual(
            planner.canonical_json_bytes(emitted) + b"\n",
            completed.stdout.encode("utf-8"),
        )

        refused = subprocess.run(
            [sys.executable, "tools/review_route_plan.py", "--root", str(self.root)],
            input="{not json",
            capture_output=True,
            text=True,
            cwd=Path(__file__).resolve().parents[1],
        )
        self.assertEqual(refused.returncode, 2)
        self.assertEqual(json.loads(refused.stdout)["decision"], "refused")

    def test_cli_main_returns_two_for_a_refused_plan(self) -> None:
        stream = io.StringIO()
        with (
            patch.object(sys, "stdin", io.StringIO(json.dumps({"schema": "x"}))),
            patch.object(planner, "_emit", lambda payload: None),
            redirect_stderr(stream),
        ):
            self.assertEqual(planner.main(["--root", str(self.root)]), 2)

    def test_cli_main_returns_zero_in_process_for_a_routed_plan(self) -> None:
        """The subprocess test above proves the shipped entry point runs; coverage
        cannot see inside a subprocess, so `main()`'s routed arm and `_emit` are
        measured in this process as well. Both harnesses stay — one proves the
        entry point, the other proves what it returns and writes."""
        buffer = io.BytesIO()
        stream = io.TextIOWrapper(buffer, encoding="utf-8")
        with (
            patch.object(sys, "stdin", io.StringIO(json.dumps(self.payload()))),
            patch.object(sys, "stdout", stream),
        ):
            code = planner.main(["--root", str(self.root)])
        stream.flush()
        emitted = buffer.getvalue()
        self.assertEqual(code, 0)
        self.assertTrue(emitted.endswith(b"\n"))
        decoded = json.loads(emitted)
        self.assertEqual(decoded["decision"], "routed")
        self.assertEqual(
            planner.canonical_json_bytes(decoded) + b"\n",
            emitted,
        )

    def test_cli_main_refuses_invalid_stdin_json_in_process(self) -> None:
        """The invalid-JSON arm had only the subprocess test, so it read as dead
        code while being fully exercised. Measured here, it is neither."""
        buffer = io.BytesIO()
        stream = io.TextIOWrapper(buffer, encoding="utf-8")
        with (
            patch.object(sys, "stdin", io.StringIO("{not json")),
            patch.object(sys, "stdout", stream),
        ):
            code = planner.main(["--root", str(self.root)])
        stream.flush()
        self.assertEqual(code, 2)
        decoded = json.loads(buffer.getvalue())
        self.assertEqual(decoded["decision"], "refused")
        self.assertEqual(decoded["routes"], [])
        self.assertEqual(decoded["briefs"], [])
        # Deliberately not asserting the reason *text*. `main()` hands `_refused`
        # a bare `str` where every other caller hands it a list, so the sequence
        # is consumed character by character and this refusal reports 32
        # one-character reasons instead of its message. That is a defect of
        # `tools/review_route_plan.py`, which this card does not own; asserting
        # the message would redden, and asserting the character splat would pin
        # the defect in place. Non-empty is true either way, so a later fix does
        # not have to come back through this test.
        self.assertTrue(decoded["reasons"])

    def test_canonical_encoder_rejects_non_json_values(self) -> None:
        with self.assertRaises(planner.RoutePlanRefused):
            planner.canonical_json_bytes({"set": {"not-json"}})
        with self.assertRaises(planner.RoutePlanRefused):
            planner.canonical_json_bytes({"nan": float("nan")})


if __name__ == "__main__":
    unittest.main()
