# Implementation report — Proof-integrity remediation

## Lineage

- **Guide:** `art_skill_token_remediation_proof_integrity_plan_20260731` (`sha256:0182819a8391dfaafca0f5d414c7ae2d27afc06684e63dca5083baa291d7df18`)
- **Integration receipt:** `art_skill_token_remediation_proof_integrity_integration_20260731` (`sha256:966dde9419c91b0c7c6dbd64a5963696ab6972d9b554bed138f79d6d55101c3d`)
- **Result ref:** `sha256:49245034e5f20ca607442d51cd54b3d5c042e0de994ccfbc0e4a753105375a5c`
- **Attempts:** `attempt_skill_token_remediation_descriptor_proof_20260731`, `attempt_skill_token_remediation_evidence_binding_20260731`
- **Cases:** `case_0b2978fe2f357ee691a32bd9`, `case_b8a49c07b8be2a01608cf233`

## Summary

Both follow-up defects from the independent remediation verification now have
local, executable proof. The descriptor regression exercises the actual
descriptor chain rather than merely checking integer file descriptors. New
guide-bound attempts now use a versioned evidence contract whose digest binds
the literal evidence statement, attempt ID, and work state. The historical
ledger remains unchanged and replayable.

## Results

| Card | Case | Result | DoD | Files changed |
|---|---|---|---|---|
| IMPL-1 — complete descriptor-chain proof | `case_0b2978fe2f357ee691a32bd9` | implemented, unverified | 5/5 — three parents, all filesystem operations, real descriptor provenance, deterministic cleanup, focused/full tests | `tests/test_lineage_v4_projection.py` |
| IMPL-2 — guide-bound v1 evidence contract | `case_b8a49c07b8be2a01608cf233` | implemented, unverified | 5/5 — writer-stamped marker, literal-evidence binding, legacy replay, one canonical helper, focused/full gates | `lineage/schema.py`, `lineage/model.py`, `lineage/projection_handlers.py`, `start-impl/tools/attempt_dispatch.py`, `start-impl/SKILL.md`, `references/lineage-v4.md`, `references/start-impl-{routing,dispatch,finalization}.md`, focused tests |

## Evidence details

- The descriptor test records `mkdir`, `open`, `lstat`, `stat`, `link`,
  `unlink`, and `fsync` after the trusted anchor is accepted. It derives allowed
  directory descriptors from successful opens and actual `fstat` identities;
  `AT_FDCWD`, foreign descriptors, and unobserved production `stat` paths fail
  the proof.
- `attempt-progress/v1` is stamped inside the dispatcher event only. A caller
  cannot provide it through the dispatch request, and the compact worker brief
  does not receive it. Projection refuses missing evidence, altered evidence,
  altered state, mismatched digest, unknown contract values, and explicit
  `null` before graph mutation.
- Legacy events are legacy only when the marker is absent from their immutable
  start event. They retain syntax-only digest handling strictly for replay;
  no current dedicated writer can produce a new legacy attempt.

## Local quality evidence

| Gate | Result |
|---|---|
| Descriptor-focused projection class | 17 passed |
| Affected lineage / dispatch / projection set | 99 passed |
| Full Python suite | 933 passed |
| Python static checks | Ruff format/check and mypy passed |
| Full Node suite | 59 passed |
| Node static checks | Prettier and ESLint passed |
| Graph lint | complete; all 178 registered documents verified |

## Boundary and versioning

This report records implementation and local integration only. It does not
claim independent verification, case closure, release, deployment, network
evidence, host delivery, or client-side token savings. No release version was
bumped on this working branch; the new internal wire contract is covered by
the committed source and must be included in the next versioned release in its
ordinary release step.

## Findings

None.
