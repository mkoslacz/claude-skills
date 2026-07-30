"""Contract tests for the pure terminal-continuation router."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "brain-memory" / "tools" / "terminal_continuation.py"
SPEC = importlib.util.spec_from_file_location("terminal_continuation", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
ROUTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ROUTER)

CONTENT_A = "sha256:" + "a" * 64
CONTENT_B = "sha256:" + "b" * 64
HEAD_A = "sha256:" + "c" * 64
HEAD_B = "sha256:" + "d" * 64
GIT_HEAD = "git:" + "e" * 40


def ref_set(
    head: str = HEAD_A,
    *,
    repo_id: str = "repo_claude_skills",
    component: str = "toolkit",
) -> list[dict[str, str]]:
    tree = f"tree:{head}" if head.startswith("sha256:") else f"git-tree:{head[4:]}"
    return [
        {
            "repo_id": repo_id,
            "component": component,
            "head": head,
            "tree": tree,
            "content_digest": CONTENT_A,
        }
    ]


def reference(
    artifact_id: str,
    digest: str,
    run_id: str,
    name: str,
    *,
    head: str = HEAD_A,
    component: str = "toolkit",
) -> dict[str, object]:
    return {
        "artifact_id": artifact_id,
        "digest": digest,
        "run_id": run_id,
        "repository_id": "repo_claude_skills",
        "repository_key": "github.com/mkoslacz/claude-skills",
        "document_ref": (
            f"repo:github.com/mkoslacz/claude-skills@{head}:docs/impl-guides/{name}.md"
        ),
        "ref_set": ref_set(head, component=component),
    }


def facts() -> dict[str, object]:
    return {
        "contract": 2,
        "invocation": {
            "skill": "impl-guide",
            "mode": "normal",
            "invocation_key": "terminal-router-matrix",
            "interaction": "interactive",
            "occurred_at": "2026-07-30T10:15:00Z",
        },
        "terminal": {"outcome": "done", "state": "current"},
        "context": {
            "project": "claude skills",
            "repository": "github.com/mkoslacz/claude-skills",
        },
        "evidence": {
            "source": [
                reference(
                    "art_terminal_source",
                    CONTENT_A,
                    "run_terminal_source",
                    "terminal-source",
                )
            ],
            "output": [
                reference(
                    "art_terminal_output",
                    CONTENT_B,
                    "run_terminal_output",
                    "terminal-output",
                )
            ],
            "graph": {
                "frontier": ["evt_terminal_frontier"],
                "lint": "complete",
                "ref_set": ref_set(),
                "quality": ["tests: 1 passed", "lint: complete"],
            },
        },
        "boundary": {
            "work": "not_started",
            "integration": "not_integrated",
            "evidence": "not_observed",
            "release": "not_merged",
            "attempt_ids": [],
            "selected_cases": ["case_" + "1" * 24],
            "outstanding_cases": ["case_" + "2" * 24],
            "new_cases": [],
        },
        "routing": {
            "source_count": 1,
            "source_actionable": True,
            "guide_ready": False,
            "attempt_exists": False,
            "verification_findings": False,
            "full_findings_opt_in": False,
            "active_backlog_complete_companion": False,
            "active_backlog_opt_in": False,
            "code_moved_since_review": False,
            "open_threads_census_needed": False,
            "partial_root": False,
            "review_signal": "none",
            "comparable_review": False,
        },
    }


def with_refresh_proof(raw: dict[str, object], state: str) -> dict[str, object]:
    result = copy.deepcopy(raw)
    result["terminal"] = {
        "outcome": "partial"
        if state in {"changed_source", "missing_prerequisite"}
        else "done",
        "state": state,
        **(
            {"blocker": "named prerequisite"}
            if state in {"changed_source", "missing_prerequisite"}
            else {}
        ),
    }
    expected = ref_set(HEAD_B)
    actual = ref_set(HEAD_A)
    source_status = {
        "request_stale": "same",
        "code_moved": "same",
        "carried_forward": "carried",
        "parallel": "parallel",
        "changed_source": "changed",
        "missing_prerequisite": "missing",
    }[state]
    if state == "code_moved":
        expected, actual = ref_set(HEAD_A), ref_set(HEAD_B)
    if state == "missing_prerequisite":
        expected, actual = ref_set(HEAD_A), ref_set(HEAD_A)
    if state == "parallel":
        result["evidence"] = {
            **result["evidence"],
            "graph": {
                **result["evidence"]["graph"],
                "frontier": ["evt_terminal_frontier", "evt_terminal_parallel"],
            },
        }
        expected, actual = ref_set(HEAD_A), ref_set(HEAD_A)
    carried_source = None
    if state == "carried_forward":
        carried_source = result["evidence"]["source"][0]
    result["refresh_proof"] = {
        "graph_heads": result["evidence"]["graph"]["frontier"],
        "expected_ref_set": expected,
        "actual_ref_set": actual,
        "snapshot_verified": True,
        "source_status": source_status,
        "carried_source": carried_source,
    }
    return result


class TerminalContinuationRouterTests(unittest.TestCase):
    maxDiff = None

    def route(self, raw: dict[str, object]) -> dict[str, object]:
        return ROUTER.route_terminal(raw)

    def test_priority_matrix_selects_one_primary_and_proactive_branch(self) -> None:
        matrix: list[tuple[str, dict[str, object], str]] = []

        blocked = facts()
        blocked["terminal"] = {
            "outcome": "blocked",
            "state": "current",
            "blocker": "missing receipt",
        }
        matrix.append(("blocked", blocked, "unblock"))

        verify = facts()
        verify["boundary"] = {
            "work": "implemented",
            "integration": "integrated",
            "evidence": "unverified",
            "release": "not_merged",
            "attempt_ids": ["attempt_terminal_router"],
            "selected_cases": ["case_" + "1" * 24],
            "outstanding_cases": [],
            "new_cases": [],
        }
        verify["routing"] = {**verify["routing"], "attempt_exists": True}
        matrix.append(("implementation", verify, "impl_verify"))

        follow_findings = facts()
        follow_findings["evidence"] = {
            **follow_findings["evidence"],
            "findings": reference(
                "art_terminal_findings",
                CONTENT_B,
                "run_terminal_findings",
                "terminal-findings",
            ),
        }
        follow_findings["routing"] = {
            **follow_findings["routing"],
            "verification_findings": True,
            "full_findings_opt_in": True,
        }
        matrix.append(("verification", follow_findings, "follow_findings"))

        matrix.append(("single-source guide", facts(), "impl_guide"))

        start = facts()
        start["evidence"] = {
            **start["evidence"],
            "source": [],
            "guide": reference(
                "art_terminal_guide",
                CONTENT_A,
                "run_terminal_guide",
                "terminal-guide",
            ),
        }
        start["routing"] = {
            **start["routing"],
            "source_count": 0,
            "source_actionable": False,
            "guide_ready": True,
        }
        matrix.append(("guide without attempt", start, "start_impl"))

        sweep = facts()
        sweep["evidence"] = {
            **sweep["evidence"],
            "source": [
                reference(
                    "art_terminal_source",
                    CONTENT_A,
                    "run_terminal_source",
                    "terminal-source",
                ),
                reference(
                    "art_terminal_second",
                    CONTENT_B,
                    "run_terminal_second",
                    "terminal-second",
                ),
            ],
        }
        sweep["routing"] = {
            **sweep["routing"],
            "source_count": 2,
            "source_actionable": False,
        }
        matrix.append(("sweep", sweep, "coverage_index"))

        review = facts()
        review["terminal"] = {"outcome": "partial", "state": "graphless"}
        review["evidence"] = {"source": [], "output": []}
        review["routing"] = {
            **review["routing"],
            "source_count": 0,
            "source_actionable": False,
        }
        matrix.append(("review", review, "scoped_review"))

        verified = facts()
        verified["evidence"] = {**verified["evidence"], "source": []}
        verified["boundary"] = {
            "work": "verified",
            "integration": "integrated",
            "evidence": "verified",
            "release": "not_deployed",
            "attempt_ids": ["attempt_terminal_verified"],
            "selected_cases": [],
            "outstanding_cases": [],
            "new_cases": [],
        }
        verified["routing"] = {
            **verified["routing"],
            "source_count": 0,
            "source_actionable": False,
        }
        matrix.append(("verified scoped", verified, "next_cycle"))

        for label, raw, expected in matrix:
            with self.subTest(label=label):
                result = self.route(raw)
                print(
                    json.dumps(
                        {
                            "matrix_row": label,
                            "facts": raw,
                            "primary": result["primary"],
                            "proactive": result["proactive"],
                        },
                        ensure_ascii=False,
                        sort_keys=True,
                    )
                )
                self.assertEqual(expected, result["primary"]["branch"])
                self.assertTrue(result["primary"]["why"])
                self.assertTrue(result["proactive"]["why"])
                self.assertTrue(result["proactive"]["not_before"])

    def test_stale_matrix_requires_proof_and_distinguishes_confirmation_modes(
        self,
    ) -> None:
        expected = {
            "request_stale": "refresh_request",
            "code_moved": "confirm_manual_hotfix",
            "carried_forward": "rebuild_carried_forward",
            "parallel": "reconcile",
        }
        for state, branch in expected.items():
            raw = with_refresh_proof(facts(), state)
            with self.subTest(state=state):
                result = self.route(raw)
                self.assertEqual(branch, result["primary"]["branch"])
                self.assertEqual(
                    "NEEDS_REFRESH_CONFIRMATION", result["refresh"]["confirmation"]
                )
                if state == "parallel":
                    self.assertEqual("reconcile", result["refresh"]["required_action"])
                    self.assertNotIn("question", result["refresh"])
                else:
                    self.assertEqual(
                        ROUTER.REFRESH_QUESTION, result["refresh"]["question"]
                    )

        for state in ("request_stale", "code_moved", "carried_forward"):
            raw = with_refresh_proof(facts(), state)
            raw["invocation"] = {**raw["invocation"], "interaction": "noninteractive"}
            with self.subTest(noninteractive=state):
                result = self.route(raw)
                self.assertEqual(
                    "NEEDS_REFRESH_CONFIRMATION", result["refresh"]["confirmation"]
                )
                self.assertNotIn("question", result["refresh"])

        for state in ("changed_source", "missing_prerequisite"):
            raw = with_refresh_proof(facts(), state)
            with self.subTest(blocked_state=state):
                result = self.route(raw)
                self.assertEqual("fresh_source_or_unblock", result["primary"]["branch"])
                self.assertNotIn("refresh", result)

    def test_goal_mode_preserves_a_real_generated_condition_byte_for_byte(self) -> None:
        raw = facts()
        condition = (
            "/goal Kontynuuj wyłącznie po świeżym resolverze.\n"
            "Nie używaj latest ani HEAD; literal $(nie-wykonuj) pozostaje tekstem."
        )
        raw["invocation"] = {
            **raw["invocation"],
            "mode": "goal",
            "goal_condition": condition,
        }
        result = ROUTER.prepare_terminal_continuation(raw)
        self.assertEqual("goal_condition", result["routing"]["primary"]["branch"])
        self.assertEqual(condition, result["routing"]["primary"]["command"])
        self.assertEqual(
            "deferred_after_goal", result["routing"]["proactive"]["branch"]
        )

    def test_chat_only_graphless_result_remains_honest(self) -> None:
        raw = facts()
        raw["invocation"] = {**raw["invocation"], "mode": "chat"}
        raw["terminal"] = {"outcome": "done", "state": "graphless"}
        raw["evidence"] = {"source": [], "output": []}
        raw["routing"] = {
            **raw["routing"],
            "source_count": 0,
            "source_actionable": False,
        }
        prepared = ROUTER.prepare_terminal_continuation(raw)
        self.assertEqual("scoped_review", prepared["routing"]["primary"]["branch"])
        self.assertNotIn("graph", prepared["facts"]["evidence"])

    def test_open_scope_never_falls_through_to_next_cycle(self) -> None:
        raw = facts()
        raw["evidence"] = {**raw["evidence"], "source": []}
        raw["routing"] = {
            **raw["routing"],
            "source_count": 0,
            "source_actionable": False,
        }
        self.assertEqual("preserve_open_scope", self.route(raw)["primary"]["branch"])

    def test_proactive_recommendations_require_their_specific_evidence(self) -> None:
        verify = facts()
        verify["boundary"] = {
            "work": "implemented",
            "integration": "integrated",
            "evidence": "unverified",
            "release": "not_merged",
            "attempt_ids": ["attempt_terminal_router"],
            "selected_cases": [],
            "outstanding_cases": [],
            "new_cases": [],
        }
        verify["routing"] = {
            **verify["routing"],
            "attempt_exists": True,
            "partial_root": True,
            "comparable_review": True,
            "code_moved_since_review": True,
        }
        self.assertEqual("scoped_review", self.route(verify)["proactive"]["branch"])

        no_census = facts()
        no_census["routing"] = {
            **no_census["routing"],
            "open_threads_census_needed": False,
        }
        self.assertEqual(
            "no_extra_action", self.route(no_census)["proactive"]["branch"]
        )

        active = facts()
        active["routing"] = {
            **active["routing"],
            "active_backlog_complete_companion": True,
            "active_backlog_opt_in": True,
        }
        self.assertEqual("active_backlog", self.route(active)["proactive"]["branch"])

    def test_prepare_is_deterministic_and_exposes_writer_interface(self) -> None:
        first = ROUTER.prepare_terminal_continuation(facts())
        second = ROUTER.prepare_terminal_continuation(copy.deepcopy(facts()))
        self.assertEqual(first["continuation_id"], second["continuation_id"])
        self.assertEqual(first["handoff"], second["handoff"])
        self.assertEqual(first["record"], second["record"])
        self.assertEqual("20260730-101500Z", first["filename_stamp"])
        self.assertIn(first["continuation_id"], first["filename_key"])
        self.assertEqual(first["terminal_key"], first["record"]["terminal_key"])
        self.assertEqual("pending", first["memory_write"])
        self.assertEqual("unobserved", first["handoff_delivery"])
        self.assertEqual(
            "sha256:" + hashlib.sha256(first["handoff"].encode("utf-8")).hexdigest(),
            first["handoff_digest"],
        )
        self.assertEqual(first["handoff_digest"], first["record"]["handoff_digest"])
        self.assertEqual("pending", first["record"]["memory_write"])
        self.assertEqual("unobserved", first["record"]["handoff_delivery"])
        self.assertEqual(first["handoff"], first["record"]["handoff"])
        changed = facts()
        changed["boundary"] = {**changed["boundary"], "release": "pushed"}
        self.assertNotEqual(
            first["continuation_id"],
            ROUTER.prepare_terminal_continuation(changed)["continuation_id"],
        )

    def test_handoff_is_polish_portable_and_preserves_safe_literal_text(self) -> None:
        raw = facts()
        raw["terminal"] = {
            "outcome": "blocked",
            "state": "current",
            "blocker": "literal $(do-not-run) text",
        }
        handoff = ROUTER.prepare_terminal_continuation(raw)["handoff"]
        self.assertIn("Kontynuuj wyłącznie", handoff)
        self.assertIn('"literal $(do-not-run) text"', handoff)
        self.assertIn("`case_" + "1" * 24 + "`", handoff)
        self.assertIn("tree=tree:sha256:", handoff)
        self.assertIn("Nie używaj `latest`, `HEAD`", handoff)
        self.assertIn("nie otwieraj ani nie zamykaj cases ręcznie", handoff)
        self.assertIn("ani `artifact://`", handoff)

    def test_rejects_untrusted_bodies_nonportable_identity_and_incomplete_evidence(
        self,
    ) -> None:
        source = facts()["evidence"]["source"][0]
        mutations: list[tuple[str, dict[str, object]]] = [
            ("unknown payload", {**facts(), "execute": "/start-impl"}),
            (
                "manual closure",
                {
                    **facts(),
                    "boundary": {**facts()["boundary"], "manual_closure": True},
                },
            ),
            (
                "forged delivery at root",
                {**facts(), "handoff_delivery": "shown"},
            ),
            (
                "forged delivery in terminal facts",
                {
                    **facts(),
                    "terminal": {
                        "outcome": "done",
                        "state": "current",
                        "handoff_delivery": "shown",
                    },
                },
            ),
            (
                "forged memory write",
                {**facts(), "memory_write": "available"},
            ),
            (
                "dynamic document ref",
                {
                    **facts(),
                    "evidence": {
                        **facts()["evidence"],
                        "source": [
                            {
                                **source,
                                "document_ref": "repo:github.com/mkoslacz/claude-skills@latest:docs/a.md",
                            }
                        ],
                    },
                },
            ),
            (
                "path-only repository",
                {**facts(), "context": {**facts()["context"], "repository": "foo/bar"}},
            ),
            (
                "branch repository",
                {
                    **facts(),
                    "context": {**facts()["context"], "repository": "branch:main"},
                },
            ),
            (
                "artifact handle",
                {
                    **facts(),
                    "evidence": {
                        **facts()["evidence"],
                        "output": [
                            {
                                **facts()["evidence"]["output"][0],
                                "document_ref": "artifact://docs/impl-guides/nope",
                            }
                        ],
                    },
                },
            ),
            (
                "report body",
                {
                    **facts(),
                    "context": {**facts()["context"], "project": "# report body"},
                },
            ),
            (
                "event json",
                {
                    **facts(),
                    "terminal": {
                        "outcome": "blocked",
                        "state": "current",
                        "blocker": '{"event_type":"attempt_started"}',
                    },
                },
            ),
            (
                "missing ref field",
                {
                    **facts(),
                    "evidence": {
                        **facts()["evidence"],
                        "source": [
                            {
                                **source,
                                "ref_set": [
                                    {
                                        "repo_id": "repo_claude_skills",
                                        "component": "toolkit",
                                        "head": HEAD_A,
                                    }
                                ],
                            }
                        ],
                    },
                },
            ),
            (
                "wrong repo binding",
                {
                    **facts(),
                    "evidence": {
                        **facts()["evidence"],
                        "source": [
                            {**source, "repository_key": "github.com/other/project"}
                        ],
                    },
                },
            ),
            (
                "stale without proof",
                {**facts(), "terminal": {"outcome": "done", "state": "code_moved"}},
            ),
        ]
        for label, raw in mutations:
            with (
                self.subTest(label=label),
                self.assertRaises(ROUTER.TerminalContinuationError),
            ):
                ROUTER.prepare_terminal_continuation(raw)

    def test_rejects_malformed_refresh_proof_and_supports_git_ref_sets(self) -> None:
        malformed = with_refresh_proof(facts(), "parallel")
        malformed["refresh_proof"] = {
            **malformed["refresh_proof"],
            "graph_heads": ["evt_terminal_frontier"],
        }
        with self.assertRaises(ROUTER.TerminalContinuationError):
            self.route(malformed)

        git = facts()
        git["evidence"] = {
            **git["evidence"],
            "source": [
                reference(
                    "art_terminal_git",
                    CONTENT_A,
                    "run_terminal_git",
                    "terminal-git",
                    head=GIT_HEAD,
                    component="services/search",
                )
            ],
        }
        self.assertEqual("impl_guide", self.route(git)["primary"]["branch"])

    def test_router_has_no_filesystem_or_process_side_effect(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            before = {str(path) for path in directory.rglob("*")}
            with mock.patch(
                "builtins.open", side_effect=AssertionError("no file access")
            ):
                result = ROUTER.prepare_terminal_continuation(facts())
            after = {str(path) for path in directory.rglob("*")}
        self.assertEqual(before, after)
        self.assertIn("handoff", result)
        source = MODULE_PATH.read_text(encoding="utf-8")
        self.assertNotIn("subprocess", source)
        self.assertNotIn("pathlib", source)

    def test_validated_output_is_json_safe_for_a_separate_writer(self) -> None:
        prepared = ROUTER.prepare_terminal_continuation(facts())
        encoded = json.dumps(prepared, ensure_ascii=False, sort_keys=True)
        self.assertIn(prepared["continuation_id"], encoded)
        self.assertEqual(prepared["handoff"], prepared["record"]["handoff"])
        self.assertIn(prepared["handoff_digest"], encoded)
        self.assertNotIn('"shown"', encoded)


if __name__ == "__main__":
    unittest.main()
