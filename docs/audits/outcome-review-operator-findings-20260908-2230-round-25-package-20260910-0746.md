*plumbrule v14.0.0*

# Outcome Review — operator findings 20260908-2230, the round-25 package

## Review moment

- **Date:** 2026-09-10 07:46:00 +0200
- **Branch:** `codex/review-cycle-r28`
- **Commit:** `2b4605940df8334e5436a76af78733d07377e81f` — docs: record round 28 independent verification progress
- **Source report:** `docs/audits/operator-findings-20260908-2230-round-25-package.md`
- **Closing report:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260910-0028.md`
- **Guide:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md` — the sole guide named by the closing report's five-field Handoff. Its only card maps `IMPL-1` to the source report's `OP-12`; no finding-to-card mapping was inferred from matching numbers.
- **Stable cycle tuple:** Goal doc `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`; First guide `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`; Parent cycle `docs/impl-guides/review-cycle-delivery-20260904-2130.md`.
- **Findings:** 12 in source — 1 measured, 11 excluded because this exact guide and closing report do not card or verify them.
- **Reviewer:** Codex (outcome-review skill), fresh no-history sub-agent with no implementation or verification history and no child agents.
- **Toolkit version:** 14.0.0
- **Protected admission:** `direct-protected-admission-v1` admitted; `resolved_model=gpt-5.6-sol`; `resolved_effort=ultra`; `expected_base=2b4605940df8334e5436a76af78733d07377e81f`; `no_history_run_id=01a089d0-d9a7-7b52-972c-fdcc92d636fb`; `execution_owner=outcome:round28-native`; `verdict_owner=verdict:round28-outcome-native`. Complete code-owned bytes are retained unchanged in `## Protected independent admission`.
- **Protected envelope:** task class `outcome measurement`; authority `final`; capability independent effect measurement; required and applied rung `gpt-5.6-sol` / `ultra`; start profile `default`; route fresh Codex no-history sub-agent, read-only in the target worktree; workspace mode frozen shared checkout with no mutation, managed probe, commit, stash, checkout, branch or reset; expected, started, recovered and current HEAD all `2b4605940df8334e5436a76af78733d07377e81f`; canonical cwd `/Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909`; worktree Git dir `/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/review-cycle-r28-20260909`; HEAD tree and index tree both `ac51655ce76815ee765b8b9324247db26b7ebcb0`; staged, tracked-worktree and untracked sets empty. Native launch evidence is `/Users/botmateusz/.codex/sessions/2026/09/10/rollout-2026-09-10T07-36-00-01a089d0-d9a7-7b52-972c-fdcc92d636fb.jsonl`. Writer evidence is the two admitted `worker-terminal-receipt-v1` rows in the canonical fence: owner `01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70`, no-op and clean at `46edbd4a598c9dc04d57913ed43e9635f5381113`; and owner `orchestrator:integration-r28`, normal and clean at this HEAD. Both joined before admission. Reviewer owners are distinct from both writers. Fallback and escalation: none.
- **Routing receipt:** the two source paths were supplied explicitly and read under `references/untrusted-content.md`. `python3 references/finding_guard.py open --root .` returned `open findings: 46 / 1205`, exit 0; none of this source report's twelve refs was in that global open set. Eligibility was then narrowed by the required exact guide/closing pairing: only `OP-12` maps to the guide's sole card and that card is `verified`; all other source refs are excluded below rather than borrowed from other closure chains. Admission used `/private/tmp/plumbrule-20260909-flow/collection-ready-outcome-final/collection.json`; the canonical record was produced into `/private/tmp/plumbrule-20260909-flow/outcome/protected-admission.json` and validated `valid`, exit 0. No fallback or escalation was exercised.
- **Concurrent-pair collisions:** `0 collisions`; `corpus: 0 concurrent pairs`; `shared-file arm: 0 pairs share a declared file`; `subject arm: 0 commits name two or more cards`. Step 6's exact recipe ran against the guide and `46edbd4a598c9dc04d57913ed43e9635f5381113..2b4605940df8334e5436a76af78733d07377e81f`, exit 0. The guide has one agent and one card, so both arms are structurally unable to fire. This result is not evidence that concurrent packing was exercised and found sound.
- **Settled D5 boundary:** the operator-confirmed D5 CI/auth/billing disposition was treated as settled. This review performed no CI, authorization or billing investigation.
- **Cost vector:** runtime usage is the final cumulative `total_token_usage` object read once from this run's own native `token_count` event at `2026-09-10T06:09:27.553Z`, ordinal 702: 9,872,468 input tokens, including 9,603,584 cached input tokens; 45,521 output tokens, including 23,751 reasoning output tokens; 9,917,989 total tokens. It is retained with its native path, timestamp, ordinal, thread ID and companion `last_token_usage` in `/private/tmp/plumbrule-20260909-flow/outcome/native-usage-proof.json`; cumulative objects were not summed. Spend is `unavailable`, not estimated. Wall clock from protected admission at `2026-09-10T05:36:02.647Z` to that freeze was about 33 min 25 s. Local work comprised one protocol digest verification and full protocol read; four admission-related processes (`admitted-state` 0.494 s, a diagnostic producer 0.357 s, the retained producer 0.347 s, validation 0.346 s), all exit 0; one open-set derivation, 6.779 s, exit 0; one verbatim source reading, one Step 6 reading and one Class-C admissibility assessment, each under 0.2 s and exit 0 where a command ran. There were 0 test suites, 0 builds, 0 mutations, 0 managed probes, 0 installs, 0 child launches, 0 retries, 0 refusals and 0 redundant whole-suite runs. **Prompt/context bytes:** prompt 27,458 UTF-8 B; context 26,979 B, the canonical prefix with SHA-256 `77c08cc77d933b8082de745d00adc523e7297b8699ff97c6a5657af43e034b5a`. The eight principal semantic artifacts opened on disk total 243,126 B; the native record was 6,065,823 B at the usage freeze.

## Protected independent admission

```json
{"admission_started_at":"2026-09-10T05:36:02.647Z","admitted_writer_rows":[{"final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","joined_at":"2026-09-09T23:26:14.327678+00:00","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-1"],"collector_status":"no-op","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"2b4605940df8334e5436a76af78733d07377e81f","joined_at":"2026-09-09T23:26:14.799663+00:00","owner":"orchestrator:integration-r28","terminal_receipt":{"actual_changed_paths":["docs/audits/operator-decisions-20260910-0025.md","docs/cycle-state/evidence/round-28/open-refs-25.json","docs/cycle-state/evidence/round-28/open-refs-26.json","docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md","docs/impl-guides/historical-direct-repair-reconciliation-verify-report-20260909-2303.md","docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md","docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260909-2303.md","docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260910-0028.md","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py","tests/test_codex_thread.py","tests/test_context_budget_rerecord.py","tests/test_continuous_mode_contract.py","tests/test_launch_preconditions.py","tests/test_report_content_contract.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py"],"cards":[],"collector_status":"normal","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"2b4605940df8334e5436a76af78733d07377e81f","owner":"orchestrator:integration-r28","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"ultra","accepted_model":"gpt-5.6-sol","admitted_writer_owners":["01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","orchestrator:integration-r28"],"execution_owner":"outcome:round28-native","expected_base":"2b4605940df8334e5436a76af78733d07377e81f","issued_at":"2026-09-10T05:36:02.647Z","no_history_run_id":"01a089d0-d9a7-7b52-972c-fdcc92d636fb","verdict_owner":"verdict:round28-outcome-native"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"ultra","verifier_resolved_model":"gpt-5.6-sol"}
```

## Measurable set

The source report's finding list, the current open set, this exact guide's card source, and this exact closing report's card outcome were reconciled in that order. Exactly one source finding is eligible.

| Source finding | Card | Outcome in the closing report |
|---|---|---|
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | verified |

## Original observation at HEAD

The original `OP-12` `Read how` was executed verbatim now from the repository root at the admitted HEAD. No value came from the guide, implementation report or closing report.

```text
$ python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tools import round_close as rc;b=chr(124);p=pathlib.Path('docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md');l=p.read_text().splitlines();s,e=rc._table_bounds(l,rc.LEDGER_HEADER,step='read');cell=lambda r:[c.strip() for c in r.strip().strip(b).split(b)];rows=[cell(r) for r in l[s+2:e]];nums=[int(cell(x)[0]) for x in l if x.startswith(b+' ') and cell(x) and cell(x)[0].isdigit()];print({'iters_in_the_first_table':[r[0] for r in rows],'newest_iter_in_the_file':max(nums)})"
{'iters_in_the_first_table': ['0', '1', '2', '3', '4', '5', '6', '13', '14', '15', '16', '17', '18', '19', '21', '22', '23', '24', '25', '26'], 'newest_iter_in_the_file': 26}
exit=0
```

The source report's immutable value at emission is:

```text
{'iters_in_the_first_table': ['0', '1', '2', '3', '4', '5', '6', '13', '14', '15', '16', '17', '18', '19', '21', '22', '23', '24'], 'newest_iter_in_the_file': 24}
```

The raw list changed because later rounds added iterations 25 and 26. The decision-bearing relation did not: the last iteration in the first table equals the newest iteration in the file both at emission (`24 == 24`) and now (`26 == 26`). The row already read nominal success before the repair and therefore could not supply the required forward half in which a correct repair changes the value and a revert restores it. The guide's behavioural throwaway-ledger reading does discriminate the implementation, but it is conformance evidence created after the source finding and cannot retroactively repair the source observable.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12` | C | the ledger row the status-display reader actually reads | first-table iterations ended at 24; newest iteration 24 | first-table iterations end at 26; newest iteration 26; decision relation remains equal | the exact `python3 -c` command and exit 0 in `## Original observation at HEAD` |

`OP-12` is Class C because its expected-effect row is inadmissible, not because the verified implementation failed. The card implemented and verified the split-register reader. The source row nonetheless had no value a third party could compare to determine that the repair caused the intended effect: both the pre-repair emission tree and current tree satisfy its apparent success relation. The frozen `OP-12` row remains immutable.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-01` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-02` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-03` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-04` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-05` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-06` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-07` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-08` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-09` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-10` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |
| `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-11` | this exact guide and closing report do not card or verify it | the guide contains only `IMPL-1`, sourced from `OP-12` |

One measured plus eleven excluded reconciles all twelve source refs exactly. None of the exclusions is a claim that the finding is globally open or unresolved; `finding_guard.py open` lists none of them. Their other closure or decision chains are outside this deliberately exact one-source/one-closing-report measurement.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | The source row already reported the nominal success relation at emission: the first table ended at iteration 24 and 24 was also the file's newest iteration. Current 26/26 is later ledger growth, not causal evidence for the split-register repair. The implementation conformed, but the immutable source finding carried no forward-discriminating effect claim. | Re-emit the `OP-12` subject in a new source finding whose own `Read how` has a legal prospective correction locus and is demonstrated on its emission tree, the named repair-produced tree, and the specified revert as baseline → different → baseline; or record an operator `rejected` decision. Merely adding prose or re-measuring the already repaired reader does not satisfy that route, and the committed `OP-12` row must not be edited. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01` | the `OP-12` successor source finding carries an admissible expected effect with a legal prospective correction locus | re-run this skill's Class-C admissibility check against the exact successor row; execute that row's own verbatim `Read how` at its emission tree, on the named repair-produced tree, and after its specified revert, and accept only exits 0 with values baseline → different → baseline | inadmissible — no successor row exists; the frozen `OP-12` reading already reported nominal success at emission |

A finding with no admissible expected effect is a defect of the finding under `references/review-lifecycle.md`. The correction locus for this row is a future re-emission, which is new and mutable before it is promoted; the committed `OP-12` artifact is baseline evidence only. Writing new prose does not repair the status-display reader and is not the expected outcome.

## Round-completion reading

Step 6's exact recipe ran from the repository root against the exact guide and supplied round range, exit 0:

```text
$ python3 <outcome-review Step 6 recipe> docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md 46edbd4a598c9dc04d57913ed43e9635f5381113..2b4605940df8334e5436a76af78733d07377e81f
0 collisions
corpus: 0 concurrent pairs
shared-file arm: 0 pairs share a declared file
subject arm: 0 commits name two or more cards
exit=0
```

The one-worker, one-card guide yields no concurrent pair. Both detection arms are structurally unable to fire, so the zero is a corpus boundary rather than a packing verdict.

## Retained command evidence

| Reading | Retained output | Exit | Elapsed |
|---|---|---|---|
| admitted state | `/private/tmp/plumbrule-20260909-flow/outcome/admitted-state.json` | 0 | 0.494 s |
| protected admission producer, canonical retained invocation | `/private/tmp/plumbrule-20260909-flow/outcome/protected-admission.json` | 0 | 0.347 s |
| protected admission validation | `valid` | 0 | 0.346 s |
| open set | `open findings: 46 / 1205` | 0 | 6.779 s |
| original `OP-12` observation | exact command and output above | 0 | under 0.2 s |
| Step 6 concurrent-pair reading | exact command and output above | 0 | under 0.2 s |

The protected producer was also run once diagnostically before its identical bytes were redirected to the retained file; that diagnostic invocation exited 0 in 0.357 s. It changed no repository state. No gate or suite was rerun over an unchanged tree.

The final frozen-checkout comparison is retained in `/private/tmp/plumbrule-20260909-flow/outcome/source-integrity-final.json`: HEAD, HEAD tree, index tree, empty status, 1,459 tracked paths, local and global configuration, absence of worktree-local configuration, refs, worktree inventory and Git dir all match admission. In particular, local config SHA-256 is `8eaeb80bf8932cd695567f6da4b40b2b03e348b560911d49dd5b41e00c7593d7`, global config SHA-256 `05afc326d61685e8c0f9bab960428db36968ad59596f6a11df393089811d3f02`, refs SHA-256 `b9e842139f090fa2f821ecbc90e422d70b8fc2ab63190bbc3512bdf11d6579ec`, and worktree inventory SHA-256 `b725c4acfecd0bd3160c32d4f5c69dfc3c64cf0c4caed72ddd6ac2aa593ef89d`.

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md`

## Handoff

- Source: `docs/audits/operator-findings-20260908-2230-round-25-package.md`, `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260910-0028.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: measured at admitted HEAD `2b4605940df8334e5436a76af78733d07377e81f`; the original `OP-12` `Read how` above returned the 26/26 relation, exit 0, against its immutable 24/24 value at emission; `python3 references/finding_guard.py open --root .` returned `open findings: 46 / 1205`, exit 0; the exact Step 6 reading returned a zero-sized concurrent corpus, exit 0; protected admission record `/private/tmp/plumbrule-20260909-flow/outcome/protected-admission.json` validated `valid`, exit 0. No value was copied from conformance evidence.
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md`
