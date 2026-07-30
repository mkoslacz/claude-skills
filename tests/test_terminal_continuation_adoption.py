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
import subprocess
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from tests.test_terminal_continuation_router import CONTENT_B, ROUTER, facts, reference


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
WRITER = REPOSITORY_ROOT / "brain-memory" / "tools" / "record-terminal-continuation.py"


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


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
