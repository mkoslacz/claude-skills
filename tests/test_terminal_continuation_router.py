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

    def test_focused_validators_keep_section_diagnostics_and_composed_contract(
        self,
    ) -> None:
        raw = facts()
        evidence = ROUTER._validate_evidence(raw["evidence"], "current")
        boundary = ROUTER._validate_boundary(raw["boundary"])

        checks = (
            (
                "root",
                lambda: ROUTER._validate_root(raw),
                lambda: ROUTER._validate_root({**raw, "unexpected": True}),
                "UNKNOWN_FIELD",
            ),
            (
                "invocation",
                lambda: ROUTER._validate_invocation(raw["invocation"]),
                lambda: ROUTER._validate_invocation(
                    {**raw["invocation"], "mode": "unknown"}
                ),
                "INVALID_STATE",
            ),
            (
                "terminal",
                lambda: ROUTER._validate_terminal(raw["terminal"]),
                lambda: ROUTER._validate_terminal(
                    {"outcome": "blocked", "state": "current"}
                ),
                "BLOCKER_REQUIRED",
            ),
            (
                "context",
                lambda: ROUTER._validate_context(raw["context"]),
                lambda: ROUTER._validate_context(
                    {**raw["context"], "repository": "not-a-repository"}
                ),
                "INVALID_REPOSITORY_KEY",
            ),
            (
                "evidence",
                lambda: ROUTER._validate_evidence(raw["evidence"], "current"),
                lambda: ROUTER._validate_evidence(
                    {**raw["evidence"], "source": "not-a-list"}, "current"
                ),
                "INVALID_LIST",
            ),
            (
                "refresh",
                lambda: ROUTER._validate_refresh(None, "current", evidence),
                lambda: ROUTER._validate_refresh(None, "code_moved", evidence),
                "REFRESH_PROOF_REQUIRED",
            ),
            (
                "boundary",
                lambda: ROUTER._validate_boundary(raw["boundary"]),
                lambda: ROUTER._validate_boundary(
                    {**raw["boundary"], "work": "in_progress"}
                ),
                "ATTEMPT_IDS_REQUIRED",
            ),
            (
                "routing",
                lambda: ROUTER._validate_routing(
                    raw["routing"],
                    source=evidence["source"],
                    guide=evidence.get("guide"),
                    findings=evidence.get("findings"),
                    boundary=boundary,
                ),
                lambda: ROUTER._validate_routing(
                    {**raw["routing"], "source_count": 0},
                    source=evidence["source"],
                    guide=evidence.get("guide"),
                    findings=evidence.get("findings"),
                    boundary=boundary,
                ),
                "SOURCE_COUNT_MISMATCH",
            ),
        )

        for section, valid, invalid, expected_code in checks:
            with self.subTest(section=section):
                valid_result = valid()
                self.assertIn(type(valid_result), {dict, type(None)})
                with self.assertRaises(ROUTER.TerminalContinuationError) as raised:
                    invalid()
                self.assertEqual(expected_code, raised.exception.code)

        self.assertEqual(raw, ROUTER.validate_terminal_facts(copy.deepcopy(raw)))

    def test_validated_router_keeps_the_public_route_and_no_write_boundary(
        self,
    ) -> None:
        raw = facts()
        validated = ROUTER.validate_terminal_facts(copy.deepcopy(raw))
        self.assertEqual(self.route(raw), ROUTER._route_validated_terminal(validated))

        with mock.patch("builtins.open", side_effect=AssertionError("no file access")):
            prepared = ROUTER._route_validated_terminal(validated)
        self.assertEqual("impl_guide", prepared["primary"]["branch"])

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
                diagnostics = json.dumps(
                    {
                        "matrix_row": label,
                        "facts": raw,
                        "primary": result["primary"],
                        "proactive": result["proactive"],
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                )
                self.assertEqual(expected, result["primary"]["branch"], diagnostics)
                self.assertTrue(result["primary"]["why"], diagnostics)
                self.assertTrue(result["proactive"]["why"], diagnostics)
                self.assertTrue(result["proactive"]["not_before"], diagnostics)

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

    def test_all_primary_route_outcomes_keep_their_ordered_handler(self) -> None:
        matrix: list[tuple[str, dict[str, object], str]] = []

        blocked = facts()
        blocked["terminal"] = {
            "outcome": "blocked",
            "state": "current",
            "blocker": "named blocker",
        }
        matrix.append(("blocked", blocked, "unblock"))
        for state, expected in (
            ("request_stale", "refresh_request"),
            ("code_moved", "confirm_manual_hotfix"),
            ("carried_forward", "rebuild_carried_forward"),
            ("parallel", "reconcile"),
            ("changed_source", "fresh_source_or_unblock"),
            ("missing_prerequisite", "fresh_source_or_unblock"),
        ):
            matrix.append((state, with_refresh_proof(facts(), state), expected))
        for state in ("invalid", "unavailable"):
            raw = facts()
            raw["terminal"] = {
                "outcome": "partial",
                "state": state,
                "blocker": "named blocker",
            }
            matrix.append((state, raw, "fresh_source_or_unblock"))

        graph_lint = facts()
        graph_lint["evidence"] = {
            **graph_lint["evidence"],
            "graph": {**graph_lint["evidence"]["graph"], "lint": "partial"},
        }
        matrix.append(("graph lint", graph_lint, "repair_graph_lint"))

        goal = facts()
        goal["invocation"] = {
            **goal["invocation"],
            "mode": "goal",
            "goal_condition": "/goal Sprawdź warunek.",
        }
        matrix.append(("goal", goal, "goal_condition"))

        verify = facts()
        verify["boundary"] = {
            "work": "implemented",
            "integration": "integrated",
            "evidence": "unverified",
            "release": "not_merged",
            "attempt_ids": ["attempt_terminal_routes"],
            "selected_cases": [],
            "outstanding_cases": [],
            "new_cases": [],
        }
        verify["routing"] = {**verify["routing"], "attempt_exists": True}
        matrix.append(("verify", verify, "impl_verify"))

        followed = facts()
        followed["evidence"] = {
            **followed["evidence"],
            "findings": reference(
                "art_terminal_findings",
                CONTENT_B,
                "run_terminal_findings",
                "terminal-findings",
            ),
        }
        followed["routing"] = {
            **followed["routing"],
            "verification_findings": True,
            "full_findings_opt_in": True,
        }
        matrix.append(("follow findings", followed, "follow_findings"))
        matrix.append(("actionable source", facts(), "impl_guide"))

        guide = facts()
        guide["evidence"] = {
            **guide["evidence"],
            "source": [],
            "guide": reference(
                "art_terminal_guide",
                CONTENT_A,
                "run_terminal_guide",
                "terminal-guide",
            ),
        }
        guide["routing"] = {
            **guide["routing"],
            "source_count": 0,
            "source_actionable": False,
            "guide_ready": True,
        }
        matrix.append(("guide", guide, "start_impl"))

        multiple_sources = facts()
        multiple_sources["evidence"] = {
            **multiple_sources["evidence"],
            "source": [
                multiple_sources["evidence"]["source"][0],
                reference(
                    "art_terminal_second",
                    CONTENT_B,
                    "run_terminal_second",
                    "terminal-second",
                ),
            ],
        }
        multiple_sources["routing"] = {
            **multiple_sources["routing"],
            "source_count": 2,
            "source_actionable": False,
        }
        matrix.append(("multiple sources", multiple_sources, "coverage_index"))

        graphless = facts()
        graphless["terminal"] = {"outcome": "partial", "state": "graphless"}
        graphless["evidence"] = {"source": [], "output": []}
        graphless["routing"] = {
            **graphless["routing"],
            "source_count": 0,
            "source_actionable": False,
        }
        matrix.append(("graphless", graphless, "scoped_review"))

        next_cycle = facts()
        next_cycle["evidence"] = {**next_cycle["evidence"], "source": []}
        next_cycle["boundary"] = {
            "work": "verified",
            "integration": "integrated",
            "evidence": "verified",
            "release": "not_merged",
            "attempt_ids": ["attempt_terminal_routes"],
            "selected_cases": [],
            "outstanding_cases": [],
            "new_cases": [],
        }
        next_cycle["routing"] = {
            **next_cycle["routing"],
            "source_count": 0,
            "source_actionable": False,
        }
        matrix.append(("next cycle", next_cycle, "next_cycle"))

        open_scope = facts()
        open_scope["evidence"] = {**open_scope["evidence"], "source": []}
        open_scope["routing"] = {
            **open_scope["routing"],
            "source_count": 0,
            "source_actionable": False,
        }
        matrix.append(("open scope", open_scope, "preserve_open_scope"))

        for label, raw, expected in matrix:
            with self.subTest(route=label):
                self.assertEqual(expected, self.route(raw)["primary"]["branch"])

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
        self.assertIn("nie otwieraj ani nie zamykaj przypadków ręcznie", handoff)
        self.assertIn("ani `artifact://`", handoff)
        for hybrid in ("graphu", "sealed artifacts", "bounded payload", "attempcie"):
            with self.subTest(hybrid=hybrid):
                self.assertNotIn(hybrid, handoff)

    def test_guide_handoff_has_an_exact_natural_polish_snapshot(self) -> None:
        raw = facts()
        raw["evidence"] = {
            **raw["evidence"],
            "source": [],
            "guide": reference(
                "art_terminal_guide",
                CONTENT_A,
                "run_terminal_guide",
                "terminal-guide",
            ),
        }
        raw["routing"] = {
            **raw["routing"],
            "source_count": 0,
            "source_actionable": False,
            "guide_ready": True,
        }
        ref_set_snapshot = (
            "`repo_claude_skills/toolkit: "
            f"head={HEAD_A}; tree=tree:{HEAD_A}; content={CONTENT_A}`"
        )
        output_snapshot = (
            "- Wynik: `art_terminal_output` "
            f"`{CONTENT_B}` `run_terminal_output` "
            f"`repo:github.com/mkoslacz/claude-skills@{HEAD_A}:"
            "docs/impl-guides/terminal-output.md`; ref set: "
            f"{ref_set_snapshot}"
        )
        guide_snapshot = (
            "- Plan: `art_terminal_guide` "
            f"`{CONTENT_A}` `run_terminal_guide` "
            f"`repo:github.com/mkoslacz/claude-skills@{HEAD_A}:"
            "docs/impl-guides/terminal-guide.md`; ref set: "
            f"{ref_set_snapshot}"
        )
        expected = "\n".join(
            (
                "Kontynuuj wyłącznie na podstawie poniższych faktów terminalnych.",
                '- Projekt: "claude skills"; repozytorium: `github.com/mkoslacz/claude-skills`',
                "- Wynik: `done`; stan: `current`",
                "- Źródło: brak",
                output_snapshot,
                guide_snapshot,
                "- Czoło grafu: `evt_terminal_frontier`",
                "- Kontrola grafu: `complete`",
                "- Zestaw odniesień: " + ref_set_snapshot,
                '- Kontrole jakości: "tests: 1 passed"; "lint: complete"',
                "- Granica zakresu: praca `not_started`, integracja `not_integrated`, dowody `not_observed`, wydanie `not_merged`",
                "- Próby: brak",
                "- Wybrane przypadki: `case_111111111111111111111111`",
                "- Pozostałe przypadki: `case_222222222222222222222222`",
                "- Nowe przypadki: brak",
                "",
                "Działanie podstawowe — `start_impl`: /start-impl z dokładnym potwierdzeniem planu",
                "Dlaczego: zarejestrowany plan nie ma jeszcze próby. Warunek: najpierw aktualne rozstrzygnięcie i kontrola.",
                "Rekomendacja proaktywna — `no_extra_action`: brak dowodu, że kolejny przegląd lub spis jest teraz potrzebny. Nie wcześniej niż: pojawi się konkretny zakres, ruch kodu albo potrzeba spisu.",
                "",
                "Najpierw uruchom wymaganą aktualną kontrolę faktów albo nazwaną kontrolę wstępną. Nie używaj `latest`, `HEAD`, ścieżki jako tożsamości ani `artifact://`.",
                "Nie zmieniaj zapieczętowanych artefaktów, nie otwieraj ani nie zamykaj przypadków ręcznie, nie łącz wielu źródeł w jeden zwykły plan i nie wykonuj tej rekomendacji automatycznie.",
            )
        )
        handoff = ROUTER.prepare_terminal_continuation(raw)["handoff"]
        self.assertEqual(expected, handoff)

    def test_goal_condition_handoff_has_an_exact_literal_snapshot(self) -> None:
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
        handoff = ROUTER.prepare_terminal_continuation(raw)["handoff"]
        rendered_goal = handoff[handoff.index("Działanie podstawowe") :]
        expected = "\n".join(
            (
                "Działanie podstawowe — `goal_condition`: skopiuj warunek dosłownie.",
                "Warunek /goal jako literalny blok:",
                "    /goal Kontynuuj wyłącznie po świeżym resolverze.",
                "    Nie używaj latest ani HEAD; literal $(nie-wykonuj) pozostaje tekstem.",
                "Dlaczego: tryb celu ma już wygenerowany warunek. Warunek: nie uruchamiaj automatycznie.",
                "Rekomendacja proaktywna — `deferred_after_goal`: nie wyprzedzaj mechanizmu /goal. Nie wcześniej niż: zakończ /goal i potwierdź jego granicę zakresu.",
                "",
                "Najpierw uruchom wymaganą aktualną kontrolę faktów albo nazwaną kontrolę wstępną. Nie używaj `latest`, `HEAD`, ścieżki jako tożsamości ani `artifact://`.",
                "Nie zmieniaj zapieczętowanych artefaktów, nie otwieraj ani nie zamykaj przypadków ręcznie, nie łącz wielu źródeł w jeden zwykły plan i nie wykonuj tej rekomendacji automatycznie.",
            )
        )
        self.assertEqual(expected, rendered_goal)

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

    def test_reference_selectors_keep_dynamic_branch_and_path_refusals(self) -> None:
        selectors = (
            ("latest", "DYNAMIC_REFERENCE"),
            ("HEAD", "DYNAMIC_REFERENCE"),
            ("branch:main", "INVALID_IDENTIFIER"),
            ("/absolute/path", "NON_PORTABLE_REFERENCE"),
        )
        for selector, expected_code in selectors:
            with (
                self.subTest(selector=selector),
                self.assertRaises(ROUTER.TerminalContinuationError) as raised,
            ):
                ROUTER._require_reference_identifier(
                    selector, "evidence.source.selector"
                )
            self.assertEqual(expected_code, raised.exception.code)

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

    def test_router_reads_only_skill_inventory_without_writing_or_starting_processes(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            before = {str(path) for path in directory.rglob("*")}
            with (
                mock.patch(
                    "builtins.open", side_effect=AssertionError("no file writes")
                ),
                mock.patch.object(
                    ROUTER.os, "open", side_effect=AssertionError("no file writes")
                ),
                mock.patch.object(
                    ROUTER.os,
                    "mkdir",
                    side_effect=AssertionError("no directory writes"),
                ),
            ):
                result = ROUTER.prepare_terminal_continuation(facts())
            after = {str(path) for path in directory.rglob("*")}
        self.assertEqual(before, after)
        self.assertIn("handoff", result)
        source = MODULE_PATH.read_text(encoding="utf-8")
        self.assertNotIn("subprocess", source)
        self.assertNotIn("os.system", source)
        self.assertIn("os.scandir", source)

    def test_validated_output_is_json_safe_for_a_separate_writer(self) -> None:
        prepared = ROUTER.prepare_terminal_continuation(facts())
        encoded = json.dumps(prepared, ensure_ascii=False, sort_keys=True)
        self.assertIn(prepared["continuation_id"], encoded)
        self.assertEqual(prepared["handoff"], prepared["record"]["handoff"])
        self.assertIn(prepared["handoff_digest"], encoded)
        self.assertNotIn('"shown"', encoded)

    def test_prepared_payload_validator_rederives_every_byte_and_normalizes(
        self,
    ) -> None:
        prepared = ROUTER.prepare_terminal_continuation(facts())
        validated = ROUTER.validate_prepared_terminal_continuation(
            copy.deepcopy(prepared)
        )
        self.assertEqual(prepared, validated)
        self.assertIsNot(prepared, validated)

        mutations: list[tuple[str, object]] = [
            ("altered handoff", {**prepared, "handoff": "altered"}),
            (
                "altered digest",
                {**prepared, "handoff_digest": "sha256:" + "0" * 64},
            ),
            ("altered identity", {**prepared, "continuation_id": "tc_" + "0" * 20}),
            (
                "altered terminal key",
                {**prepared, "terminal_key": "sha256:" + "0" * 64},
            ),
            ("extra field", {**prepared, "extra": True}),
            (
                "missing record",
                {key: value for key, value in prepared.items() if key != "record"},
            ),
            ("structured handoff", {**prepared, "handoff": {"not": "text"}}),
            ("null facts", {**prepared, "facts": None}),
        ]
        for label, changed in mutations:
            with (
                self.subTest(label=label),
                self.assertRaises(ROUTER.TerminalContinuationError),
            ):
                ROUTER.validate_prepared_terminal_continuation(changed)

    def test_terminal_controls_are_rejected_before_handoff_rendering(self) -> None:
        mutations: list[tuple[str, dict[str, object]]] = [
            (
                "escape",
                {
                    **facts(),
                    "context": {**facts()["context"], "project": "safe\x1b[2J"},
                },
            ),
            (
                "c0",
                {
                    **facts(),
                    "terminal": {
                        "outcome": "blocked",
                        "state": "current",
                        "blocker": "bad\x01",
                    },
                },
            ),
            (
                "delete",
                {**facts(), "context": {**facts()["context"], "project": "bad\x7f"}},
            ),
            (
                "c1",
                {**facts(), "context": {**facts()["context"], "project": "bad\x85"}},
            ),
            (
                "goal carriage return",
                {
                    **facts(),
                    "invocation": {
                        **facts()["invocation"],
                        "mode": "goal",
                        "goal_condition": "/goal first\rsecond",
                    },
                },
            ),
        ]
        for label, raw in mutations:
            with (
                self.subTest(label=label),
                self.assertRaisesRegex(
                    ROUTER.TerminalContinuationError, "CONTROL_TEXT_FORBIDDEN"
                ),
            ):
                ROUTER.prepare_terminal_continuation(raw)


if __name__ == "__main__":
    unittest.main()
