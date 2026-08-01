"""End-to-end adoption checks for the terminal handoff boundary.

The scenario matrix covers each terminal class an adopted skill can finish in.
It proves the all-skill adapter's observable invariant: the rendered handoff
is exactly what reaches the append-only pointer under one digest, local memory
writes never create or change a lineage event, and repository output cannot
claim that a host displayed the handoff.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from tests.test_terminal_continuation_router import CONTENT_B, ROUTER, facts, reference


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
WRITER = REPOSITORY_ROOT / "brain-memory" / "tools" / "record-terminal-continuation.py"
ADAPTER_REFERENCE = (
    REPOSITORY_ROOT / "references" / "start-impl-local-terminal-adapter.md"
)
TERMINAL_REFERENCE = REPOSITORY_ROOT / "references" / "terminal-continuation.md"
START_IMPL_KERNEL = REPOSITORY_ROOT / "start-impl" / "SKILL.md"
TERMINAL_MARKER = "<!-- terminal-continuation:v2 -->"
EXPECTED_SKILL_NAMES = frozenset(
    {
        "brain-memory",
        "conversion-review",
        "design-prototype",
        "extended-code-review",
        "impl-guide",
        "impl-verify",
        "kickstart",
        "latest-changes-review",
        "learn-project",
        "legal-review",
        "merge-reviews",
        "open-threads",
        "product-review",
        "redo-code-review",
        "session-wrap-up",
        "start-impl",
        "ux-review",
        "vault-review",
    }
)

EXACT_RENDER_CLI = (
    "python3 start-impl/tools/local_terminal_adapter.py render --root . --prepared "
    "/private/tmp/prepared-terminal-continuation.json --session-id local-session-1 "
    "--receipt /private/tmp/local-terminal-render-receipt.json"
)
EXACT_READY_CLI = (
    "python3 start-impl/tools/local_terminal_adapter.py run-ready --root . --manifest "
    "/private/tmp/round-manifest.json --request "
    "/private/tmp/local-ready-launch-request.json --output "
    "/private/tmp/local-ready-process-receipt.json"
)
FORBIDDEN_ADAPTER_EVIDENCE_CLAIMS = (
    "the receipt proves user-interface presentation",
    "the receipt proves external transmission",
    "the receipt proves graph mutation",
    "the receipt proves verification",
    "the receipt proves release",
    "the receipt proves deployment",
)


def normalise(text: str) -> str:
    """Compare wrapped command snippets as their public argv spellings."""

    return " ".join(text.replace("\\\n", " ").split())


def terminal_reference_contract_version(text: str) -> int:
    """Read the one documented contract literal from Accepted facts."""

    accepted_facts = text.partition("## Accepted facts\n")[2].partition(
        "## Route matrix\n"
    )[0]
    match = re.search(r"(?m)^contract: (\d+)$", accepted_facts)
    if match is None:
        raise AssertionError("terminal reference omits Accepted facts contract")
    return int(match.group(1))


def assert_local_adapter_reference_contract(text: str) -> None:
    """Reject stale mode spelling and any receipt-evidence promotion."""

    rendered = normalise(text)
    for command in (EXACT_RENDER_CLI, EXACT_READY_CLI):
        if command not in rendered:
            raise AssertionError(f"local terminal adapter CLI is stale: {command}")
    for literal in (
        '"schema": "start-impl/local-terminal-render-receipt/v1"',
        "`start-impl/local-ready-launch-request/v1`",
        "`start-impl/local-ready-process-receipt/v1`",
        "complete result of `prepare_terminal_continuation`",
        "does not read, transform, validate, or wrap",
        "all child starts before any wait",
        "They have different schemas and are never",
    ):
        if literal not in rendered:
            raise AssertionError(f"local terminal adapter contract omits {literal}")
    lowered = text.lower()
    for claim in FORBIDDEN_ADAPTER_EVIDENCE_CLAIMS:
        if claim in lowered:
            raise AssertionError(f"adapter receipt is promoted into evidence: {claim}")


class TerminalContinuationAdoptionEndToEndTests(unittest.TestCase):
    """The terminal record preserves one bound handoff without display authority."""

    def environment(self, home: Path) -> dict[str, str]:
        environment = os.environ.copy()
        environment.pop("XDG_CONFIG_HOME", None)
        environment["HOME"] = str(home)
        environment["PYTHONPYCACHEPREFIX"] = (
            "/private/tmp/claude-skills-terminal-continuation-pycache"
        )
        return environment

    def assert_terminal_reference_contract_version(self, text: str) -> None:
        self.assertEqual(
            ROUTER.CONTRACT_VERSION,
            terminal_reference_contract_version(text),
        )

    def test_accepted_facts_contract_is_pinned_to_router_version(self) -> None:
        text = TERMINAL_REFERENCE.read_text(encoding="utf-8")
        self.assert_terminal_reference_contract_version(text)

        mutated = text.replace(
            f"contract: {ROUTER.CONTRACT_VERSION}",
            f"contract: {ROUTER.CONTRACT_VERSION - 1}",
            1,
        )
        with self.assertRaises(AssertionError):
            self.assert_terminal_reference_contract_version(mutated)

    def test_every_discovered_skill_name_is_an_accepted_closed_identity(self) -> None:
        skills = ROUTER.discover_skill_names(REPOSITORY_ROOT)
        self.assertEqual(EXPECTED_SKILL_NAMES, skills)
        for index, skill in enumerate(sorted(skills)):
            with self.subTest(skill=skill):
                invocation = {
                    **facts()["invocation"],
                    "skill": skill,
                    "invocation_key": (
                        "latest-changes-review-20260801-adoption"
                        if skill == "latest-changes-review"
                        else f"terminal-adoption-skill-{index}"
                    ),
                }
                validated = ROUTER._validate_invocation(invocation)
                self.assertEqual(skill, validated["skill"])

        for unknown in ("latest", "HEAD", "not-a-discovered-skill"):
            with (
                self.subTest(unknown=unknown),
                self.assertRaisesRegex(
                    ROUTER.TerminalContinuationError,
                    r"^UNKNOWN_SKILL: invocation\.skill$",
                ),
            ):
                ROUTER._validate_invocation({**facts()["invocation"], "skill": unknown})

    def test_fixture_skill_discovery_rejects_empty_and_partial_sets(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            empty = ROUTER.discover_skill_names(root)
            self.assertEqual(frozenset(), empty)
            with self.assertRaisesRegex(
                ROUTER.TerminalContinuationError,
                r"^SKILL_INVENTORY_EMPTY: invocation\.skill$",
            ):
                ROUTER._validate_invocation(
                    facts()["invocation"], skill_inventory=empty
                )

            partial_dir = root / "impl-guide"
            partial_dir.mkdir()
            (partial_dir / "SKILL.md").write_text("# fixture\n", encoding="utf-8")
            partial = ROUTER.discover_skill_names(root)
            self.assertEqual(frozenset({"impl-guide"}), partial)
            with self.assertRaises(AssertionError):
                self.assertEqual(EXPECTED_SKILL_NAMES, partial)
            with self.assertRaisesRegex(
                ROUTER.TerminalContinuationError,
                r"^UNKNOWN_SKILL: invocation\.skill$",
            ):
                ROUTER._validate_invocation(
                    {
                        **facts()["invocation"],
                        "skill": "latest-changes-review",
                    },
                    skill_inventory=partial,
                )

    def test_fixture_skill_discovery_admits_new_and_symlinked_skills(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            future = root / "future-latest-skill"
            future.mkdir()
            (future / "SKILL.md").write_text("# fixture\n", encoding="utf-8")
            (root / "ordinary-directory").mkdir()

            target = root / "symlink-target"
            target.mkdir()
            (target / "SKILL.md").write_text("# fixture\n", encoding="utf-8")
            linked = root / "linked-skill"
            linked.symlink_to(target, target_is_directory=True)

            discovered = ROUTER.discover_skill_names(root)
            self.assertEqual(
                frozenset({"future-latest-skill", "linked-skill", "symlink-target"}),
                discovered,
            )
            with self.assertRaises(AssertionError):
                self.assertEqual(EXPECTED_SKILL_NAMES, discovered)
            validated = ROUTER._validate_invocation(
                {
                    **facts()["invocation"],
                    "skill": "future-latest-skill",
                    "invocation_key": "future-latest-skill-20260801-fixture",
                },
                skill_inventory=discovered,
            )
            self.assertEqual("future-latest-skill", validated["skill"])

    def test_latest_changes_review_key_reaches_the_append_only_writer(self) -> None:
        raw = facts()
        raw["invocation"] = {
            **raw["invocation"],
            "skill": "latest-changes-review",
            "invocation_key": "latest-changes-review-20260801-residual",
        }
        prepared = ROUTER.prepare_terminal_continuation(raw)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.configure_local_vault(root)
            request = root / "prepared.json"
            request.write_text(json.dumps(prepared), encoding="utf-8")
            completed = subprocess.run(
                [str(WRITER), "--request", str(request)],
                cwd=REPOSITORY_ROOT,
                env=self.environment(home),
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
            self.assertEqual(
                0, completed.returncode, completed.stdout + completed.stderr
            )
            result = json.loads(completed.stdout)
            self.assertIn("-latest-changes-review-", result["portable_reference"])
            self.assertEqual(
                prepared["handoff_digest"], result["handoff_digest"], result
            )
            self.assertEqual(
                1, len(list((vault / "AI" / "Continuations").glob("*tc_*.md")))
            )

    def configure_local_vault(self, root: Path) -> tuple[Path, Path]:
        vault = (root / "vault").resolve()
        ai = vault / "AI"
        ai.mkdir(parents=True)
        (ai / "__manifest.md").write_text("# local fixture\n", encoding="utf-8")
        home = root / "home"
        config = home / ".config" / "brain-memory" / "config.json"
        config.parent.mkdir(parents=True)
        config.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "vault_root": str(vault),
                    "installed_agents": ["codex", "claude"],
                    "mcp_configured": False,
                }
            ),
            encoding="utf-8",
        )
        return vault, home

    def scenario_facts(self) -> list[tuple[str, dict[str, object], str]]:
        """Return one bounded payload for every top-level terminal class."""

        report = facts()
        report["invocation"] = {
            **report["invocation"],
            "skill": "extended-code-review",
            "mode": "review",
            "invocation_key": "terminal-adoption-report",
        }

        plan = facts()
        plan["invocation"] = {
            **plan["invocation"],
            "skill": "impl-guide",
            "invocation_key": "terminal-adoption-plan",
        }
        plan["evidence"] = {
            **plan["evidence"],
            "source": [],
            "guide": reference(
                "art_terminal_adoption_guide",
                CONTENT_B,
                "run_terminal_adoption_guide",
                "terminal-adoption-guide",
            ),
        }
        plan["routing"] = {
            **plan["routing"],
            "source_count": 0,
            "source_actionable": False,
            "guide_ready": True,
        }

        implementation = facts()
        implementation["invocation"] = {
            **implementation["invocation"],
            "skill": "start-impl",
            "mode": "implementation",
            "invocation_key": "terminal-adoption-implementation",
        }
        implementation["boundary"] = {
            "work": "implemented",
            "integration": "integrated",
            "evidence": "unverified",
            "release": "not_merged",
            "attempt_ids": ["attempt_terminal_adoption"],
            "selected_cases": ["case_" + "1" * 24],
            "outstanding_cases": [],
            "new_cases": [],
        }
        implementation["routing"] = {
            **implementation["routing"],
            "attempt_exists": True,
        }

        verification = facts()
        verification["invocation"] = {
            **verification["invocation"],
            "skill": "impl-verify",
            "mode": "verify",
            "invocation_key": "terminal-adoption-verification",
        }
        verification["evidence"] = {
            **verification["evidence"],
            "findings": reference(
                "art_terminal_adoption_findings",
                CONTENT_B,
                "run_terminal_adoption_findings",
                "terminal-adoption-findings",
            ),
        }
        verification["routing"] = {
            **verification["routing"],
            "verification_findings": True,
            "full_findings_opt_in": True,
        }

        review = facts()
        review["invocation"] = {
            **review["invocation"],
            "skill": "redo-code-review",
            "mode": "review",
            "invocation_key": "terminal-adoption-review",
        }
        review["evidence"] = {**review["evidence"], "source": []}
        review["routing"] = {
            **review["routing"],
            "source_count": 0,
            "source_actionable": False,
            "partial_root": True,
            "review_signal": "scoped",
        }

        no_graph = facts()
        no_graph["invocation"] = {
            **no_graph["invocation"],
            "skill": "kickstart",
            "mode": "chat",
            "invocation_key": "terminal-adoption-no-graph",
        }
        no_graph["terminal"] = {"outcome": "done", "state": "graphless"}
        no_graph["evidence"] = {"source": [], "output": []}
        no_graph["routing"] = {
            **no_graph["routing"],
            "source_count": 0,
            "source_actionable": False,
        }

        blocked = facts()
        blocked["invocation"] = {
            **blocked["invocation"],
            "skill": "open-threads",
            "mode": "sweep",
            "invocation_key": "terminal-adoption-blocked",
        }
        blocked["terminal"] = {
            "outcome": "blocked",
            "state": "current",
            "blocker": "missing immutable receipt",
        }

        return [
            ("report", report, "impl_guide"),
            ("plan", plan, "start_impl"),
            ("implementation", implementation, "impl_verify"),
            ("verification", verification, "follow_findings"),
            ("review", review, "scoped_review"),
            ("no_graph", no_graph, "scoped_review"),
            ("blocked", blocked, "unblock"),
        ]

    def test_every_terminal_class_preserves_handoff_without_graph_authority(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.configure_local_vault(root)
            project = root / "project"
            events = project / ".review-lineage" / "v4" / "events"
            events.mkdir(parents=True)
            prior_event = events / "evt_prior.json"
            prior_event.write_text('{"event_id":"evt_prior"}\n', encoding="utf-8")
            graph_before = {
                path.relative_to(project): path.read_bytes()
                for path in events.glob("*.json")
            }

            for label, raw, expected_branch in self.scenario_facts():
                with self.subTest(terminal_class=label):
                    prepared = ROUTER.prepare_terminal_continuation(deepcopy(raw))
                    self.assertEqual(
                        expected_branch, prepared["routing"]["primary"]["branch"]
                    )
                    self.assertEqual("unobserved", prepared["handoff_delivery"])
                    request = root / f"prepared-{label}.json"
                    request.write_text(json.dumps(prepared), encoding="utf-8")
                    completed = subprocess.run(
                        [str(WRITER), "--request", str(request)],
                        cwd=project,
                        env=self.environment(home),
                        capture_output=True,
                        text=True,
                        check=False,
                        timeout=30,
                    )

                    self.assertEqual(
                        0, completed.returncode, completed.stdout + completed.stderr
                    )
                    self.assertEqual("", completed.stderr)
                    self.assertEqual(1, len(completed.stdout.splitlines()))
                    result = json.loads(completed.stdout)
                    self.assertEqual(True, result["written"])
                    self.assertEqual(True, result["created"])
                    self.assertEqual("available", result["memory_write"])
                    self.assertEqual("host_required", result["handoff_delivery"])
                    self.assertNotEqual("shown", result["handoff_delivery"])
                    self.assertEqual(
                        prepared["handoff_digest"], result["handoff_digest"]
                    )
                    self.assertNotIn('"shown"', completed.stdout)
                    self.assertEqual(
                        prepared["continuation_id"], result["continuation_id"]
                    )
                    self.assertEqual(prepared["handoff"], result["handoff"])
                    self.assertIn(
                        "nie wykonuj tej rekomendacji automatycznie", result["handoff"]
                    )

                    portable = str(result["portable_reference"])
                    record = (
                        vault
                        / "AI"
                        / "Continuations"
                        / portable.removeprefix("vault:AI/Continuations/")
                    )
                    self.assertTrue(record.is_file())
                    record_text = record.read_text(encoding="utf-8")
                    persisted_handoff = record_text.split(
                        "## Handoff następnej sesji\n\n", 1
                    )[1].split("\n\n## Routing pamięci\n", 1)[0]
                    self.assertEqual(prepared["handoff"], persisted_handoff)
                    self.assertIn(
                        f"handoff_digest: {prepared['handoff_digest']}", record_text
                    )
                    self.assertEqual(
                        prepared["handoff_digest"],
                        "sha256:"
                        + hashlib.sha256(persisted_handoff.encode("utf-8")).hexdigest(),
                    )
                    self.assertIn("handoff_delivery: host_required", record_text)
                    self.assertNotIn("handoff_delivery: shown", record_text)

            continuations = vault / "AI" / "Continuations"
            self.assertEqual(7, len(list(continuations.glob("*tc_*.md"))))
            self.assertFalse((vault / "AI" / "Sessions").exists())

            graph_after = {
                path.relative_to(project): path.read_bytes()
                for path in events.glob("*.json")
            }
            self.assertEqual(graph_before, graph_after)


class LocalTerminalAdapterAdoptionTests(unittest.TestCase):
    """All terminal-marked skills reach one local adapter reference."""

    def test_reference_pins_both_modes_schemas_and_evidence_boundary(self) -> None:
        reference = ADAPTER_REFERENCE.read_text(encoding="utf-8")
        assert_local_adapter_reference_contract(reference)

        with self.assertRaisesRegex(AssertionError, "CLI is stale"):
            assert_local_adapter_reference_contract(
                reference.replace("--manifest", "--stale", 1)
            )
        with self.assertRaisesRegex(AssertionError, "promoted into evidence"):
            assert_local_adapter_reference_contract(
                reference.replace(
                    "Neither receipt establishes user-interface\n"
                    "presentation, external transmission, graph mutation, implementation quality,\n"
                    "verification, release, or deployment.",
                    "The receipt proves user-interface presentation.",
                    1,
                )
            )

    def test_terminal_marker_resolves_the_single_shared_local_procedure(self) -> None:
        terminal_reference = TERMINAL_REFERENCE.read_text(encoding="utf-8")
        kernel = START_IMPL_KERNEL.read_text(encoding="utf-8")
        self.assertIn(
            "[\u0060start-impl-local-terminal-adapter.md\u0060]"
            "(start-impl-local-terminal-adapter.md)",
            terminal_reference,
        )
        self.assertIn("references/start-impl-local-terminal-adapter.md", kernel)
        self.assertNotIn("local_terminal_adapter.py render", kernel)
        self.assertNotIn("local_terminal_adapter.py run-ready", kernel)

        skills = sorted(REPOSITORY_ROOT.glob("*/SKILL.md"))
        self.assertTrue(skills)
        for skill in skills:
            text = skill.read_text(encoding="utf-8")
            with self.subTest(skill=skill.parent.name):
                self.assertEqual(1, text.count(TERMINAL_MARKER))
                self.assertNotIn("local_terminal_adapter.py render", text)
                self.assertNotIn("local_terminal_adapter.py run-ready", text)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
