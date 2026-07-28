# Integration receipt — process-debt round 1

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run / receipt artifact:** `run_pd_r1_integration_20260728` / `art_pd_r1_integration_20260728`
- **Operation:** `cherry_pick`
- **Heads:** `sha256:761c0328be41da85f70831165b3feff7d1bd3e511ee0df3e4d957c392d933d60` → `sha256:94b249cf2ba90e430fdf8433d02c660c43a2603975eff52a1dd79ea3edcf7321`
- **Attempts bound:** seven, listed below; **cases:** thirteen, the exact union of those attempts' scopes
- **Authority:** this receipt records that work arrived and was integrated. It is not verification and closes no case. Only `impl-verify` may resolve one.

## Semantic retrieval
- **Semantic summary:** Integrates round 1 of the four-guide process-debt round — seven workstreams drawn from `artifact_v5_process_plan_20260728` and `artifact_v5_verify_plan_20260728`, scheduled together because the lineage model binds an integration by attempt rather than by guide, so workstreams from different guides that share no file may run in one wall-clock round.
- **Delivery state:** implemented and integrated; unverified. Not merged to any upstream, not deployed.
- **Provenance:** seven agent commits cherry-picked onto `main` at `b0d1309`, plus one recovery pick and the orchestrator's own cross-file edits; round commit `bc0d7cf`; canonical snapshot verified before the append.
- **Retrieval terms:** cross-guide round scheduling; two-commit refactor dropped by a single-commit pick; stalled agent worktree recovery; gate command cache redirection proof; recorded snapshot exclusion set

## What was integrated

| Attempt | Cards | Cases | Agent commit | Merged as |
|---|---|---|---|---|
| `attempt_v5p_a_snapshot_provenance` | IMPL-1, IMPL-2, IMPL-3 | 3 | `6108fc4` | `9fb4618` |
| `attempt_v5p_b_gate_commands` | IMPL-4 | 1 | `1f9843f` | `afdeee6` |
| `attempt_v5p_c_orchestration_rules` | IMPL-5, IMPL-6, IMPL-7, IMPL-8 | 4 | `70d3a5d` | `fba8200` |
| `attempt_v5p_d_fig_export` | IMPL-9 | 1 | `e8b0574` | `1768fbd` |
| `attempt_v5p_e_carry_incidental` | IMPL-10, IMPL-11 | 2 | `b28817b` | `2330982` |
| `attempt_v5v_a_function_length` | IMPL-1 | 1 | `5846e66` + `3366668` | `ddce3dd` + `22709ce` |
| `attempt_v5v_b_budget_exception` | IMPL-2 | 1 | `f6c36e0` | `5d19182` |

Round commit `bc0d7cf`. Thirteen cases, all seven attempts `implemented` / `unverified`.

## Gates at the integrated ref

```
unittest              520 tests, OK (baseline 445, +75)
ruff                  All checks passed
mypy                  Success: no issues found in 13 source files
coverage              77.0% branch (fail_under=73; was 76.7%)
install.sh            OK, 17/17 reference symlinks resolving
```

**The published gate commands were verified digest-neutral on this repository,
which is IMPL-4's own DoD demonstrated rather than asserted.** Snapshot before
running them, `sha256:94b249cf…`; after running all four in their published
redirected forms, `sha256:94b249cf…` — identical. Running the *bare* forms the
old documentation published moved it to `sha256:532e7b68…`, and deleting the
generated caches restored `sha256:94b249cf…`. The contrast is the evidence: the
redirection is what makes the difference, not the absence of caches.

## Two execution failures this round, both recovered

**A two-commit refactor met a single-commit pick.** `attempt_v5v_a_function_length`
split `ingest_findings` in one commit and restated `cli.parser`'s docstring in a
second, exactly as the procedure instructs, and tagged the second. The merge
picked the tag and nothing else, taking the docstring and the new test while
leaving the split behind. The card's own derived AST check failed at merge and
named the function — a test written this round catching the orchestrator
dropping half the work that wrote it. Recovered by picking `3366668`.

**One agent stalled without committing.** `attempt_v5p_b_gate_commands` stopped
writing to its transcript at 18:11 and never returned a report, a commit or a
tag; the harness still held its worktree lock over an hour later. Both of its
owned files carried complete, uncommitted work. The orchestrator committed it in
place as `1f9843f`, tagged it, and ran the two DoD items the agent never
reached — the suite and the before/after digest demonstration above. The card is
implemented; the verification of its DoD was performed by the orchestrator, not
by the agent, and `impl-verify` should read it on those terms.

## Cross-file work applied at merge

Five edits the agents reported rather than made, applied before their attempts'
progress events so no deferral attempt was needed:

1. `impl-verify/SKILL.md` — the orchestrator-owned DoD bullet that `attempt_v5p_c_orchestration_rules`' marker needs on the reading side.
2. `references/quality-feedback-loop.md` — the clause distinguishing what reaches the model from what is kept, which IMPL-8's capture rule depends on.
3. `start-impl/SKILL.md` and `tests/test_lineage_v4_routing_contract.py` — the exclusion prose now attributes `docs/audits` and `docs/impl-guides` to the recorded set rather than to the run, because `attempt_v5p_a_snapshot_provenance` moved the source. The pin was updated with the sentence and given a containment assertion against the recorded file; the pin was mutation-probed by removing an entry, which failed it as required.
4. `CLAUDE.md` — the two-findings paragraph is one finding now that the other became a case with an attempt, and the `DEFAULT_EXCLUSIONS` gotcha gains the recorded-set route.
5. `references/skill-byte-budget.md` — restated by criterion after its dated measurement went stale twice inside this single round.

`lineage/legacy_bootstrap.py` was edited by `attempt_v5p_a_snapshot_provenance`
itself under the collision rule `attempt_v5p_c_orchestration_rules` wrote in the
same round: recording an exclusion set would otherwise have made every snapshot
the detached-legacy flow demands fail its equality check, rendering that flow
unreachable. The rule and its first real use landed together.

## Per-attempt evidence

Each `attempt_progressed` carries an `evidence_digest` over the block below.

| Attempt | `evidence_digest` |
|---|---|
| `attempt_v5p_a_snapshot_provenance` | `sha256:f191cbf2acccfef294eb7f1691bc46a40b74dadc63b5af191edc7ca2ce9634a8` |
| `attempt_v5p_b_gate_commands` | `sha256:900aae71959efd31c1d4b14acb4d6f4481a4e038ff5ea4893914b48956c5bab9` |
| `attempt_v5p_c_orchestration_rules` | `sha256:40b50b508a2e6391d113fbd02c947c8d2b43f205dc22fc5e71e59d67ed4c7690` |
| `attempt_v5p_d_fig_export` | `sha256:0c5dcf93ea0b126150b7b77572c4fd49edbe2749627e53edd4321ca5befd83b2` |
| `attempt_v5p_e_carry_incidental` | `sha256:e30f71ca308865aedda859a9e7f167dc6f19ba4c5afa24a0e4885b88322e0d30` |
| `attempt_v5v_a_function_length` | `sha256:750880dab79d147d6256e892daefb3601e555fc5fb6add89f97f35a912748c0c` |
| `attempt_v5v_b_budget_exception` | `sha256:71606439acfefa36ddba0354fd2d53ac8963725339086ba54c5a62a0ce6babbc` |

Each digest covers a canonical block naming the attempt, its cards and cases,
its agent commit and merged commit, the result ref set, the gate line above, the
work and evidence states, and a one-sentence outcome note. The blocks are
reproducible from those fields in the order listed.

## Postflight

`resolve` returned `complete` for all seven attempts in its one valid window —
after the progress events, before this integration. Every result carried
`GUIDE_CASES_REMAIN_OUTSTANDING`, which is correct and not suppressed: each
attempt covers a subset of its guide's cases, and `artifact_v5_process_plan_20260728`
additionally still has `case_5e5bea8df21e72c8da1663da` (IMPL-12) unplanned by
this round and scheduled for round 3.

## Boundary

Seven attempts are `implemented` and `unverified`. No case outcome changed and
none may until an `impl-verify` run records one. Nothing here is merged upstream
or deployed.
