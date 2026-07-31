"""Pin the dependency-audit evidence gate into the executable CI workflow."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = REPOSITORY_ROOT / ".github" / "workflows" / "tests.yml"


class NpmAuditWorkflowContractTests(unittest.TestCase):
    """Keep policy decision, evidence retention, and upload ordering coupled."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def step(self, name: str, following_name: str) -> str:
        start = self.workflow.index(f"      - name: {name}")
        end = self.workflow.index(f"      - name: {following_name}", start)
        return self.workflow[start:end]

    def test_npm_audit_is_captured_after_install_and_checked_by_policy(self) -> None:
        install = self.workflow.index(
            "      - name: Install Node tool dependencies from the committed lockfile"
        )
        capture = self.workflow.index("      - name: Capture npm audit JSON evidence")
        policy = self.workflow.index("      - name: Enforce npm audit policy")
        upload = self.workflow.index("      - name: Upload npm audit evidence")
        self.assertLess(install, capture)
        self.assertLess(capture, policy)
        self.assertLess(policy, upload)

        capture_step = self.step(
            "Capture npm audit JSON evidence", "Enforce npm audit policy"
        )
        self.assertIn("working-directory: design-prototype/tools", capture_step)
        self.assertIn(
            "NPM_AUDIT_RAW: ${{ runner.temp }}/design-prototype-npm-audit.raw.json",
            capture_step,
        )
        self.assertIn(
            "NPM_AUDIT_STDERR: ${{ runner.temp }}/design-prototype-npm-audit.stderr.log",
            capture_step,
        )
        self.assertIn(
            'npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR" || true',
            capture_step,
        )

        policy_step = self.step("Enforce npm audit policy", "Upload npm audit evidence")
        self.assertIn("working-directory: design-prototype/tools", policy_step)
        self.assertIn(
            "NPM_AUDIT_NORMALIZED: ${{ runner.temp }}/design-prototype-npm-audit.normalized.json",
            policy_step,
        )
        self.assertIn(
            'node quality/check-npm-audit.js "$NPM_AUDIT_RAW" --normalized-output "$NPM_AUDIT_NORMALIZED"',
            policy_step,
        )
        self.assertNotIn("continue-on-error", policy_step)

    def test_npm_audit_evidence_upload_runs_after_policy_failure(self) -> None:
        upload_step = self.step("Upload npm audit evidence", "Node behavior tests")
        self.assertIn("if: ${{ always() }}", upload_step)
        self.assertIn("uses: actions/upload-artifact@v4", upload_step)
        self.assertIn(
            "${{ runner.temp }}/design-prototype-npm-audit.raw.json", upload_step
        )
        self.assertIn(
            "${{ runner.temp }}/design-prototype-npm-audit.stderr.log", upload_step
        )
        self.assertIn(
            "${{ runner.temp }}/design-prototype-npm-audit.normalized.json", upload_step
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
