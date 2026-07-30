"""Contract tests for the pure terminal-continuation router."""

from __future__ import annotations

import copy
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

DIGEST_A = "sha256:" + "a" * 64
DIGEST_B = "sha256:" + "b" * 64


def reference(artifact_id: str, digest: str, run_id: str, name: str) -> dict[str, str]:
    return {
        "artifact_id": artifact_id,
        "digest": digest,
        "run_id": run_id,
        "document_ref": f"repo:github.com/mkoslacz/claude-skills@{digest}:docs/impl-guides/{name}.md",
    }


def facts() -> dict[str, object]:
    return {
        "contract": 1,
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
                    DIGEST_A,
                    "run_terminal_source",
                    "terminal-source",
                )
            ],
            "output": [
                reference(
                    "art_terminal_output",
                    DIGEST_B,
                    "run_terminal_output",
                    "terminal-output",
                )
            ],
            "graph": {
                "frontier": ["evt_terminal_frontier"],
                "lint": "complete",
                "ref_set": [
                    {
                        "repo_id": "repo_claude_skills",
                        "component": "toolkit",
                        "head": DIGEST_A,
                    }
                ],
                "quality": ["tests: 1 passed", "lint: complete"],
            },
        },
        "boundary": {
            "work": "not_started",
            "integration": "not_integrated",
            "evidence": "not_observed",
            "release": "not_merged",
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
            "partial_root": False,
            "review_signal": "none",
            "comparable_review": False,
        },
    }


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
            "selected_cases": ["case_" + "1" * 24],
            "outstanding_cases": [],
            "new_cases": [],
        }
        verify["routing"] = {**verify["routing"], "attempt_exists": True}
        matrix.append(("implementation", verify, "impl_verify"))

        follow_findings = facts()
        follow_findings["routing"] = {
            **follow_findings["routing"],
            "verification_findings": True,
            "full_findings_opt_in": True,
        }
        matrix.append(("verification", follow_findings, "follow_findings"))

        matrix.append(("single-source guide", facts(), "impl_guide"))

        start = facts()
        start["evidence"] = {**start["evidence"], "source": []}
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
                    DIGEST_A,
                    "run_terminal_source",
                    "terminal-source",
                ),
                reference(
                    "art_terminal_second",
                    DIGEST_B,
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
                self.assertEqual(expected, result["primary"]["branch"])
                self.assertTrue(result["primary"]["why"])
                self.assertTrue(result["proactive"]["why"])
                self.assertTrue(result["proactive"]["not_before"])

    def test_every_stale_recovery_is_explicit_and_never_automatic(self) -> None:
        expected = {
            "request_stale": "refresh_request",
            "code_moved": "confirm_manual_hotfix",
            "carried_forward": "rebuild_carried_forward",
            "parallel": "reconcile",
        }
        for state, branch in expected.items():
            raw = facts()
            raw["terminal"] = {"outcome": "done", "state": state}
            with self.subTest(state=state):
                result = self.route(raw)
                self.assertEqual(branch, result["primary"]["branch"])
                self.assertEqual(ROUTER.REFRESH_QUESTION, result["refresh"]["question"])
                self.assertIn("nie", result["primary"]["precondition"])

        for state in (
            "changed_source",
            "missing_prerequisite",
            "invalid",
            "unavailable",
        ):
            raw = facts()
            raw["terminal"] = {
                "outcome": "partial",
                "state": state,
                "blocker": "exact prerequisite",
            }
            with self.subTest(state=state):
                result = self.route(raw)
                self.assertEqual("fresh_source_or_unblock", result["primary"]["branch"])
                self.assertNotIn("refresh", result)

    def test_goal_mode_keeps_generated_condition_and_defers_assurance(self) -> None:
        raw = facts()
        raw["invocation"] = {
            **raw["invocation"],
            "mode": "goal",
            "goal_condition": "/goal continue only until a verified terminal boundary",
        }
        result = ROUTER.prepare_terminal_continuation(raw)
        self.assertEqual("goal_condition", result["routing"]["primary"]["branch"])
        self.assertEqual(
            "/goal continue only until a verified terminal boundary",
            result["routing"]["primary"]["command"],
        )
        self.assertEqual(
            "deferred_after_goal", result["routing"]["proactive"]["branch"]
        )

    def test_prepare_is_deterministic_and_changed_boundary_gets_new_identity(
        self,
    ) -> None:
        first = ROUTER.prepare_terminal_continuation(facts())
        second = ROUTER.prepare_terminal_continuation(copy.deepcopy(facts()))
        self.assertEqual(first["continuation_id"], second["continuation_id"])
        self.assertEqual(first["handoff"], second["handoff"])
        self.assertEqual(first["record"], second["record"])
        self.assertEqual("20260730-101500Z", first["filename_stamp"])
        changed = facts()
        changed["boundary"] = {**changed["boundary"], "release": "pushed"}
        self.assertNotEqual(
            first["continuation_id"],
            ROUTER.prepare_terminal_continuation(changed)["continuation_id"],
        )

    def test_handoff_is_polish_portable_and_preserves_exact_tokens(self) -> None:
        raw = facts()
        raw["terminal"] = {
            "outcome": "blocked",
            "state": "current",
            "blocker": "literal $(do-not-run) text",
        }
        handoff = ROUTER.prepare_terminal_continuation(raw)["handoff"]
        self.assertIn("Kontynuuj wyłącznie", handoff)
        self.assertIn("literal $(do-not-run) text", handoff)
        self.assertIn("`case_" + "1" * 24 + "`", handoff)
        self.assertIn("Nie używaj `latest`, `HEAD`", handoff)
        self.assertIn("nie otwieraj ani nie zamykaj cases ręcznie", handoff)
        self.assertIn("ani `artifact://`", handoff)

    def test_rejects_untrusted_or_unbounded_input(self) -> None:
        mutations: list[tuple[str, object]] = [
            ("unknown payload", {**facts(), "execute": "/start-impl"}),
            (
                "manual closure",
                {
                    **facts(),
                    "boundary": {**facts()["boundary"], "manual_closure": True},
                },
            ),
            (
                "latest",
                {
                    **facts(),
                    "evidence": {
                        **facts()["evidence"],
                        "source": [
                            {
                                **facts()["evidence"]["source"][0],
                                "document_ref": "repo:github.com/mkoslacz/claude-skills@latest:docs/a.md",
                            }
                        ],
                    },
                },
            ),
            (
                "absolute path",
                {
                    **facts(),
                    "context": {
                        **facts()["context"],
                        "repository": "/Users/mkoslacz/Workspaces/claude/claude-skills",
                    },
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
                    "context": {
                        **facts()["context"],
                        "project": "x" * (ROUTER.MAX_TEXT_BYTES + 1),
                    },
                },
            ),
        ]
        for label, raw in mutations:
            with (
                self.subTest(label=label),
                self.assertRaises(ROUTER.TerminalContinuationError),
            ):
                ROUTER.prepare_terminal_continuation(raw)

    def test_router_has_no_filesystem_or_process_side_effect(self) -> None:
        before: set[str]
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


if __name__ == "__main__":
    unittest.main()
