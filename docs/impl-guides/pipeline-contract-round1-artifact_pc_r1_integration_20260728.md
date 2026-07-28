# Integration receipt — pipeline contract remediation, round 1

- **Artifact:** `artifact_pc_r1_integration_20260728`
- **Run:** `run_pc_r1_integration_20260728` (`run_type: integration`)
- **Operation:** `cherry_pick`
- **Guide:** `artifact_pipeline_contract_plan_20260728`
- **Toolkit version:** 1.23.0

## Heads

| | Ref set |
|---|---|
| `expected_head_set` (graph `current_refs`) | `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b` |
| `result_ref_set` (verified snapshot at the round commit) | `sha256:d2e489a9167e2f40885b8da26a4789cccc0afab65eb10027e786371f1a592f64` |

Round-1 merge commit `b57ad55`, on `main`. Snapshot
`.review-lineage/pending/pc-round1.snapshot.json`, `verify-snapshot` → `complete`.

## Attempts bound

| Attempt | Cards | Cases |
|---|---|---|
| `attempt_pc_a_proposal_items` | IMPL-1 | 1 |
| `attempt_pc_b_version_path` | IMPL-2 | 1 |
| `attempt_pc_c_start_impl_rules` | IMPL-3, 6, 7, 8 | 4 |

`case_ids` is the exact union of those three scopes — **6 cases**. The guide's
remaining three (IMPL-4, IMPL-5, IMPL-9) are rounds 2 and 3.

## What the round did

- **IMPL-1** — the root cause was two defaults, not one. `run_ingest_proposal`
  defaulted a missing `items` key to `[]` *and* the CLI read past any
  unrecognized key, so `findings` was only the likeliest of an unbounded set of
  spellings that lose the operator's list. The guard is keyed on the **source
  kind, not the entry point**, so reaching `ingest_review` directly with the
  proposal pair is refused identically. Three distinct refusals —
  `PROPOSAL_HAS_NO_ITEMS`, `PROPOSAL_ITEMS_UNDER_WRONG_KEY:findings:items`,
  `UNKNOWN_PROPOSAL_REQUEST_KEY:{key}` — because an operator who cannot tell which
  mistake they made is no better off. The key whitelist is pinned against the
  handler's own source, so drift fails in tests rather than in production.
- **IMPL-2** — `references/version-display.md` now takes two hops to the repo
  root, citing the derivation `references/lineage-v4.py` already uses. No other
  live site walks up incorrectly; three historical impl-guides quote the old
  wording and were correctly left untouched as immutable artifacts.
- **IMPL-3 / 6 / 7 / 8** — four rules restated at the level they actually hold.
  The exclusion rule is now a derivation with two labelled worked examples and a
  question that routes the reader to the right one. The expected-base block is a
  **condition of a correct round**, its rate recorded as a harness characteristic
  across three rounds (3/3 · 5/6 · 9/9), with the harness-side half explicitly
  named as outside this repository's control rather than promised. The postflight
  window is stated and ordered into the merge protocol. The finalization order and
  the collection deadline are reconciled in both files.

## Evidence

- `python3 -m unittest discover -s tests -t .` → **435 tests, OK** (baseline 400, +35)
- `ruff` clean · `mypy` clean, 13 source files
- `coverage report` → **76.7%**, exit 0 against `fail_under=73`
- `./install.sh` → exit 0 · `lint --root .` → `complete`
- **41 hand mutation probes across the three workstreams, all caught** (7 · 0 · 34)

**The postflight `resolve` returned `complete` for all three attempts**, run in the
window IMPL-7 documented — after `attempt_progressed`, before this integration,
with `expected_head_set` equal to `current_refs`. That is the first `complete`
postflight this toolkit has produced for a `start-impl` flow, and it is the card's
own claim executed rather than asserted.

## Cross-file work applied at merge

Workstream A owned neither file it needed, and both were applied before its
`attempt_progressed`, so no deferral attempt exists:

- `impl-guide/SKILL.md` — the `## OPERATOR PROPOSAL` request clause now names the
  `items` key and all three refusals. This is the **documentary root** of the
  defect IMPL-1 fixed: neither document describing how to build the request had
  ever named the key.
- `references/lineage-v4.md` — `### Partial-bootstrap ingress` states that a
  proposal's list is carried under `items`, not `findings`, and may not be empty.

## Concurrency note

Another session appended three events (`evt_de027c15b795176ec4968905`,
`evt_39389370cf514f19b0e22632`, `evt_prototype_loop_plan_run`) onto this chain
between this round's `attempt_started` and `attempt_progressed` events. The chain
stayed **linear with one head** and `lint` stayed `complete`, so this is ordinary
concurrent use rather than the competing-worktree state that would need
reconciliation. `current_refs` was unchanged by those events, so this integration's
`expected_head_set` was unaffected. Their untracked ledger files are deliberately
not committed by this round.

## Boundary

**Unverified.** No `/impl-verify` has run; all six cases remain `open`. Merged to
local `main` only — not pushed, not deployed, not live.
