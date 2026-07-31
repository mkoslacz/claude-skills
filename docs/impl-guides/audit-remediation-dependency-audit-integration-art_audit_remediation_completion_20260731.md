# Integration receipt — dependency-audit policy gate

- **Attempt:** `attempt_audit_remediation_dependency_audit_20260731`
- **Case:** `case_272b60f8dd01b11c5262b6ed`
- **Base ref:** `sha256:72b31347ce942b261ea970f58f46209acb1e26a88452969353e996e3d3dd0cf7`
- **Result ref:** `sha256:88292a66b79074bacc6ff75625b247dbfddf9afb958d8f80f8f28478f6339b75`
- **Protected commit:** `350e86efe07c9504fce75327fe9374fd81451d7d`

The checker writes deterministic external v1 evidence from one raw audit byte
buffer before accepting or rejecting policy. The workflow captures raw stdout,
stderr and normalized evidence under `RUNNER_TEMP`; the checker, rather than
the advisory exit status of `npm audit`, decides the workflow gate and the
evidence is uploaded even on failure. Local fixtures prove clean, accepted,
new, expired, unmatched, scope-mismatch and unavailable paths plus byte-stable
normalization and workflow ordering.

Focused Node tests: 8 passed. Full Node suite: 69 passed. Node coverage, lint
and format passed; the two Python workflow-contract tests passed. No production
exception and no synthetic first CI audit result were added. The first trusted
CI report remains an external operational fact and is not asserted here.
