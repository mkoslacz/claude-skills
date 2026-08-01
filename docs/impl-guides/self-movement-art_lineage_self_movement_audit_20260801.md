# Independent Implementation Audit — Lineage self-movement

- **Guide:** `art_lineage_self_movement_plan_20260801`
- **Guide digest:** `sha256:b191b5e4d209869e2c9388ae1d86c17491cbd6c89591074a2ea9fe368aab97ea`
- **Audit run / artifact:** `run_lineage_self_movement_audit_20260801` / `art_lineage_self_movement_audit_20260801`
- **Toolkit version:** 4.1.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / case:** `art_lineage_self_movement_plan_20260801` /
  `attempt_lineage_self_movement_20260801`,
  `attempt_lineage_self_movement_recovery_20260801` /
  `case_46af27ef65ad6c5af15469be`
- **Implementation artifacts:**
  `art_lineage_self_movement_impl_20260801` at
  `sha256:37157d3abaf99973e458a57fec1c1115bb906a41fdc4dff45f2a42f5a95add0c`,
  and evidence supplement `art_lineage_self_movement_evidence_20260801` at
  `sha256:c603571d6c013d360c8723c362c35ff802dc3bfdad610d67013204d8daf7de2f`.
- **Audited ref set:** `repo_claude_skills` / `toolkit` →
  `git:ebe539a2332324a79f1da5c9d8aa765f56ed5a16`,
  `git-tree:c84d8214331e102a2959eb913e3f6ab0a19fe8df`,
  `sha256:a63d24ff96234e99cf49a9f94f74bf3bcd0b7e31e6ceb1ecd20ba4fe9df1b5d7`.
- **Graph frontier before this document:**
  `evt_lineage_self_movement_evidence_settlement_20260801`.
- **Authority boundary:** This is an independently produced verification-report
  artifact with `partial` delivery state. At the operator's explicit boundary,
  it emits no observation, no `verification_recorded`, and no case closure.
  It is not merge, deployment, or live proof.

## Verdict

**Partial — technical implementation is confirmed; normal graph-flow
`/impl-verify` closure is not eligible.** The sidecar, settlement, migration,
CAS, recovery, clone, worktree, and stale-external-movement controls work. Two
independent defects prevent an honest closure: the immutable guide locator is
not reproducible, and an unrelated temporary-path substring test can make the
configured coverage command fail nondeterministically.

## Per-card verification

### IMPL-1: Break the graph-write → Git-head → graph-write recursion — ⚠️ Partial

**Implemented behaviour:** `lineage/storage.py` moves canonical event
transactions to Git refs; `lineage/settlement.py` accepts only the direct,
non-merge report commit over its prepared base; the finalizers publish a
run/artifact/settlement atomically and preserve real external-movement refusal.

**Definition of Done:**

- [x] Graph writes do not dirty the tracked checkout or change its source
  commit — storage and end-to-end tests pass.
- [x] A producer can commit its own document and settle to that exact clean
  revision — the direct-child settlement test and end-to-end flow pass.
- [x] Two-session reproduction is recorded in
  `art_lineage_self_movement_evidence_20260801`: `lint=complete`, equal ref
  sets, zero `manual_hotfix`, and no refresh question.
- [x] Adversarial external-change control is recorded in the same supplement:
  `STALE_CODE_HEAD:source_ref_set`, never auto-carried.
- [x] Legacy migration is byte-preserving and idempotent; the cutover has 71
  legacy events and no synthetic lifecycle state.
- [x] CAS, recovery, divergent-head, revert/rollback/override, artifact-byte,
  repository-identity, clone/fetch, `autocrlf`, and linked-worktree controls
  retain fail-closed coverage.
- [ ] Exact guide document binding is not reproducible: the registered
  `document_ref` for `art_lineage_self_movement_plan_20260801` names
  `git:44833baddeced425d4853ba3cd9d455807dc6020`, where its path does not
  exist. The matching bytes first occur at `git:114ff18ae989ad4a01023b6cbb656b4ae244f0eb`,
  but immutable evidence cannot be retargeted by inference.
- [ ] The coverage command is not a stable full gate: a temporary directory
  containing `ui` triggers the unrelated raw-substring assertion at
  `tests/test_start_impl_local_ready_runner.py:417` even though 78.0% branch
  coverage exceeds the configured 73% threshold.

## Independent evidence

| Gate | Result |
|---|---|
| Sidecar status and graph lint | `complete`; one frontier; 82 events after the evidence supplement |
| Focused storage/settlement/recovery/e2e/routing suite | 356 passed in 38.278 s |
| Full Python suite | 923 passed in 67.590 s |
| Coverage | 78.0%; process exposed the unrelated `ui` temporary-path false failure |
| Ruff format/check | 402 files formatted; checks passed |
| Mypy | 17 source files; no issues |
| ShellCheck | passed |
| Node surface | 69 passed; Prettier and ESLint passed |

The historical `f18a518 → 4228be6` movement is excluded from every row above:
it was a prior pipeline-owned movement and has no attempt, case, or evidence
binding that can prove this repair.

## Non-closure blockers

1. **Unreproducible guide locator.** `git cat-file -e` for the registered guide
   locator exits 128. Current `lineage/linter.py` hashes the local checkout path
   after parsing the locator, so its `document_integrity.verified` count does
   not establish that the named commit contains those bytes.
2. **Flaky quality assertion.** The test's search over the whole serialized
   receipt treats an incidental temporary-path substring as forbidden protocol
   vocabulary. This does not concern sidecar behaviour, but it blocks a strict
   repeatable coverage gate.

## Case outcome and separate `/impl-verify` handoff

| Case | Attempts | Work state | Evidence | Outcome |
|---|---:|---|---|---|
| `case_46af27ef65ad6c5af15469be` | 2 | implemented | unverified | open |

A later, separate `/impl-verify` must not treat this audit or the historical
movement as closure evidence. It needs a valid immutable guide/document binding,
the repaired document-integrity check, stable quality execution, a fresh
resolver request against the exact final graph frontier, and then (only if all
evidence passes) the dedicated verification batch. Until then both attempts and
the case remain open.
