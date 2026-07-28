# Integration receipt — post-audit code movement before v5 remediation

- **Artifact:** `artifact_v5_impl_move_20260728`
- **Run:** `run_v5_impl_move_20260728` (`run_type: integration`)
- **Operation:** `manual_hotfix` — attemptless movement record
- **Recorded by:** `/start-impl docs/impl-guides/v5-remediation-artifact_v5_plan_20260728.md`
- **Toolkit version:** 1.22.0

## What this receipt is

This records that code arrived in the working tree outside the pipeline. It is
**not** an implementation, an attempt, a repair, or a closure. `attempt_ids` and
`case_ids` are both empty, per `### Out-of-pipeline code movement` in
`references/lineage-v4.md`: a movement record claims no repair, so it names no
case.

It exists so the graph can describe the tree that `/start-impl`'s round-1
attempts will branch from. Without it every `attempt_started` in this run is
refused with `STALE_CODE_HEAD:attempt`.

## Heads

| | Ref set |
|---|---|
| `expected_head_set` (graph `current_refs`) | `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a` |
| `result_ref_set` (verified snapshot) | `sha256:6f1a2a206d1390cb7838995517f1334837268da701dc3b68b071f6f0b41713b2` |

Repository `repo_claude_skills` / `github.com/mkoslacz/claude-skills`, component
`toolkit`.

## Evidence

Canonical snapshot `.review-lineage/pending/v5-impl.snapshot.json`, taken in the
active root's exact repository/component scope and verified with
`verify-snapshot` → `status: complete`, `snapshot_digest`
`sha256:6f1a2a206d1390cb7838995517f1334837268da701dc3b68b071f6f0b41713b2`.

Exclusions: the `DEFAULT_EXCLUSIONS` of `lineage/snapshot.py` (`.git`,
`.review-lineage`, `__pycache__`, `.pytest_cache`, `.claude/worktrees`) unioned
with this run's `docs/audits` and `docs/impl-guides`. That union is the
convention `CLAUDE.md` documents for this repository and the one the v4 audit,
the v4 plan and the v4 movement record all used; it keeps this run's own
implementation report and integration receipts outside the audited tree, so
writing them cannot invalidate the head this event records.

## What moved, and why it is movement rather than a stale request

Diffed against committed `HEAD` at the time of recording, the tree differed in
exactly three entries:

- `CLAUDE.md` — content differs
- `docs/pipeline-notes.md` — content differs
- `.claude/settings.local.json` — present in the working tree only

The first two are the v5 audit's own mandatory post-report update. The v5
remediation guide names this movement itself, twice: workstream G's note records
that IMPL-14's and IMPL-15's texts "were already corrected in the working tree
by the v5 audit's own mandatory post-report update, which arrived as
**unrecorded out-of-pipeline movement**".

The three conditions that distinguish movement from a stale request were each
checked rather than assumed:

- exactly one graph head (`evt_v5_plan_artifact`) — so this is movement, not
  reconciliation;
- a fresh verified snapshot of the tree differs from `current_refs` — so the
  code moved, and the request is not merely stale;
- the new head equals the snapshot actually verified — no other revision is
  named, and this is not an identity move.

## Recording convention — stated, not silent

`recorded_at` on this event and on its run is `2026-07-28T10:25:00Z` /
`10:25:01Z`. True UTC at the time of writing was `08:21Z`. The existing ledger is
stamped in local wall-clock time (CEST, UTC+2) labelled `Z` — the parent
`evt_v5_plan_artifact` carries `2026-07-28T10:05:01Z` — so a correctly-stamped
UTC event would have preceded its own parent and created a **fourth**
parent→child inversion on this ledger. IMPL-5 of the guide being executed exists
to reject exactly that, and its DoD requires `lint` to still return `complete`
"with its three existing inversions intact and unmodified". This event therefore
follows the ledger's established convention to stay monotonic, and the
discrepancy is carried into the implementation report's findings table rather
than left for a later reader to rediscover.

## Boundary

Unverified. Not merged to any upstream, not deployed, not live. This event moves
the recorded code head and grants no other authority; only `/impl-verify` may
resolve a case.
