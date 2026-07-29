# Integration receipt — attempt-hypothesis-provenance, round 2

- **Guide:** `art_pcp_findings_plan_20260729` at `sha256:cd74c405203261d589881a64ae6b368fe4ea4d61b5b70913302975720e56969d`, producing run `run_pcp_findings_plan_20260729`
- **Run:** `run_pcpf_integration_20260729` (`integration`)
- **Artifact:** `artifact_pcpf_integration_20260729` (`integration_receipt`)
- **Operation:** `cherry_pick`
- **Expected head:** `sha256:92f516743a6cc02022c85efc7bd078db27d87fc2ba4fe0a3b8e7b951ba989aa8`
- **Result head:** `sha256:5e7a9164d7b52acbf16af156a9bb020377005c326307d2c5a45566e89b1c2a5a`
- **Manifest:** `.review-lineage/pending/run_pcpf_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `5c7371f8863abc84f7c517d6ddcdf5fb5f5f8908`

## Case scope — computed before this receipt was written

One attached attempt, so `case_ids` is exactly its scope: **1 case**, which is
this guide's whole scope.

| Attempt | Card | Case | Workstream commit |
|---|---|---|---|
| `attempt_pcpf_a_route_change` | IMPL-1 | `case_f2fd8b33bf4217d8309b2f49` | `29e1bfb3b1753f742ffe6ac6985aeb9d4889a582` |

## What was integrated

One cherry-pick onto `main`, verified against the declared base
`a8910a9785d6de33d9a5205fac0284fb25b1c4de` with `git merge-base --is-ancestor`
before the pick. No conflicts. All three changed files
(`start-impl/SKILL.md`, `references/lineage-v4.md`,
`tests/test_lineage_v4_attempt_verify_reconcile.py`) are the workstream's own.

No cross-file sentence was reported and no `Ownership collision:` occurred.

## Route change

**None** — the recorded hypothesis is what shipped.

One premise of the card was corrected in passing and is recorded here because
it changed the shape of the fix rather than its direction: the card said the
evidence slot "exists and nothing requires it to be used this way". Reading
`lineage/` showed the `evidence` free text is stored by nothing — only
`evidence_digest` is persisted, and `project-cases` does not return progress
history — so a rule requiring a sentence *into a hash and nowhere else* would
have closed the case while leaving the finding true. The fix therefore adds a
reprint site (`**Route change:**` in the report's Lineage block) alongside the
requirement, which is what makes the digested sentence recoverable and
`evidence_digest` recomputable by a reader.

## Verification evidence at this head

| Gate | Result |
|---|---|
| `python3 -m unittest discover -s tests -t .` | 632 passed, 1 pre-existing skip (627 before this round, +5) |
| `python3 -m ruff check .` | All checks passed |
| `python3 -m mypy` | Success: no issues found in 13 source files |
| branch coverage, `fail_under = 73` | TOTAL **77.6%** |
| `python3 references/lineage-v4.py lint --root .` | `complete`, no errors, no warnings |

## Orchestrator-owned DoD items run in the main checkout

- **`(orchestrator-only)`, marked at launch** — `attempt_pcp_c_integration_window`
  left exactly as it is. All six event files naming it are unmodified since
  `5fc13e2`; each one's recomputed digest matches both its body and its filename
  (6/6 intact). Its recorded `hyp_abb5ec59081005a9` / `work_state: implemented`
  are unchanged.
- **`(orchestrator-confirms)`** — `lint --root .` `complete` on the real ledger,
  with no attempt's recorded state changed. The workstream's half: it ran no
  graph command, and its change is markdown plus a text-reading test class, so no
  code path that writes or projects an attempt was touched.

## Design decision recorded

Step 4 of the card required choosing between a free-text evidence clause and a
structured field on `attempt_progressed`, implementing one and recording the
other's rejection. The free-text clause plus verbatim reprint shipped. The
rejection is written into `references/lineage-v4.md` immediately after the
digest-input formula that invites it, with its load-bearing reason: folding a
field into the digested object changes the digest input, so every published
`evidence_digest` stops reproducing — and that value is compared, not
decorative (`_apply_integration` raises `INTEGRATION_ATTEMPT_EVIDENCE_MISMATCH`
on it).

## Boundary

This receipt records that code moved from one head to another and that the gates
above passed at the result head. It is **not** verification: the case in scope
remains `open`, the attempt remains `unverified`, nothing is merged to a remote
and nothing is deployed. Only `/impl-verify` may close a case.
