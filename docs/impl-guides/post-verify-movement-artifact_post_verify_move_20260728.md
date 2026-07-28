# Out-of-pipeline movement receipt — post-verification CLAUDE.md update

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run / receipt artifact:** `run_post_verify_move_20260728` / `artifact_post_verify_move_20260728`
- **Operation:** `manual_hotfix`, attemptless — `attempt_ids` and `case_ids` both empty
- **Heads:** `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834` → `sha256:d81aba836609cb009cdace88d280d3464b04cfff5907f502c89643f5bddae788`
- **Exclusions:** `DEFAULT_EXCLUSIONS` + `docs/audits` + `docs/impl-guides` — the same set every ref on this ledger was taken under, kept for comparability rather than re-decided
- **Authority:** this record claims no repair, no implementation and no closure. It records only that code arrived.

## Semantic retrieval
- **Semantic summary:** Records the code head moving from `sha256:44699a9c…` to `sha256:d81aba83…` because the mandatory post-report `CLAUDE.md` update of two verification runs — v5 remediation and pipeline contract, both closed on 2026-07-28 — is itself an in-scope write that lands after the ref set those verifications were bound to.
- **Delivery state:** movement recorded. Not an attempt, not implementation, not verification, not release.
- **Provenance:** canonical snapshot verified with `verify-snapshot` immediately before the append; `lint` complete at `evt_pc_verification_recorded` beforehand.
- **Retrieval terms:** out-of-pipeline movement; post-report CLAUDE.md update; verification ref set invalidation; attemptless manual_hotfix

## What moved

One file, `CLAUDE.md`, from 39,979 to 37,483 bytes:

- the Known Issues preamble re-derived against the graph — 94 cases, 73 `verified_resolved`, 21 `open`, every open one at `attempt_count: 0`;
- the 16 code-review-v5 bullets removed, all now `verified_resolved`;
- `### Open cases on the graph` rewritten around the 17 unplanned process cases and the 4 capability cases;
- three pattern entries added under Writing Skills and Gotchas;
- the branch-coverage figure corrected 76.5% → 76.7%.

Nothing else in the audited tree changed. The two verification reports written in
the same session live under `docs/impl-guides`, which this ref set excludes, so
they did not move the head.

## Why it is out of pipeline

The write is mandatory and its timing is forced. `POST-REPORT: APPLY CLAUDE.md
UPDATES` runs *after* a verification report is finalized and registered, and
`CLAUDE.md` is inside the audited tree while `docs/impl-guides` is not — so the
run's last in-scope write necessarily lands after the ref set its own report is
bound to. Both verifications were deliberately run at the clean ref
`sha256:44699a9c…` first, and the update applied once afterwards for both, which
is why this is one movement rather than two.

This is the already-known unobserved item *the POST-REPORT write that invalidates
its own snapshot*, recorded here as movement rather than argued away. It remains
unobserved by any review, so it still has no case.

## Boundary

`impl-verify` may not append work, and this event does not: `attempt_ids` is
empty, `case_ids` is empty, and no case outcome changes. The 25 cases closed
earlier today were closed by their own `verification_recorded` events at
`sha256:44699a9c…`, and this record neither extends nor re-opens them.
