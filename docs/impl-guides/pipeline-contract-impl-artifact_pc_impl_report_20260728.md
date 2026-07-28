# Implementation Report — Pipeline contract remediation

# Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_pipeline_contract_plan_20260728` at `sha256:2d923d449213bddfb8808111b83457c56e4f40f67c57e1d0422b085b36bf5a9e`; guide cases — all 9; outstanding after this run — **all 9** (implemented, unverified)
- **Graph frontier:** `evt_pc_r3_integration` at `current_refs` `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834`
- **Attempts:** in the order opened:
  - `attempt_pc_a_proposal_items`; case `case_40a1ac6ae1dfc09d36735a9e`; hypothesis `hyp_b170d58513325e93`; base/expected/result `dc9ac995…` / `dc9ac995…` / `d2e489a9…`; **implemented**, cherry-picked
  - `attempt_pc_b_version_path`; case `case_fa4f0ab3619a5de7ab2df284`; hypothesis `hyp_2a296de5889fd845`; same refs; **implemented**, cherry-picked
  - `attempt_pc_c_start_impl_rules`; cases `case_6ad6dcb032d8fef38b269043`, `case_3f494f79934aee6a720b11ce`, `case_f8e9f3e75e592052cd528d63`, `case_d98d7956c532dca83879cbeb`; hypothesis `hyp_7df6d9c130f2e540`; same refs; **implemented**, cherry-picked
  - `attempt_pc_d_proposal_root`; case `case_ccedc13f7ff8b2d1aff283e6`; hypothesis `hyp_9ecdb8908851f5b9`; base/expected `d2e489a9…`, result `0b5138af…`; **implemented**, **never integrated — stranded**
  - `attempt_pc_e_ingress_clock`; case `case_a6b0bce734baae55e9159d6b`; hypothesis `hyp_7f5be0e96be136d1`; same refs; **implemented**, **never integrated — stranded**
  - `attempt_pc_d_proposal_root_at_current`; same case and digests as `attempt_pc_d_proposal_root`; base/expected `c0f1d442…`, result `0b5138af…`; **implemented**, cherry-picked
  - `attempt_pc_e_ingress_clock_at_current`; same case and digests as `attempt_pc_e_ingress_clock`; same refs; **implemented**, cherry-picked
  - `attempt_pc_f_proposal_routing`; case `case_3ff383243314b9fc364b4e8e`; hypothesis `hyp_1f7caff449b27f2f`; base/expected `0b5138af…`, result `44699a9c…`; **implemented**, cherry-picked
- **Integrations:** in the order appended:
  - `evt_pc_r1_integration`; `cherry_pick`; `dc9ac995…` → `d2e489a9…`; attempts A, B, C; **6 cases**; proof `run_pc_r1_integration_20260728` / `artifact_pc_r1_integration_20260728` at `sha256:efa3a925…`
  - `evt_pc_r2_integration`; `cherry_pick`; `c0f1d442…` → `0b5138af…`; attempts D-at-current, E-at-current; **2 cases**; proof `run_pc_r2_integration_20260728` / `artifact_pc_r2_rebound_20260728` at `sha256:70936a54…`
  - `evt_pc_r3_integration`; `cherry_pick`; `0b5138af…` → `44699a9c…`; attempt F; **1 case**; proof `run_pc_r3_integration_20260728` / `artifact_pc_r3_integration_20260728`
- **Movement records:** one, appended before this guide existed and recorded in its own receipt:
  - `evt_ingress_clock_movement`; `756ac186…`-lineage successor `815b4afe…` → `dc9ac995…`; `attempt_ids` and `case_ids` both empty; reason — every ingress gained an optional `recorded_at` so a ledger head stamped ahead of true UTC cannot freeze case opening; receipt `artifact_ingress_clock_move_20260728` at `sha256:dd2286dc…`
- **Evidence/release boundary:** unverified; merged to local `main`, not pushed, not deployed.

## Semantic retrieval
- **Semantic summary:** All nine cards of the pipeline-contract remediation implemented across three rounds — the silent `ingest-proposal` item loss, the unmarked proposal-rooted graph and the instruction that makes its marker appear, the version-display path that missed the repo root, three `start-impl` rules restated at the level they actually hold, the postflight window, the finalization order reconciled with its own collection deadline, and the ingress clock carried onto a real attempt with a decided stamping convention — verified only by gates and merged to local `main`, with all nine cases still `open`.
- **Delivery state:** implemented. Not `verified`, not pushed, not deployed.
- **Provenance:** guide `docs/impl-guides/pipeline-contract-remediation-artifact_pipeline_contract_plan_20260728.md@sha256:2d923d44…`; changes `b57ad55` (round 1), `9f04acb` (round 2), `070caf2` (round 3); verification — 445 tests OK, `ruff` clean, `mypy` clean (13 files), coverage 76.7% vs `fail_under=73`, `install.sh` exit 0, `lint --root .` complete.
- **Live/deployment boundary:** merged to local `main`, not pushed, not deployed.
- **Retrieval terms:** `ingest-proposal` items key; proposal root bootstrap marker; version-display repo root; expected base as round condition; postflight resolve window; finalization order late findings; `recorded_at` instant convention; attempt-integration concurrency

## Summary
- **Source guide:** `docs/impl-guides/pipeline-contract-remediation-artifact_pipeline_contract_plan_20260728.md`
- **Source review:** `docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md`
- **Toolkit version:** 1.23.0
- **Baseline tests:** 400 · **Final tests:** 445 (+45)
- **Branch coverage:** 76.7% against `fail_under=73`
- **Mutation score:** N/A — tier 2. **50 hand mutation probes across six workstreams, all caught.**
- **Total cards:** 9 | ✅ 9 | ❌ 0 | ⏸️ 0

## Results

| IMPL | Row | Title | Status | Files changed | New tests |
|---|---|---|---|---|---|
| 1 | 7 | Refuse a proposal that carries no items | ✅ | `lineage/cli.py`, `lineage/ingress.py`, `tests/…validation.py` | 8 |
| 2 | 2 | Point the version procedure at the repository root | ✅ | `references/version-display.md` | 0 |
| 3 | 3 | Separate the exclusion rule from this repository's example | ✅ | `start-impl/SKILL.md`, `tests/…routing_contract.py` | part of 27 |
| 4 | 6 | Mark a proposal-rooted graph | ✅ | `lineage/schema.py`, `references/lineage-v4.md`, `tests/…bootstrap.py` | 5 |
| 5 | 9 | Carry the clock repair and decide the stamping convention | ✅ | `lineage/model.py`, `lineage/ingress.py`, `tests/…hardening.py` | 4 |
| 6 | 1 | Raise the expected-base block to a round-correctness condition | ✅ | `start-impl/SKILL.md`, `tests/…routing_contract.py` | part of 27 |
| 7 | 4 | Say what the postflight actually is for start-impl | ✅ | `references/lineage-v4.md`, `start-impl/SKILL.md`, `tests/…routing_contract.py` | part of 27 |
| 8 | 8 | Reconcile the finalization order with its own collection deadline | ✅ | `references/lineage-v4.md`, `start-impl/SKILL.md`, `tests/…routing_contract.py` | part of 27 |
| 9 | 5 | Put the operator-proposal path in the description | ✅ | `impl-guide/SKILL.md` | 0 |

## Architectural changes

- **The proposal ingress refuses rather than reports success.** A missing item list, the `findings` key, and any unrecognized key each get their own reason and append nothing. The guard sits on the **source kind**, not the entry point, and the CLI whitelist is pinned against the handler's own source so the two cannot drift apart silently.
- **A root that observed no code carries a marker.** `proposal` is a `ROOT_BOOTSTRAP_SOURCE_KINDS` member, and `impl-guide` now instructs the caller to declare it at `GENESIS` — without that instruction the marker would never have appeared from the one path that creates such roots.
- **`recorded_at` has a stated meaning.** It is an instant, its offset must be true, `Z` means UTC and nothing else, and the procedure for meeting a head stamped in the future is written where a reader lands from the refusal code.
- **A rule and its example are now distinguishable** in `start-impl`'s exclusion section, with a second worked example for a project whose `docs/` is in scope.

## Deviations from plan

- **IMPL-7 chose route (a) and was not blocked.** The card allowed stopping if the resolver needed editing; the agent read it and argued both gates are individually correct, so the fix is the documented window rather than a third mode. Demonstrated four times this session: the postflight `resolve` returns `complete` when run after `attempt_progressed` and before the round's integration.
- **IMPL-5 rejected the card's framing after measuring it.** The card offered "make the pipeline write true UTC"; `utc_now()` is `datetime.now(UTC)` and always was, so that option was a no-op. Every skewed stamp on this ledger came from a hand-authored `--event` document.
- **Rounds 2's attempts were stranded and re-bound.** See finding 1 below.
- **Two receipts exist for round 2.** `artifact_pc_r2_integration_20260728` was registered before its integration was refused; it is unmutated, verifies `complete`, and was never used. `artifact_pc_r2_rebound_20260728` supersedes it.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Contract defect | medium | `lineage/projection_handlers.py` `_apply_integration` | The attempt-to-integration window is not concurrency-safe. `_apply_integration` requires the integration's `expected_head_set` to equal `current_refs` and, separately, to equal every attached attempt's own `expected_head_set`. Any other writer advancing the head between an attempt opening and its round integrating separates those two values permanently, and no value satisfies both. Reproduced this run: a concurrent session recorded a `manual_hotfix` between round 2's `attempt_started` and its integration, and both attempts became `INTEGRATION_ATTEMPT_HEAD_MISMATCH` forever. The work was merged and correct; only the binding was lost | Give an integration a way to bind an attempt whose opening head is an ancestor of `current_refs` through the recorded head chain, the way `ref_set_is_current_or_carried_forward` already does for observation and planning. Failing that, state in the contract that a concurrent head move strands every open attempt and name re-binding at the current head as the sanctioned recovery, so it is a procedure rather than an improvisation |
| 2 | Missing guard | medium | `lineage/model.py` `register_finalized_artifact`, `verify-artifact` | Mutating a registered artifact is detectable but nothing detects it. `verify-artifact` reports `ARTIFACT_BYTES_MUTATED` only when a human thinks to run it; no writer, no `lint` and no resolver checks that a registered document still matches its bound digest. Reproduced this run by the orchestrator editing a registered integration receipt: the mutation stood undetected until `verify-artifact` was run by hand, and nothing in the ordinary flow would have caught it | Have `lint` verify the bytes of every registered artifact whose document is present in the tree, reporting a warning rather than an error so a moved or absent file is not fatal. The digest is already on the graph and the path is already in `document_ref`, so the check costs a read per artifact and closes the gap between "detectable" and "detected" |
| 3 | Contract defect | medium | `lineage/cli.py` `run_ingest_review` | `run_ingest_review` reads past any unrecognized request key, exactly as `run_ingest_proposal` did before IMPL-1. A review request naming its list `items` instead of `findings` registers the artifact and the run and opens zero cases, returning `complete`. Unlike a proposal, an empty findings table is a legal review result, so the empty-list half must stay — but the unknown-key half is the same silent-loss defect and was left standing when IMPL-1 fixed its sibling | Apply IMPL-1's key whitelist to `run_ingest_review` without the empty-list refusal: reject an unrecognized key with a reason naming the expected one, and keep `findings: []` legal. The whitelist should be pinned against the handler's own source the way IMPL-1's is |
| 4 | Discoverability defect | low | `impl-verify/SKILL.md` frontmatter `description`, `legal-review/SKILL.md` frontmatter `description` | Two skills' descriptions under-describe a capability their body documents. `impl-verify` never mentions its detached-legacy assessment mode, which has its own preflight, its own delivery states and its own artifact naming. `legal-review` never mentions the self-delta re-run its two structurally parallel siblings, `ux-review` and `conversion-review`, both state verbatim in their own descriptions. Distinct from the routing failure IMPL-9 fixed: the trigger already reaches these skills, so nothing is unreachable — the operator simply cannot learn from the description what the skill will do | State both capabilities in the two descriptions, matching the wording the parallel skills already use for the self-delta case. Consider whether the toolkit wants a stated rule that a capability documented in a skill's body must appear in its `description`, since this is now the third instance |
| 5 | Process defect | low | `CLAUDE.md` Environment & Setup, `references/quality-feedback-loop.md` | The documented type-check command is ambiguous in a way that produces a false failure. `python3 -m mypy` honours `pyproject.toml`'s `files = ["lineage"]` and reports clean; `python3 -m mypy .` overrides that scope and surfaces roughly 98 pre-existing errors in `tests/`, which the gate deliberately excludes. An agent that adds a path or a flag positionally lands in the second form and reads a clean repository as broken. Hit by one workstream this run | Publish the exact invocation with no path argument in Environment & Setup, and say in one clause that adding a path overrides the configured scope. The same care already applied to `COVERAGE_FILE` and `--cache-dir` applies here |

## Suggested Memory Updates

Nothing personal was discovered that is not already recorded. `feedback_question_defaults` was load-bearing again — IMPL-5 rejected a card's own framing after measuring it rather than accepting the offered options.

## Follow-up
- `/impl-verify` on this guide with all eight attempts, the nine case IDs and the verified ref `sha256:44699a9c…`.
- The five findings above need a review to observe them before `/impl-guide` can plan them; finding 1 is the one that cost this run real work.
