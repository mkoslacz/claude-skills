"""Structural implementation-spec pins for the versioned product contract."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "design-prototype" / "tools"
SCHEMA = TOOLS / "product-contract.schema.json"
MANIFEST = TOOLS / "prototype.example.json"
PACKAGE_BUILDER = TOOLS / "build-implementation-package.js"
PACKAGE_VALIDATOR = TOOLS / "validate-implementation-package.js"
FIXTURE = (
    TOOLS
    / "test"
    / "product-contract"
    / "fixtures"
    / "api-backed-v1"
    / "product-contract.json"
)


class DesignPrototypeImplementationSpecContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_schema_is_versioned_and_declares_every_stable_record_family(self) -> None:
        expected = {
            "sources",
            "implementationTargets",
            "roles",
            "features",
            "screens",
            "states",
            "entities",
            "fields",
            "relationships",
            "businessRules",
            "actions",
            "endpoints",
            "integrations",
            "acceptanceCriteria",
            "useCases",
            "events",
            "jobs",
        }
        self.assertEqual("1.0.0", self.schema["properties"]["schemaVersion"]["const"])
        self.assertTrue(expected.issubset(self.schema["properties"]))
        self.assertTrue(expected.issubset(self.schema["required"]))
        self.assertFalse(self.schema["additionalProperties"])

    def test_fixture_carries_data_api_and_full_action_trace_semantics(self) -> None:
        action = self.fixture["actions"][0]
        endpoint = self.fixture["endpoints"][0]
        self.assertEqual("endpoint", action["transport"]["kind"])
        self.assertEqual(endpoint["id"], action["transport"]["endpointId"])
        self.assertTrue(action["dataEffects"][0]["fieldIds"])
        self.assertTrue(action["acceptanceIds"])
        self.assertTrue(action["useCaseStepRefs"])
        self.assertEqual("key", endpoint["idempotency"]["mode"])
        self.assertTrue(endpoint["errors"])
        self.assertTrue(self.fixture["relationships"])
        self.assertTrue(self.fixture["events"])
        self.assertTrue(self.fixture["jobs"])

    def test_prototype_manifest_names_the_only_editable_contract(self) -> None:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual("product-contract.json", manifest["productContract"])
        self.assertIn("only editable product/data/API source", manifest["_comment"])

    def test_manifest_exposes_a_versioned_readiness_handoff_without_a_second_source(
        self,
    ) -> None:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIsNone(manifest["prototypeRevision"])
        self.assertEqual(
            {
                "out": "implementation-package.json",
                "handoff": "docs/implementation-readiness.md",
                "targetObservations": "evidence/target-observations.json",
                "apiObservations": "evidence/api-observations.json",
            },
            manifest["implementationPackage"],
        )
        for tool in (PACKAGE_BUILDER, PACKAGE_VALIDATOR):
            text = tool.read_text(encoding="utf-8")
            self.assertIn("product-contract", text)
            self.assertNotIn("finding_guard", text)


if __name__ == "__main__":
    unittest.main()
