"""Contracts for the stateless V3 code-review route planner."""

from __future__ import annotations

import copy
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from tools import review_route_plan as planner


class ReviewRoutePlanTests(unittest.TestCase):
    """IMPL-06: only a complete, byte-pinned route may narrow one source."""

    DEFAULT_PATHS = ("config/secrets.yml", "src/safe.py", "src/unknown.py")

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
        route: str | None = planner.CONSUMER_ROUTES["extended"][1],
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
        result: dict[str, object] = {
            "schema": planner.SCHEMA,
            "expected_head": self.head,
            "expected_paths": expected_paths
            if expected_paths is not None
            else sorted(str(row["path"]) for row in source_rows),
            "consumer": consumer,
            "sources": source_rows,
        }
        if route is not None:
            result["route"] = route
        return result

    def accounting_candidate_payload(
        self,
        consumer: str,
        sources: list[dict[str, object]],
        *,
        full_prefix_bytes_per_brief: int = 0,
        control_assignments: list[str] | None = None,
    ) -> dict[str, object]:
        """Build one consumer's bound candidate receipt input."""

        paths: list[str] = []
        for source in sources:
            path = source["path"]
            self.assertIsInstance(path, str)
            paths.append(path)
        controls = (
            control_assignments if control_assignments is not None else [planner.FULL]
        )
        payload = self.payload(
            consumer=consumer,
            route=planner.CONSUMER_ROUTES[consumer][1],
            sources=sources,
            expected_paths=sorted(paths),
        )
        payload["delivery"] = {
            "full_prefix_bytes_per_brief": full_prefix_bytes_per_brief,
            "control_routes": [
                {"path": path, "assignments": list(controls)} for path in sorted(paths)
            ],
        }
        return payload

    def latest_candidate_payload(
        self,
        sources: list[dict[str, object]],
        *,
        full_prefix_bytes_per_brief: int = 0,
        control_assignments: list[str] | None = None,
    ) -> dict[str, object]:
        """Build the latest candidate's closed input without aggregate bytes."""

        return self.accounting_candidate_payload(
            "latest",
            sources,
            full_prefix_bytes_per_brief=full_prefix_bytes_per_brief,
            control_assignments=control_assignments,
        )

    def positive_latest_candidate_payload(self) -> dict[str, object]:
        """Make real route savings larger than the planner's exact stdout cost."""

        return self.positive_payback_candidate_payload("latest")

    def positive_redo_candidate_payload(self) -> dict[str, object]:
        """Build the redo receipt only when its actual delivery is cheaper."""

        return self.positive_payback_candidate_payload("redo")

    def positive_payback_candidate_payload(self, consumer: str) -> dict[str, object]:
        """Make real source-byte savings larger than planner accounting overhead."""

        self.write("src/safe.py", "S" * 10_000)
        self.write("src/unknown.py", "U" * 10_000)
        return self.accounting_candidate_payload(
            consumer,
            [
                self.source("src/safe.py", assignments=["C3"]),
                self.source("src/unknown.py", assignments=["C4"]),
                self.source("config/secrets.yml", "sensitive", ["C3"]),
            ],
            full_prefix_bytes_per_brief=97,
        )

    def canonical_briefs(self, result: dict[str, object]) -> list[dict[str, object]]:
        """Assert the output's one-per-cluster worker plan is closed and sorted."""

        raw_routes = result["routes"]
        self.assertIsInstance(raw_routes, list)
        routes = [row for row in raw_routes if isinstance(row, dict)]
        self.assertEqual(len(routes), len(raw_routes))
        expected: list[dict[str, object]] = []
        for cluster in planner.CLUSTERS:
            sources = [
                {"path": row["path"], "sha256": row["sha256"]}
                for row in routes
                if cluster in row["clusters"]
            ]
            if sources:
                expected.append({"cluster": cluster, "sources": sources})
        self.assertEqual(result["briefs"], expected)
        return expected

    def full_rows(
        self, result: dict[str, object], expected_paths: tuple[str, ...]
    ) -> list[dict[str, object]]:
        rows = result["routes"]
        self.assertIsInstance(rows, list)
        typed = [row for row in rows if isinstance(row, dict)]
        self.assertEqual(len(typed), len(rows))
        self.assertTrue(typed)
        paths: list[str] = []
        for row in typed:
            self.assertEqual(row["clusters"], list(planner.CLUSTERS))
            self.assertIsInstance(row["path"], str)
            paths.append(row["path"])
        self.assertEqual(paths, sorted(set(expected_paths)))
        self.canonical_briefs(result)
        return typed

    def test_candidate_routes_only_covered_rows_and_keeps_full_reopen_access(
        self,
    ) -> None:
        result = planner.build_route_plan(self.root, self.payload())

        self.assertEqual(result["decision"], "routed")
        self.assertEqual(
            result["selected_route"], planner.CONSUMER_ROUTES["extended"][1]
        )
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
        output = planner.canonical_json_bytes(result).decode("utf-8")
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
                "requested_route",
                "route_bytes",
                "routes",
                "schema",
                "selected_route",
            },
        )
        self.assertEqual(set(reopen), {"bytes", "paths"})
        self.assertEqual(set(result["route_bytes"]), set(planner.CLUSTERS))
        briefs = self.canonical_briefs(result)
        self.assertEqual([brief["cluster"] for brief in briefs], list(planner.CLUSTERS))
        for row in result["routes"]:
            self.assertEqual(set(row), {"byte_count", "clusters", "path", "sha256"})
        for prohibited in (
            '"command"',
            '"finding"',
            '"clean"',
            '"security"',
            '"verdict"',
        ):
            with self.subTest(prohibited=prohibited):
                self.assertNotIn(prohibited, output)

    def test_omitted_route_is_the_existing_full_extended_default(self) -> None:
        payload = self.payload(route=None)
        payload.pop("sources")

        result = planner.build_route_plan(self.root, payload)

        self.assertEqual(result["decision"], "full")
        self.assertEqual(
            result["requested_route"], planner.CONSUMER_ROUTES["extended"][0]
        )
        self.assertEqual(
            result["selected_route"], planner.CONSUMER_ROUTES["extended"][0]
        )
        self.assertEqual(result["reasons"], [])
        self.assertNotIn("delivery_bytes", result)
        self.assertNotIn("delivery_input", result)
        self.assertNotIn("delivery_input_sha256", result)
        self.full_rows(result, self.DEFAULT_PATHS)

    def test_all_consumers_use_only_their_closed_route_pairs(self) -> None:
        for consumer in planner.CLOSED_CONSUMER_ROUTES:
            with self.subTest(consumer=consumer):
                control, candidate = planner.CONSUMER_ROUTES[consumer]
                candidate_payload = (
                    self.positive_latest_candidate_payload()
                    if consumer == "latest"
                    else self.positive_redo_candidate_payload()
                    if consumer == "redo"
                    else self.payload(consumer=consumer, route=candidate)
                )
                expected_paths_raw = candidate_payload["expected_paths"]
                self.assertIsInstance(expected_paths_raw, list)
                expected_paths = tuple(expected_paths_raw)
                candidate_result = planner.build_route_plan(
                    self.root, candidate_payload
                )
                self.assertEqual(candidate_result["decision"], "routed")
                self.assertEqual(candidate_result["requested_route"], candidate)
                self.assertEqual(candidate_result["selected_route"], candidate)

                control_payload = copy.deepcopy(candidate_payload)
                control_payload.pop("route")
                control_payload.pop("sources")
                control_payload.pop("delivery", None)
                control_result = planner.build_route_plan(self.root, control_payload)
                self.assertEqual(control_result["decision"], "full")
                self.assertEqual(control_result["requested_route"], control)
                self.assertEqual(control_result["selected_route"], control)
                self.full_rows(control_result, expected_paths)

                for foreign_consumer, (
                    _,
                    foreign_candidate,
                ) in planner.CLOSED_CONSUMER_ROUTES.items():
                    if foreign_consumer == consumer:
                        continue
                    with self.subTest(
                        consumer=consumer, foreign_consumer=foreign_consumer
                    ):
                        wrong_pair = copy.deepcopy(candidate_payload)
                        wrong_pair["route"] = foreign_candidate
                        wrong_result = planner.build_route_plan(self.root, wrong_pair)
                        self.assertEqual(wrong_result["decision"], "full-fallback")
                        self.assertEqual(wrong_result["selected_route"], control)
                        self.full_rows(wrong_result, expected_paths)

    def test_mutated_public_route_maps_cannot_retarget_any_candidate(self) -> None:
        payload = self.positive_latest_candidate_payload()
        expected_control = planner._canonical_consumer_pair("latest")
        self.assertIsNotNone(expected_control)
        assert expected_control is not None
        retargeted_payload = copy.deepcopy(payload)
        retargeted_payload["route"] = "candidate-redo-review-route-v3"
        with patch.dict(
            planner.CONSUMER_ROUTES,
            {"latest": ("full-latest-review-v2", "candidate-redo-review-route-v3")},
        ):
            result = planner.build_route_plan(self.root, retargeted_payload)

        self.assertEqual(result["decision"], "full-fallback")
        self.assertEqual(result["selected_route"], expected_control[0])
        self.assertIn("consumer route pairs are not closed", result["reasons"])

        with (
            patch.dict(
                planner.CLOSED_CONSUMER_ROUTES,
                {
                    "latest": (
                        "full-latest-review-v2",
                        "candidate-redo-review-route-v3",
                    )
                },
            ),
            patch.dict(
                planner.CONSUMER_ROUTES,
                {
                    "latest": (
                        "full-latest-review-v2",
                        "candidate-redo-review-route-v3",
                    )
                },
            ),
        ):
            both_mutated = planner.build_route_plan(self.root, retargeted_payload)

        self.assertEqual(both_mutated["decision"], "full-fallback")
        self.assertEqual(both_mutated["selected_route"], expected_control[0])
        self.assertIn("consumer route pairs are not closed", both_mutated["reasons"])

    def test_latest_candidate_adds_c1_c2_and_uses_a_separate_full_receipt(
        self,
    ) -> None:
        candidate_payload = self.positive_latest_candidate_payload()

        candidate_result = planner.build_route_plan(self.root, candidate_payload)

        self.assertEqual(candidate_result["decision"], "routed")
        rows = {row["path"]: row for row in candidate_result["routes"]}
        self.assertEqual(rows["src/safe.py"]["clusters"], ["C1", "C2", "C3"])
        self.assertEqual(rows["src/unknown.py"]["clusters"], ["C1", "C2", "C4"])
        self.assertEqual(rows["config/secrets.yml"]["clusters"], list(planner.CLUSTERS))
        candidate_briefs = self.canonical_briefs(candidate_result)
        candidate_delivery = candidate_result["delivery_bytes"]
        self.assertEqual(
            set(candidate_delivery),
            {
                "candidate",
                "candidate_brief_count",
                "candidate_prefix",
                "candidate_prompt",
                "full_prefix_bytes_per_brief",
                "planner_stdout",
            },
        )
        self.assertEqual(
            candidate_delivery["candidate_brief_count"], len(candidate_briefs)
        )
        self.assertEqual(
            candidate_delivery["candidate_prefix"],
            candidate_delivery["full_prefix_bytes_per_brief"]
            * candidate_delivery["candidate_brief_count"],
        )
        self.assertEqual(
            candidate_delivery["candidate_prompt"],
            sum(candidate_result["route_bytes"].values()),
        )
        self.assertEqual(
            candidate_delivery["planner_stdout"],
            len(planner.canonical_json_bytes(candidate_result)) + 1,
        )
        self.assertEqual(
            candidate_delivery["candidate"],
            candidate_delivery["candidate_prefix"]
            + candidate_delivery["candidate_prompt"]
            + candidate_delivery["planner_stdout"],
        )

        full_payload = copy.deepcopy(candidate_payload)
        full_payload["route"] = planner.CONSUMER_ROUTES["latest"][0]
        full_result = planner.build_route_plan(self.root, full_payload)

        self.assertEqual(full_result["decision"], "full")
        self.assertEqual(
            full_result["selected_route"], planner.CONSUMER_ROUTES["latest"][0]
        )
        full_briefs = self.canonical_briefs(full_result)
        full_delivery = full_result["delivery_bytes"]
        self.assertEqual(
            set(full_delivery),
            {
                "control",
                "control_brief_count",
                "control_prefix",
                "control_prompt",
                "full_prefix_bytes_per_brief",
            },
        )
        self.assertEqual(full_delivery["control_brief_count"], len(full_briefs))
        self.assertEqual(full_delivery["control_brief_count"], len(planner.CLUSTERS))
        self.assertEqual(
            full_delivery["control_prefix"],
            full_delivery["full_prefix_bytes_per_brief"]
            * full_delivery["control_brief_count"],
        )
        self.assertEqual(
            full_delivery["control_prompt"], sum(full_result["route_bytes"].values())
        )
        self.assertEqual(
            full_delivery["control"],
            full_delivery["control_prefix"] + full_delivery["control_prompt"],
        )
        self.assertNotIn("planner_stdout", full_delivery)

        expected_delivery_input = {
            "full_prefix_bytes_per_brief": 97,
            "control_routes": [
                {"assignments": list(planner.CLUSTERS), "path": path}
                for path in full_result["protected_reopen"]["paths"]
            ],
        }
        self.assertEqual(candidate_result["delivery_input"], expected_delivery_input)
        self.assertEqual(full_result["delivery_input"], expected_delivery_input)
        expected_delivery_sha = hashlib.sha256(
            planner.canonical_json_bytes(expected_delivery_input)
        ).hexdigest()
        self.assertEqual(
            candidate_result["delivery_input_sha256"], expected_delivery_sha
        )
        self.assertEqual(full_result["delivery_input_sha256"], expected_delivery_sha)
        self.assertEqual(
            candidate_result["protected_reopen"], full_result["protected_reopen"]
        )
        self.assertNotEqual(
            planner.canonical_json_bytes(candidate_result),
            planner.canonical_json_bytes(full_result),
        )
        self.assertTrue(
            planner._has_strict_latest_payback(
                full_delivery["control"], candidate_delivery["candidate"]
            )
        )

    def test_every_review_consumer_has_cross_bound_distinct_arm_receipts(self) -> None:
        for consumer, (
            control_route,
            candidate_route,
        ) in planner.CLOSED_CONSUMER_ROUTES.items():
            with self.subTest(consumer=consumer):
                candidate_payload = (
                    self.positive_latest_candidate_payload()
                    if consumer == "latest"
                    else self.positive_redo_candidate_payload()
                    if consumer == "redo"
                    else self.accounting_candidate_payload(
                        consumer,
                        [
                            self.source("src/safe.py", assignments=["C3"]),
                            self.source("src/unknown.py", assignments=["C3"]),
                        ],
                        full_prefix_bytes_per_brief=23,
                    )
                )
                full_payload = copy.deepcopy(candidate_payload)
                full_payload["route"] = control_route

                candidate_result = planner.build_route_plan(
                    self.root, candidate_payload
                )
                full_result = planner.build_route_plan(self.root, full_payload)

                self.assertEqual(candidate_result["decision"], "routed")
                self.assertEqual(candidate_result["selected_route"], candidate_route)
                self.assertEqual(full_result["decision"], "full")
                self.assertEqual(full_result["selected_route"], control_route)
                candidate_briefs = self.canonical_briefs(candidate_result)
                full_briefs = self.canonical_briefs(full_result)
                self.assertEqual(len(full_briefs), len(planner.CLUSTERS))
                self.assertEqual(
                    [brief["cluster"] for brief in full_briefs],
                    list(planner.CLUSTERS),
                )

                candidate_delivery = candidate_result["delivery_bytes"]
                full_delivery = full_result["delivery_bytes"]
                self.assertEqual(
                    set(candidate_delivery),
                    {
                        "candidate",
                        "candidate_brief_count",
                        "candidate_prefix",
                        "candidate_prompt",
                        "full_prefix_bytes_per_brief",
                        "planner_stdout",
                    },
                )
                self.assertEqual(
                    set(full_delivery),
                    {
                        "control",
                        "control_brief_count",
                        "control_prefix",
                        "control_prompt",
                        "full_prefix_bytes_per_brief",
                    },
                )
                self.assertEqual(
                    candidate_delivery["candidate_brief_count"], len(candidate_briefs)
                )
                self.assertEqual(full_delivery["control_brief_count"], len(full_briefs))
                self.assertEqual(
                    candidate_delivery["candidate_prefix"],
                    candidate_delivery["full_prefix_bytes_per_brief"]
                    * candidate_delivery["candidate_brief_count"],
                )
                self.assertEqual(
                    full_delivery["control_prefix"],
                    full_delivery["full_prefix_bytes_per_brief"]
                    * full_delivery["control_brief_count"],
                )
                self.assertEqual(
                    candidate_delivery["candidate_prompt"],
                    sum(candidate_result["route_bytes"].values()),
                )
                self.assertEqual(
                    full_delivery["control_prompt"],
                    sum(full_result["route_bytes"].values()),
                )
                self.assertEqual(
                    candidate_delivery["candidate"],
                    candidate_delivery["candidate_prefix"]
                    + candidate_delivery["candidate_prompt"]
                    + candidate_delivery["planner_stdout"],
                )
                self.assertEqual(
                    full_delivery["control"],
                    full_delivery["control_prefix"] + full_delivery["control_prompt"],
                )
                self.assertEqual(
                    candidate_delivery["planner_stdout"],
                    len(planner.canonical_json_bytes(candidate_result)) + 1,
                )
                self.assertNotIn("control", candidate_delivery)
                self.assertNotIn("candidate", full_delivery)
                self.assertNotIn("planner_stdout", full_delivery)

                self.assertEqual(
                    candidate_result["delivery_input"], full_result["delivery_input"]
                )
                self.assertEqual(
                    candidate_result["delivery_input_sha256"],
                    full_result["delivery_input_sha256"],
                )
                self.assertEqual(
                    candidate_result["protected_reopen"],
                    full_result["protected_reopen"],
                )
                candidate_inventory = [
                    (row["path"], row["sha256"], row["byte_count"])
                    for row in candidate_result["routes"]
                ]
                full_inventory = [
                    (row["path"], row["sha256"], row["byte_count"])
                    for row in full_result["routes"]
                ]
                self.assertEqual(candidate_inventory, full_inventory)
                self.assertNotEqual(
                    planner.canonical_json_bytes(candidate_result),
                    planner.canonical_json_bytes(full_result),
                )

    def test_same_cluster_sources_use_one_brief_per_cluster_not_per_source(
        self,
    ) -> None:
        sources = [
            self.source("src/safe.py", assignments=["C3"]),
            self.source("src/unknown.py", assignments=["C3"]),
        ]
        payload = self.latest_candidate_payload(
            sources, full_prefix_bytes_per_brief=300
        )

        result = planner.build_route_plan(self.root, payload)

        self.assertEqual(result["decision"], "full-fallback")
        self.assertIn(
            "not strictly lower than control delivery bytes",
            " ".join(result["reasons"]),
        )
        candidate_routes = [
            (
                planner.LiveSource(
                    path=str(source["path"]),
                    sha256=str(source["sha256"]),
                    byte_count=(self.root / str(source["path"])).stat().st_size,
                ),
                planner._candidate_clusters(
                    "latest",
                    planner.CandidateSource(
                        path=str(source["path"]),
                        sha256=str(source["sha256"]),
                        classification="covered",
                        assignments=("C3",),
                    ),
                ),
            )
            for source in sources
        ]
        briefs = planner._briefs(candidate_routes)
        self.assertEqual([brief["cluster"] for brief in briefs], ["C1", "C2", "C3"])
        self.assertEqual(
            [len(brief["sources"]) for brief in briefs], [len(sources)] * 3
        )

    def test_redo_missing_or_nonpositive_delivery_stays_full(self) -> None:
        sources = [
            self.source("src/safe.py", assignments=["C3"]),
            self.source("src/unknown.py", assignments=["C4"]),
        ]
        missing_delivery = self.payload(
            consumer="redo",
            route=planner.CONSUMER_ROUTES["redo"][1],
            sources=sources,
            expected_paths=["src/safe.py", "src/unknown.py"],
        )
        nonpositive = self.accounting_candidate_payload(
            "redo", sources, full_prefix_bytes_per_brief=0
        )

        for label, payload, reason in (
            ("missing delivery", missing_delivery, "delivery must be a JSON object"),
            (
                "nonpositive delivery",
                nonpositive,
                "redo candidate delivery bytes are not strictly lower",
            ),
        ):
            with self.subTest(label=label):
                result = planner.build_route_plan(self.root, payload)
                self.assertEqual(result["decision"], "full-fallback")
                self.assertEqual(
                    result["selected_route"],
                    planner._canonical_consumer_pair("redo")[0],
                )
                self.assertIn(reason, " ".join(result["reasons"]))
                self.assertNotIn("delivery_bytes", result)
                self.full_rows(result, ("src/safe.py", "src/unknown.py"))

    def test_latest_one_source_bad_control_and_nonpositive_payback_stay_full(
        self,
    ) -> None:
        one_source = self.latest_candidate_payload(
            [self.source("src/safe.py", assignments=["C3"])]
        )
        two_small_sources = self.latest_candidate_payload(
            [
                self.source("src/safe.py", assignments=["C3"]),
                self.source("src/unknown.py", assignments=["C4"]),
            ]
        )
        bad_control = copy.deepcopy(two_small_sources)
        delivery = bad_control["delivery"]
        self.assertIsInstance(delivery, dict)
        controls = delivery["control_routes"]
        self.assertIsInstance(controls, list)
        first_control = controls[0]
        self.assertIsInstance(first_control, dict)
        first_control["assignments"] = ["C3"]
        missing_delivery = self.payload(
            consumer="latest",
            route=planner.CONSUMER_ROUTES["latest"][1],
        )

        cases = (
            ("one source", one_source, "at least two changed sources"),
            ("bad control", bad_control, "complete C1-C5 route"),
            ("missing delivery", missing_delivery, "delivery must be a JSON object"),
            (
                "nonpositive",
                two_small_sources,
                "not strictly lower than control delivery bytes",
            ),
        )
        for label, payload, reason in cases:
            with self.subTest(label=label):
                result = planner.build_route_plan(self.root, payload)
                self.assertEqual(result["decision"], "full-fallback")
                self.assertEqual(
                    result["selected_route"],
                    planner.CLOSED_CONSUMER_ROUTES["latest"][0],
                )
                self.assertIn(reason, " ".join(result["reasons"]))
                expected_paths = payload["expected_paths"]
                self.assertIsInstance(expected_paths, list)
                self.full_rows(result, tuple(expected_paths))

        self.assertFalse(planner._has_strict_latest_payback(100, 100))
        self.assertFalse(planner._has_strict_latest_payback(99, 100))
        self.assertTrue(planner._has_strict_latest_payback(100, 99))

    def test_latest_rejects_aggregate_or_ambiguous_prefix_totals(self) -> None:
        sources = [
            self.source("src/safe.py", assignments=["C3"]),
            self.source("src/unknown.py", assignments=["C4"]),
        ]
        aggregate_only = self.latest_candidate_payload(
            sources, full_prefix_bytes_per_brief=31
        )
        aggregate_delivery = aggregate_only["delivery"]
        self.assertIsInstance(aggregate_delivery, dict)
        aggregate_delivery.pop("full_prefix_bytes_per_brief")
        aggregate_delivery["full_prefix_bytes"] = (
            31 * len(sources) * len(planner.CLUSTERS)
        )

        mismatched_total = self.latest_candidate_payload(
            sources, full_prefix_bytes_per_brief=31
        )
        mismatched_delivery = mismatched_total["delivery"]
        self.assertIsInstance(mismatched_delivery, dict)
        mismatched_delivery["full_prefix_bytes"] = 1

        ambiguous_total = self.latest_candidate_payload(
            sources, full_prefix_bytes_per_brief=31
        )
        ambiguous_delivery = ambiguous_total["delivery"]
        self.assertIsInstance(ambiguous_delivery, dict)
        ambiguous_delivery["full_prefix_bytes"] = 31

        for label, payload in (
            ("aggregate only", aggregate_only),
            ("mismatched aggregate", mismatched_total),
            ("ambiguous aggregate", ambiguous_total),
        ):
            with self.subTest(label=label):
                result = planner.build_route_plan(self.root, payload)
                self.assertEqual(result["decision"], "full-fallback")
                self.assertIn(
                    "delivery has missing or unknown fields", result["reasons"]
                )

    def test_changed_byte_or_head_mismatch_expands_every_expected_source(self) -> None:
        for label, mutate in (
            (
                "changed source byte",
                lambda data: self.write("src/safe.py", "SAFE = False\n"),
            ),
            (
                "wrong expected head",
                lambda data: data.update(expected_head="0" * 40),
            ),
            (
                "malformed expected head",
                lambda data: data.update(expected_head="not-a-git-head"),
            ),
        ):
            with self.subTest(label=label):
                payload = self.payload()
                mutate(payload)
                result = planner.build_route_plan(self.root, payload)
                self.assertEqual(result["decision"], "full-fallback")
                self.assertEqual(
                    result["selected_route"], planner.CONSUMER_ROUTES["extended"][0]
                )
                self.full_rows(result, self.DEFAULT_PATHS)
                self.assertTrue(result["reasons"])
                if label == "changed source byte":
                    self.write("src/safe.py", "SAFE = True\n")

    def test_duplicate_or_omitted_source_never_runs_a_partial_candidate(self) -> None:
        duplicate = self.payload()
        duplicate_sources = duplicate["sources"]
        self.assertIsInstance(duplicate_sources, list)
        duplicate_sources.append(copy.deepcopy(duplicate_sources[0]))

        omitted = self.payload()
        omitted_sources = omitted["sources"]
        self.assertIsInstance(omitted_sources, list)
        omitted_sources.pop()

        for label, payload in (("duplicate", duplicate), ("omitted", omitted)):
            with self.subTest(label=label):
                result = planner.build_route_plan(self.root, payload)
                self.assertEqual(result["decision"], "full-fallback")
                self.full_rows(result, self.DEFAULT_PATHS)
                reason_text = " ".join(result["reasons"])
                self.assertTrue(
                    "duplicate" in reason_text or "exactly once" in reason_text,
                    reason_text,
                )

    def test_duplicate_expected_path_and_invalid_full_assignment_fall_back_whole(
        self,
    ) -> None:
        duplicate_expected = self.payload()
        expected = duplicate_expected["expected_paths"]
        self.assertIsInstance(expected, list)
        expected.append(expected[0])

        invalid_full = self.payload()
        invalid_sources = invalid_full["sources"]
        self.assertIsInstance(invalid_sources, list)
        first = invalid_sources[0]
        self.assertIsInstance(first, dict)
        first["assignments"] = [planner.FULL, "C1"]

        for label, payload in (
            ("duplicate expected", duplicate_expected),
            ("invalid FULL", invalid_full),
        ):
            with self.subTest(label=label):
                result = planner.build_route_plan(self.root, payload)
                self.assertEqual(result["decision"], "full-fallback")
                self.full_rows(result, self.DEFAULT_PATHS)

    def test_sensitive_unknown_and_ambiguous_rows_expand_only_themselves(self) -> None:
        sources = [
            self.source("src/safe.py", assignments=["C1"]),
            self.source("src/unknown.py", "ambiguous", ["C2"]),
            self.source("config/secrets.yml", "sensitive", ["C3"]),
        ]
        result = planner.build_route_plan(self.root, self.payload(sources=sources))

        self.assertEqual(result["decision"], "routed")
        rows = {row["path"]: row for row in result["routes"]}
        self.assertEqual(rows["src/safe.py"]["clusters"], ["C1"])
        self.assertEqual(rows["src/unknown.py"]["clusters"], list(planner.CLUSTERS))
        self.assertEqual(rows["config/secrets.yml"]["clusters"], list(planner.CLUSTERS))

    def test_symlink_or_unsafe_candidate_path_expands_the_expected_full_plan(
        self,
    ) -> None:
        link = self.root / "src/link.py"
        link.symlink_to("safe.py")
        symlink = self.payload(
            sources=[self.source("src/link.py")], expected_paths=["src/link.py"]
        )
        unsafe = self.payload()
        unsafe_sources = unsafe["sources"]
        self.assertIsInstance(unsafe_sources, list)
        unsafe_first = unsafe_sources[0]
        self.assertIsInstance(unsafe_first, dict)
        unsafe_first["path"] = "../outside.py"

        for label, payload, expected_paths in (
            ("symlink", symlink, ("src/link.py",)),
            ("unsafe", unsafe, self.DEFAULT_PATHS),
        ):
            with self.subTest(label=label):
                result = planner.build_route_plan(self.root, payload)
                self.assertEqual(result["decision"], "full-fallback")
                self.assertEqual(
                    result["selected_route"], planner.CONSUMER_ROUTES["extended"][0]
                )
                self.full_rows(result, expected_paths)

    def test_unknown_consumer_and_extra_source_fall_back_to_full(self) -> None:
        unknown = self.payload(consumer="scout")
        extra = self.payload()
        extra_sources = extra["sources"]
        self.assertIsInstance(extra_sources, list)
        extra_sources.append(
            {
                "path": "src/other.py",
                "sha256": "0" * 64,
                "classification": "covered",
                "assignments": ["C1"],
            }
        )

        unknown_fallback = planner.build_route_plan(self.root, unknown)
        self.assertEqual(unknown_fallback["decision"], "full-fallback")
        self.assertEqual(
            unknown_fallback["selected_route"], planner.FULL_FALLBACK_ROUTE
        )
        self.full_rows(unknown_fallback, self.DEFAULT_PATHS)

        fallback = planner.build_route_plan(self.root, extra)
        self.assertEqual(fallback["decision"], "full-fallback")
        self.full_rows(fallback, self.DEFAULT_PATHS)

    def test_unknown_route_schema_and_source_shape_stay_on_the_full_route(self) -> None:
        cases: list[tuple[str, dict[str, object]]] = []
        bad_route = self.payload()
        bad_route["route"] = "candidate-untrusted-v3"
        cases.append(("route", bad_route))
        bad_schema = self.payload()
        bad_schema["schema"] = "review-route-plan-v2"
        cases.append(("schema", bad_schema))
        bad_source = self.payload()
        bad_sources = bad_source["sources"]
        self.assertIsInstance(bad_sources, list)
        first = bad_sources[0]
        self.assertIsInstance(first, dict)
        first["classification"] = "cheap"
        cases.append(("source", bad_source))

        for label, payload in cases:
            with self.subTest(label=label):
                result = planner.build_route_plan(self.root, payload)
                self.assertEqual(result["decision"], "full-fallback")
                self.full_rows(result, self.DEFAULT_PATHS)

    def test_closed_input_and_filesystem_boundaries_fail_without_a_candidate(
        self,
    ) -> None:
        helpers: list[tuple[object, str]] = [
            (lambda: planner._object([], "input"), "JSON object"),
            (lambda: planner._object({1: "value"}, "input"), "non-string key"),
            (lambda: planner._string("", "value"), "non-empty string"),
            (lambda: planner._head("A" * 40, "head"), "lowercase"),
            (lambda: planner._sha256("A" * 64, "digest"), "lowercase"),
            (lambda: planner._safe_path("src\\safe.py", "path"), "safe"),
            (lambda: planner._safe_path("src/unsafe\n.py", "path"), "safe"),
            (lambda: planner._safe_path("/src/safe.py", "path"), "safe"),
            (lambda: planner._safe_path(".git/config", "path"), "safe"),
            (lambda: planner._safe_path("src//safe.py", "path"), "canonical"),
            (lambda: planner._expected_paths([]), "non-empty"),
        ]
        for check, message in helpers:
            with self.subTest(message=message):
                self.assertRaisesRegex(planner.RoutePlanRefused, message, check)

        with self.assertRaisesRegex(planner.RoutePlanRefused, "unavailable"):
            planner._root(self.root / "missing")
        with self.assertRaisesRegex(planner.RoutePlanRefused, "not a directory"):
            planner._root(self.root / "src/safe.py")
        with (
            tempfile.TemporaryDirectory() as directory,
            self.assertRaisesRegex(planner.RoutePlanRefused, "Git HEAD"),
        ):
            planner._observed_head(Path(directory))
        with self.assertRaisesRegex(planner.RoutePlanRefused, "worktree top level"):
            planner._observed_head(self.root / "src")
        with self.assertRaisesRegex(planner.RoutePlanRefused, "not a regular"):
            planner._contained_regular_file(self.root, "src")
        with self.assertRaisesRegex(planner.RoutePlanRefused, "unavailable"):
            planner._contained_regular_file(self.root, "src/missing.py")

    def test_unavailable_git_identity_keeps_recoverable_sources_on_full(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_path = root / "src/safe.py"
            source_path.parent.mkdir(parents=True)
            source_path.write_text("SAFE = True\n", encoding="utf-8")
            source_bytes = source_path.read_bytes()
            payload = {
                "schema": planner.SCHEMA,
                "expected_head": self.head,
                "expected_paths": ["src/safe.py"],
                "consumer": "extended",
                "route": planner.CONSUMER_ROUTES["extended"][1],
                "sources": [
                    {
                        "path": "src/safe.py",
                        "sha256": hashlib.sha256(source_bytes).hexdigest(),
                        "classification": "covered",
                        "assignments": ["C1"],
                    }
                ],
            }

            result = planner.build_route_plan(root, payload)

        self.assertEqual(result["decision"], "full-fallback")
        self.assertEqual(result["observed_head"], "")
        self.assertEqual(
            result["selected_route"], planner.CONSUMER_ROUTES["extended"][0]
        )
        self.full_rows(result, ("src/safe.py",))

    def test_unreadable_expected_source_never_claims_a_partial_full_plan(self) -> None:
        payload = self.payload()
        (self.root / "src/unknown.py").unlink()

        result = planner.build_route_plan(self.root, payload)

        self.assertEqual(result["decision"], "refused")
        self.assertEqual(result["routes"], [])
        self.assertIn(
            "expected source inventory could not be read completely",
            " ".join(result["reasons"]),
        )

    def test_unsafe_expected_inventory_is_non_actionable_not_partially_full(
        self,
    ) -> None:
        payload = self.payload(expected_paths=["src/safe.py", "../outside.py"])

        result = planner.build_route_plan(self.root, payload)

        self.assertEqual(result["decision"], "refused")
        self.assertEqual(result["routes"], [])
        self.assertIn("expected_paths contains an unsafe source", result["reasons"])

    def test_candidate_record_errors_and_closed_full_expansion(self) -> None:
        expected = ["src/safe.py"]
        digest = self.source("src/safe.py")["sha256"]
        self.assertIsInstance(digest, str)
        cases: list[tuple[object, str]] = [
            (None, "JSON array"),
            ([{"path": "src/safe.py"}], "missing or unknown"),
            (
                [
                    {
                        "path": "src/safe.py",
                        "sha256": digest,
                        "classification": "covered",
                        "assignments": [],
                    }
                ],
                "non-empty",
            ),
            (
                [
                    {
                        "path": "src/safe.py",
                        "sha256": digest,
                        "classification": "covered",
                        "assignments": ["C1", "C1"],
                    }
                ],
                "duplicate cluster",
            ),
            (
                [
                    {
                        "path": "src/safe.py",
                        "sha256": digest,
                        "classification": "covered",
                        "assignments": ["C9"],
                    }
                ],
                "closed C1-C5/FULL",
            ),
            (
                [
                    {
                        "path": "src/other.py",
                        "sha256": digest,
                        "classification": "covered",
                        "assignments": ["C1"],
                    }
                ],
                "outside expected_paths",
            ),
        ]
        for source_rows, message in cases:
            with self.subTest(message=message):
                _, errors = planner._candidate_sources(source_rows, expected)
                self.assertIn(message, " ".join(errors))

        full = planner.CandidateSource(
            path="src/safe.py",
            sha256=digest,
            classification="covered",
            assignments=(planner.FULL,),
        )
        self.assertEqual(planner._clusters_for(full), planner.CLUSTERS)

        control = self.payload(route=planner.CONSUMER_ROUTES["extended"][0])
        self.assertEqual(
            planner.build_route_plan(self.root, control)["decision"], "full"
        )
        for label, payload in (
            ("object", []),
            ("non-string route", {**self.payload(), "route": 1}),
            ("extra input", {**self.payload(), "unexpected": True}),
        ):
            with self.subTest(label=label):
                result = planner.build_route_plan(self.root, payload)
                self.assertIn(result["decision"], {"refused", "full-fallback"})
                self.assertNotEqual(
                    result["selected_route"],
                    planner.CONSUMER_ROUTES["extended"][1],
                )

    def test_cli_emits_one_canonical_stdout_json_and_invalid_json_refuses(self) -> None:
        output_bytes = io.BytesIO()
        stdout = io.TextIOWrapper(output_bytes, encoding="utf-8", write_through=True)
        stderr = io.StringIO()
        with (
            patch.object(sys, "stdin", io.StringIO(json.dumps(self.payload()))),
            patch.object(sys, "stdout", stdout),
            redirect_stderr(stderr),
        ):
            status = planner.main(["--root", str(self.root)])
        stdout.flush()
        output = output_bytes.getvalue()
        self.assertEqual(status, 0)
        self.assertEqual(stderr.getvalue(), "")
        self.assertTrue(output.endswith(b"\n"))
        expected = planner.build_route_plan(self.root, self.payload())
        self.assertEqual(
            output,
            json.dumps(
                expected,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("utf-8")
            + b"\n",
        )
        self.assertEqual(json.loads(output), expected)

        refused_bytes = io.BytesIO()
        refused_stdout = io.TextIOWrapper(
            refused_bytes, encoding="utf-8", write_through=True
        )
        with (
            patch.object(sys, "stdin", io.StringIO("not-json")),
            patch.object(sys, "stdout", refused_stdout),
            redirect_stderr(io.StringIO()),
        ):
            refused_status = planner.main(["--root", str(self.root)])
        refused_stdout.flush()
        self.assertEqual(refused_status, 2)
        self.assertEqual(json.loads(refused_bytes.getvalue())["decision"], "refused")

    def test_canonical_encoder_rejects_non_json_values(self) -> None:
        with self.assertRaisesRegex(planner.RoutePlanRefused, "canonical JSON"):
            planner.canonical_json_bytes({"set": {"not-json"}})


if __name__ == "__main__":
    unittest.main()
