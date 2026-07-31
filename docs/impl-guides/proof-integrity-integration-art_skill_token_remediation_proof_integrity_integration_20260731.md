# Integration receipt — Proof-integrity remediation

- **Guide:** `art_skill_token_remediation_proof_integrity_plan_20260731` at `sha256:0182819a8391dfaafca0f5d414c7ae2d27afc06684e63dca5083baa291d7df18`.
- **Integration run / artifact:** `run_skill_token_remediation_proof_integrity_integration_20260731` / `art_skill_token_remediation_proof_integrity_integration_20260731`.
- **Attempts:** `attempt_skill_token_remediation_descriptor_proof_20260731`, `attempt_skill_token_remediation_evidence_binding_20260731`.
- **Cases:** `case_0b2978fe2f357ee691a32bd9`, `case_b8a49c07b8be2a01608cf233`.
- **Base / expected ref:** `sha256:afd0d1f71762992f72e28764f992902ef2f063f4b907293fffbd5bc6a399e930`.
- **Integrated result ref:** `sha256:49245034e5f20ca607442d51cd54b3d5c042e0de994ccfbc0e4a753105375a5c`.
- **Operation:** two local, protected commits on the active branch; no history rewrite or tag deletion.

## Integrated changes

- Commit `b6f7d485e6a1320b258be7b27fbd99c90760f904` (protected by `impl-save/A-b6f7d485e6a1320b258be7b27fbd99c90760f904`) completes the compact-output descriptor-chain proof. It observes three nested parent creations, both `os.stat` paths, real `open`/`fstat` descriptor provenance, rejection of `AT_FDCWD` and foreign descriptors, and deterministic cleanup after final-parent sync failure.
- Commit `26c2f540a227910de37d54966d67670328a467bf` (protected by `impl-save/B-26c2f54b5d553b029409d554f5eb7f05a3ba1e5b`) introduces `attempt-progress/v1`: the dedicated dispatcher stamps new attempts, the guide-bound writer requires that marker, and projection recomputes the digest over attempt ID, work state, and literal evidence before mutating graph state. Historical markerless entries remain replay-compatible; explicit non-v1 values, including JSON `null`, are rejected.
- Shared documentation now defines the one-pass digest formula, the no-double-serialization rule, and the boundary between stored v1 evidence and legacy replay. The compact worker brief is unchanged.

## Local quality evidence

| Gate | Result |
|---|---|
| Descriptor-focused projection class | 17 passed |
| Affected lineage / dispatch / projection set | 99 passed |
| Full Python suite | 933 passed |
| Python static gates | Ruff format/check and mypy passed |
| Full Node suite | 59 passed |
| Node static gates | Prettier and ESLint passed |
| Graph replay / document integrity | lint complete; 178 registered documents verified |

The integration snapshot was created after the final committed source write and
contains only local repository evidence. Existing `impl-save/*` tags were
retained, and the new tags were created without force.

## Boundary

This receipt records local integration and quality only. It does not claim
independent verification, case closure, release, deployment, network evidence,
host delivery, or client-side token savings. Only a later `impl-verify` result
may resolve the two cases.

## Findings

None.
