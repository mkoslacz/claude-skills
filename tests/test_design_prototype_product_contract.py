"""Executable contract for IMPL-06's canonical product-contract boundary."""

from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

from tests.node_runtime import resolve_supported_node


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "design-prototype" / "tools"
VALIDATOR = TOOLS / "product-contract.js"
FIXTURE = (
    TOOLS
    / "test"
    / "product-contract"
    / "fixtures"
    / "api-backed-v1"
    / "product-contract.json"
)
BEHAVIOR_TEST = TOOLS / "test" / "behavior" / "action-behavior.test.js"


class DesignPrototypeProductContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # IMPL-10 (CR-07): every Node shell-out in this module resolves through the shared,
        # skip-off-major helper instead of an ambient bare `node` — see `tests/node_runtime.py`.
        cls.node = resolve_supported_node()

    def run_validator(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [self.node, str(VALIDATOR), *arguments],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_api_backed_fixture_passes_the_public_cli(self) -> None:
        result = self.run_validator("validate", str(FIXTURE))
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertRegex(
            result.stdout, r"valid PC-ACME-BOOKING@1\.0\.0 sha256:[a-f0-9]{64}"
        )

    def test_normalisation_is_a_lossless_stable_round_trip(self) -> None:
        first = self.run_validator("normalise", str(FIXTURE))
        second = self.run_validator("normalise", str(FIXTURE))
        self.assertEqual(0, first.returncode, first.stderr)
        self.assertEqual(first.stdout, second.stdout)
        source = json.loads(FIXTURE.read_text(encoding="utf-8"))
        normalised = json.loads(first.stdout)
        self.assertEqual(source["contractId"], normalised["contractId"])
        self.assertEqual(
            source["relationships"][0]["cardinality"],
            normalised["relationships"][0]["cardinality"],
        )
        self.assertEqual(
            source["endpoints"][0]["request"]["example"],
            normalised["endpoints"][0]["request"]["example"],
        )

    def test_node_mutation_suite_is_green(self) -> None:
        result = subprocess.run(
            [self.node, "--test", "test/product-contract/product-contract.test.js"],
            cwd=TOOLS,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("fail 0", result.stdout)

    def test_browser_action_behavior_suite_is_green(self) -> None:
        result = subprocess.run(
            [self.node, "--test", "test/behavior/action-behavior.test.js"],
            cwd=TOOLS,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("fail 0", result.stdout)

    def test_behavior_suite_consumes_the_canonical_api_and_real_effect_contract(
        self,
    ) -> None:
        raw = BEHAVIOR_TEST.read_text(encoding="utf-8")
        for fragment in (
            "assertVisibleActionEquality",
            "validateContract",
            "visibleActionInventory",
            "canonicalBinding",
            "generatedPayload",
            "projectionDigest",
            "ACTION_CANONICAL_PROJECTION_STALE",
            "ACTION_ID_MISSING",
            "ACTION_BINDING_REQUIRED",
            "ACTION_TOAST_ONLY",
            "ACTION_NO_OP",
            "ACTION_STALE_OUTPUT",
            "state mutation changes the canonical state object and persists the result",
            "navigation and generated downloads use real browser seams",
            "validated workflow renders a validation failure",
            "rendered results execute through every relevant product and demo-state variant",
            "persistence, download and validation failures execute against real DOM and URL variants",
            "static audit scans every visible interactive control",
            "canonical generated binding rejects raw, minimal and stale caller clones",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, raw)


if __name__ == "__main__":
    unittest.main()
