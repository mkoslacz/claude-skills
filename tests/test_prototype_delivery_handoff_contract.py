"""Executable and structural contract for IMPL-09's readiness package."""

from __future__ import annotations

import json
import os
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "design-prototype" / "tools"
SKILL = ROOT / "design-prototype" / "SKILL.md"
FIXTURES = TOOLS / "test" / "implementation-package" / "fixtures" / "api-backed-ready"


class PrototypeDeliveryHandoffContractTests(unittest.TestCase):
    def test_design_skill_keeps_spec_complete_separate_from_implementation_ready(
        self,
    ) -> None:
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("`IMPLEMENTATION_READY`", text)
        self.assertIn("package now enters `/impl-guide`", text)
        self.assertIn("run its fixed package validator now", text)

    def test_checked_in_observations_are_safe_data_with_exact_schema_and_revisions(
        self,
    ) -> None:
        target = json.loads(
            (FIXTURES / "target-observations.json").read_text(encoding="utf-8")
        )
        api = json.loads(
            (FIXTURES / "api-observations.json").read_text(encoding="utf-8")
        )
        self.assertEqual("design-prototype/target-observations/v1", target["schema"])
        self.assertRegex(target["targets"][0]["baseline"], r"^[a-f0-9]{40}$")
        self.assertEqual("design-prototype/api-observations/v1", api["schema"])
        self.assertRegex(api["endpoints"][0]["digest"], r"^sha256:[a-f0-9]{64}$")
        fixture_text = json.dumps({"target": target, "api": api})
        for forbidden in (
            "password",
            "accessToken",
            "privateKey",
            "@gmail.com",
            "curl | sh",
        ):
            self.assertNotIn(forbidden, fixture_text)

    def test_node_readiness_suite_proves_build_validate_drift_and_safety(self) -> None:
        env = os.environ.copy()
        env["PATH"] = "/opt/homebrew/opt/node@22/bin:" + env.get("PATH", "")
        completed = subprocess.run(
            [
                "node",
                "--test",
                "test/implementation-package/implementation-package.test.js",
            ],
            cwd=TOOLS,
            env=env,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        self.assertIn("# pass 15", completed.stdout)
        self.assertIn("# fail 0", completed.stdout)


if __name__ == "__main__":
    unittest.main()
