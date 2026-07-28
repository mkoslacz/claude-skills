# Integration receipt — pipeline contract remediation, round 3

- **Artifact:** `artifact_pc_r3_integration_20260728`
- **Run:** `run_pc_r3_integration_20260728` (`run_type: integration`)
- **Operation:** `cherry_pick`
- **Guide:** `artifact_pipeline_contract_plan_20260728`
- **Toolkit version:** 1.23.0

## Heads

| | Ref set |
|---|---|
| `expected_head_set` (graph `current_refs`) | `sha256:0b5138afcf3aa981db8e8c84e9cd032c8ef16a9b1b7e705a6d650f3c7cf1d227` |
| `result_ref_set` (verified snapshot) | `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834` |

Round-3 commit `070caf2`, on `main`. `verify-snapshot` → `complete`.

## Attempt bound

`attempt_pc_f_proposal_routing` — IMPL-9 — `case_3ff383243314b9fc364b4e8e`.
`case_ids` is the exact union: **1 case**. With rounds 1 and 2, all nine of the
guide's cases now carry an integrated attempt.

## What the round did

`impl-guide`'s frontmatter `description` now states that the skill accepts an
operator's own feature request with no report at all, that it becomes a `proposal`
document, and that it is admitted as `kind: capability` cases — the last claim
checked against `CASE_KIND_BY_ARTIFACT_TYPE` in the code rather than against the
guide's prose. Five triggers added verbatim from the review's recommendation, in
both languages; every pre-existing trigger, including the `--goal` set, confirmed
present. No test pins the description, checked before editing.

**It also closed a gap that would have made round 2's work invisible.** IMPL-4 made
`proposal` a legal bootstrap source, but declaring it is **optional** —
`request.get("bootstrap")` — and nothing forced this skill to pass it. So a
proposal-rooted graph produced by `/impl-guide` would still have bootstrapped
silently, and IMPL-4's marker would never have appeared from the one path that
creates such roots. `## OPERATOR PROPOSAL` step 3 now requires
`bootstrap: {"source_kind": "proposal", "reason": …}` at `GENESIS` only, naming
`BOOTSTRAP_FLAG_REQUIRES_GENESIS` as why it must not be declared when a proposal
joins an existing graph.

That gap is why this card was scheduled last. It is only visible to someone
describing the path *after* the two rounds that changed it.

Two further under-described skills were found and **reported rather than edited**:
`impl-verify`'s detached-legacy mode and `legal-review`'s self-delta re-run, neither
named in its own `description`. Both differ in shape from row 5 — the trigger already
reaches the skill; the description merely under-describes what happens inside — so
neither is this row recurring.

## Evidence

- `python3 -m unittest discover -s tests -t .` → **445 tests, OK**
- `ruff` clean · `mypy` clean, 13 source files
- `coverage report` → **76.7%**, exit 0 against `fail_under=73`
- `./install.sh` → exit 0 · `lint --root .` → `complete`

**The postflight `resolve` returned `complete`**, run in IMPL-7's window — after
`attempt_progressed`, before this integration. That makes four of four attempts this
session for which the contract's mandated postflight actually succeeded, where before
IMPL-7 it could not succeed at all.

## Boundary

**Unverified.** No `/impl-verify` has run; the case remains `open`. Merged to local
`main` only — not pushed, not deployed, not live.
