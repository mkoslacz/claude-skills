# Integration receipt — proof integrity, handoff and renderer

- **Attempts:** `attempt_proof_integrity_e2e_r2_20260731`,
  `attempt_audit_remediation_handoff_20260731`,
  `attempt_audit_remediation_renderer_quality_20260731`
- **Cases:** `case_b8a49c07b8be2a01608cf233`,
  `case_e14a7b859b6d91f8e21b3477`,
  `case_37b727a130acf90da45f57bf`
- **Base ref:** `sha256:75dded76856bc2c58fdd86be28c34faaf0907efa835b9947dd7e90439529ed2d`
- **Result ref:** `sha256:72b31347ce942b261ea970f58f46209acb1e26a88452969353e996e3d3dd0cf7`
- **Protected commits:** `591e8d5fe9a41398b6bee2b1ce0e1592a21974fc`,
  `0cef91c6d680457fc642123031e68d60d0905973`,
  `a7811c64d34886b1c32b0ca2d9c2ff2bb69a799a`

The proof-integrity test executes the actual guide-bound dispatcher and ledger
writer, including v1 evidence binding, markerless legacy replay, rejection
without mutation, and a real integration chain. The renderer now offers an
importable, hermetic rendering seam and its declared executable-quality
ratchet. The handoff validator is local, bounded, guide-bound and read-only
with respect to Git and the ledger; hostile Git states refuse before handoff.

Current local gates at the integrated snapshot: full Python suite 958 passed;
Ruff format/check and mypy passed; V4 graph lint passed; Node test suite 64
passed; Node coverage passed with a retained external transcript
(`sha256:c29fe2b0fe67f86bcdd817cd30308957df78786568288a95cbfecfbe19ac546c`,
12,582 bytes); Node lint and format passed. This receipt makes no CI, release,
deployment, UI, or remote-state claim.
