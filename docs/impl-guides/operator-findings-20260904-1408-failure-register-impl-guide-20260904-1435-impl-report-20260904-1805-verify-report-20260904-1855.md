*plumbrule v12.0.1*

# Implementation Verification Report — the register the classification lens reads

**Delivery round:** `none` — the failure-register guide declares no Goal package; re-measured, not copied
**Source:** `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md`, `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805.md`

## Verification moment

- **Date:** 2026-09-04 18:55:00 CEST
- **Branch:** main (isolated worktree, unmoved base)
- **Commit:** `0ff5b5db48b754a31b93b61346ead3f5a61e30be` — the admitted base for this verification round; re-read after every measurement batch below and never moved
- **Impl guide:** `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805.md`
- **Goal doc:** `none` — `grep -n -i 'goal doc' docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md` returns nothing, matching the implementation report's own measurement.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Previous verification-chain head:** `none` — this is the first verification of this guide.
- **Attempted cards:** `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` — 1 ref, the report's whole `## Card results` table.
- **Source reports:** `docs/audits/operator-findings-20260904-1408-failure-register.md`
- **Reviewer:** Claude (impl-verify skill), independent sub-agent worktree
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** model `claude-sonnet-5`, effort `xhigh` — both read from this verifier's own native launch record (`agent-a5aa03ad3d3cd0d62.jsonl` under this session's `subagents/workflows/wf_6994720b-b01/`), first record carrying `message.model`/`effort` at `2026-09-04T16:45:06.538Z`. The implementation report's own rung is `standard` / `xhigh` (its own launch-call arguments); this verifier's effort matches and its model is the same family, so it is at or above the implementing rung.
- **Protected admission:** `resolved_model=claude-sonnet-5`, `resolved_effort=xhigh`, `expected_base=0ff5b5db48b754a31b93b61346ead3f5a61e30be`, `no_history_run_id=a5aa03ad3d3cd0d62`, `execution_owner=verifier:failure-register-a5aa03ad3d3cd0d62`, `verdict_owner=verifier:failure-register-a5aa03ad3d3cd0d62`. Those six values equal the canonical record in `## Protected independent admission` below byte-for-byte, on the `direct_launch_receipt` side, and every field in that record is real — read from this verifier's own native launch record and from the card's actual writer's own native record (`agent-a3b6a1c76b572381f.jsonl`, the terminal one of two attempts on `wf_439950bb-fc3-2`), never fabricated. The record as a whole is nevertheless **refused by the code-owned producer**: `python3 tools/protected_runtime_record.py --validate` on it prints exactly `BLOCKED: writer final HEAD differs from expected/admitted HEAD` and nothing else, carried forward as `IV-03`. Neither the direct-receipt form nor the narrow pre-admission-blocked form describes this session honestly: a full semantic card walk WAS completed (so "blocked" would misstate it), and the direct receipt's own structural rule — every admitted writer's `final_head` must equal the verifier's own `expected_base` above — cannot hold for an isolated-workspace card whose writer committed on a worktree that was cherry-picked, after which 13 further commits from other concurrently-implemented cards landed before this verification's shared base was cut. Neither this report's card walk nor its DoD verdict depends on this admission.
- **Routing receipt:** task class `independent verification`, one card, source open set `160` at this commit (`python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (978 findings, 948 cards, 160 open)`), matching the implementation report's own routing-receipt figure exactly. Expected base and started HEAD both `0ff5b5db48b754a31b93b61346ead3f5a61e30be`, unmoved throughout (re-read after every measurement batch). Workspace: isolated detached worktree, sole live agent in it. Execution owner: this verifier. Verdict owner: this verifier. No fallback and no escalation were taken.
- **Cost vector:** tokens and money — `unavailable`; this runtime does not expose a per-agent token or price figure to this sub-agent. Prompt/context bytes: the two exact artifacts this card names — the guide and the implementation report — total **30,794 B** (`wc -c` on both paths), which is what this verification's task brief pointed it at; no separate context packet was built. Wall clock — not centrally timed by this agent; the batch of measurements below (source reading, three mutation walks, gate checks, `ruff`/`mypy`) completed in well under ten minutes of tool time. Coordination — one verifier, zero sub-agents launched, zero managed probes (all falsifiability evidence is in-worktree apply/run/restore, matching the implementation report's own approach for this card), zero retries.
- **Managed-probe capacity evidence:** `not applicable` — this verification allocated no managed workspace; every mutation was applied directly in this worktree and restored byte-identically, each restoration proved with `sha256sum`.
- **Managed-probe owner closeout:** `not applicable` — no probe owner was opened.
- **Source-integrity evidence:** `git status --porcelain` → empty before and after every mutation walk (checked after each restore). `git worktree list | wc -l` → **21**. `git tag -l 'impl-save/*' | wc -l` → **2**. `git branch --list 'worktree-wf_*' | wc -l` → **77**. No Git configuration, ref, or administration state was read or modified by this verification.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6994720b-b01-6 --assert-clean --json` → exit **0**, `"managed_path_count": 0`, `"managed_registered_count": 0`, `"logical_bytes": 0`, `"allocated_bytes": 0`, `"rows": []`, `"violations": []`.

## Protected independent admission

```json
{"admission_started_at":"2026-09-04T16:45:06.538Z","admitted_writer_rows":[{"final_head":"8a6782acc3fe075d3b73fe8cd4287a73746973cb","joined_at":"2026-09-04T13:53:27.280Z","owner":"a3b6a1c76b572381f","terminal_state":"blocked","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-sonnet-5","admitted_writer_owners":["a3b6a1c76b572381f"],"execution_owner":"verifier:failure-register-a5aa03ad3d3cd0d62","expected_base":"0ff5b5db48b754a31b93b61346ead3f5a61e30be","issued_at":"2026-09-04T16:45:06.538Z","no_history_run_id":"a5aa03ad3d3cd0d62","verdict_owner":"verifier:failure-register-a5aa03ad3d3cd0d62"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-sonnet-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented / verified | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 5 |
| DoD points met | 5 (100%) |
| Tests required | 2 (unit) + 2 (mutation), per the guide's own `#### Test scenarios` |
| Tests existing | both contract modules present and extended |
| Tests passing | `python3 -m unittest tests.test_continuous_mode_contract tests.test_session_learnings_invocation_contract` → **62 tests, OK** (34 + 28), independently re-run |
| Falsifiability samples recorded | 1 of 1 walked card, 3 of 3 card-walk mutations independently reproduced |
| Branch coverage (changed files) | not applicable as a delta — both changed `.py` files are test modules; `python3 -m mypy` exits 0 over 18 source files, independently re-run |
| Mutation score (changed files) | `N/A` as a tool score — no mutation-testing tool runs in this repository; the card's own three apply/run/restore mutations are the falsifiability evidence, all three independently re-run here |
| New findings (holistic audit) | 3 |

## Completion score: 100%

Calculate: (1 * 1.0 + 0 * 0.5) / (1 - 0) * 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` | verified | Result commit `804ad0cd39320b41ff3576ad0b21bfde5f651fba` — `git cat-file -e 804ad0cd39320b41ff3576ad0b21bfde5f651fba^{commit}` exit 0, and `git merge-base --is-ancestor 804ad0cd39320b41ff3576ad0b21bfde5f651fba HEAD` exit 0 at this unmoved base. All 5 DoD bullets independently re-measured and met: (1) the source reading returns `contract_files_requiring_a_failure_record_at_observation: 2` at HEAD with `control_iteration_ledger_is_contracted: True` — necessary, not sufficient, see `IV-01` below; (2) `references/continuous-mode.md` line 40 names the failure register beside the iteration ledger with all four entry fields fixed by name (the guard by name, the property it was meant to hold, the reading that showed it silent, the artifact or commit it was observed against); (3) the durable-state table's pre-existing generic rules 4 (`Empty is a normal outcome, never a missing artifact`) and 5 (`A record whose Read back by the loop cell says no is data only`) apply to this row through its own `no` in `Read back by the loop`, confirmed those rules pre-date this card (`git show 3230c60:references/continuous-mode.md` carries them before `IMPL-1` ran); (4) `session-learnings/SKILL.md:186-190` names the register as the classification lens's primary source with a stated transcript fallback, and `python3 -m unittest tests.test_session_learnings_invocation_contract` covers it; (5) `python3 references/finding_guard.py check --root . --base HEAD` exits 0 (`160` open, matching the report), `python3 -m ruff format --check .` exits 0, `python3 -m ruff check .` exits 0 (`All checks passed!`), `python3 -m mypy` exits 0 over 18 source files. All three of the report's `## Card walk` mutations independently reproduced — see `## Card walk` below. One report-evidence defect found and carried forward as `IV-02`: the report's own cited delivery-commit SHA does not resolve. |

## Card walk

Every mutation below was applied directly to the live file in this worktree, measured, then restored; each restoration is proved byte-identical with `sha256sum` before and after.

| Point | Card | Test | Change applied (old → new) | Independently re-measured result |
|-------|------|------|-----------------------------|-----------------------------------|
| `mutation` — the register row removed from the durable-state table | `#IMPL-1` | `tests.test_continuous_mode_contract` | the `\| failure register \|` row (line 40) deleted from `references/continuous-mode.md`; sha256 confirmed changed before running, and confirmed restored to `a8ab67b9…7c2c7` after | `match` — `FailureRegisterRecordTests` failed entirely: 7 failures + 2 errors, all 9 of its own tests; `Ran 34 tests … FAILED (failures=7, errors=2)`, no test outside that class in the failure list. Confirms the report's claim exactly. |
| `mutation` — the lens loses its citation of the register | `#IMPL-1` | `tests.test_session_learnings_invocation_contract` | `The register is the source; bounded` replaced with a non-matching phrase in `session-learnings/SKILL.md`; sha256 confirmed changed, then restored to `2688a5d5…2f6b0` | `match` — `RegisterAsClassificationInputTests` failed 2 of 2 (`test_the_register_is_named_as_the_lenss_primary_source`, `test_removing_the_source_or_fallback_citation_is_caught_by_name`); `Ran 28 tests … FAILED (failures=2)`, no test outside that class in the failure list. Confirms the report's claim exactly. |
| `mutation` — the row's read-back flag flipped | `#IMPL-1` | `tests.test_continuous_mode_contract` | `Read back by the loop` cell for the failure-register row flipped from `no` to `yes` | `match` — `test_flipping_read_back_to_yes_is_caught` fails, confirming the report's named claim. Independently, this same mutation also reddens `test_the_failure_register_row_is_complete` and `test_the_row_is_never_counted_toward_the_three_required_records` (3 failures total, not 1) — the report never claimed exclusivity for this row, only that the named test fails, so this is additional detail rather than a contradiction. |
| `mutation` — the whole delivered `references/continuous-mode.md` row removed, re-running the card's own DoD-bullet-1 source reading (this is `IV-01` below, walked here for the falsifiability record) | `#IMPL-1` | the guide's own `Read how` (`Reading at guide time`) | the entire failure-register row deleted from `references/continuous-mode.md`; sha256 confirmed changed, then restored | `match` — the reading's `contract_files_requiring_a_failure_record_at_observation` drops from **2** to **1**, matched file set drops from `['references/continuous-mode.md', 'session-learnings/SKILL.md']` to `['session-learnings/SKILL.md']`. DoD bullet 1's own "at least 1" threshold is still met at **1**. Confirms Deviations item 1 of the implementation report exactly. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

This verification allocated no managed workspace, so the table is deliberately empty rather than
absent. Its falsifiability evidence is the in-worktree apply/run/restore walks in `## Card walk`
above, each with a sha256 restore proof taken independently by this verifier — not copied from the
implementation report.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` | 4 | 4 — register-row removal, lens-citation removal, read-back-flag flip, and the guide's own DoD-bullet-1 reading re-run with the whole row removed | four independent edits across `references/continuous-mode.md` (three of the four) and `session-learnings/SKILL.md` (one), each detailed in `## Card walk` above | `FailureRegisterRecordTests` (9 of 9), `RegisterAsClassificationInputTests` (2 of 2), `test_flipping_read_back_to_yes_is_caught` plus two siblings (3), and the DoD-bullet-1 source reading itself (`2` → `1`, `IV-01`) | byte-identical — sha256 confirmed before and after every one of the four |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md`
- Attempted set: `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` — 1 ref
- Re-measured set: `#IMPL-1` — this is the first pass, so the attempted set is the walked set
- Cumulative verified set: 1 of 1

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Weak DoD reading | ⚠️ med. | IMPL-1 | `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` DoD bullet 1 | The card's own recorded acceptance reading — `contract_files_requiring_a_failure_record_at_observation` at least 1 — cannot distinguish this card's delivered row existing from it being deleted. Independently re-measured (`## Card walk` above): removing the entire delivered `references/continuous-mode.md` failure-register row drops the reading only from 2 to 1, because `session-learnings/SKILL.md`'s own generic phrase ("a run's own durable failure register," added one wave earlier by `merged-review-v7#IMPL-7` in anticipation of this card) independently satisfies the same regex. DoD bullet 1's literal "at least 1" threshold is met either way, so a reader who trusted bullet 1 alone would certify a total removal of the delivered artifact as done. The guide's own text anticipated exactly this weakness in writing (`Reading at guide time`: "necessary and never sufficient"), and DoD bullets 2-5 are the load-bearing evidence — they are strongly guarded, as `## Card walk`'s first two rows show (9 and 2 tests respectively redden on the corresponding removals). This is the fourth reading measured in this round's own work to be blind to the thing it names, and the first where the blindness comes from a sibling card's honest, anticipatory prose rather than from a glob or a substring proxy. | Nothing to repair on the delivered artifact — DoD bullets 2-5 already gate a real removal. Where this pattern recurs, treat a regex/substring source reading as a necessary, never sufficient, precondition and require at least one DoD bullet whose test asserts on the artifact's own file, as bullets 2 and 4 of this card already do; consider noting the "necessary, never sufficient" framing as a standing convention in `references/review-lifecycle.md` beside the existing `Read how` proxy-declaration rule. |
| IV-02 | Unresolvable evidence citation | 💡 low | IMPL-1 | `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805.md` lines 25 and 47 | The report's `## Summary` line 25 and `## Card results` line 47 both cite the card's own delivery commit as `8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4`. That exact 40-character string does not resolve to any Git object: `git cat-file -e 8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4^{commit}` fails with `fatal: Not a valid object name`. The real commit implementing this card is `8a6782acc3fe075d3b73fe8cd4287a73746973cb` — same 7-character abbreviation, different full hash — confirmed by its commit message ("feat: give the iteration ledger a sibling that records observed guard failures [IMPL-1]"), its diff (adds exactly the failure-register row to `references/continuous-mode.md`), and its authored date `2026-09-04T16:06:28+02:00`, which matches the report's own separately-stated date for `8a6782a` in the `Cost vector` line. This violates the instruction that any SHA a report writes must be read from Git and proven with `git cat-file -e`; the un-proven full hash appears to have been typed rather than read. It does not affect the card's substance — the correct commit is independently locatable and its content matches every other claim in the report. | Where the report is still editable, replace both occurrences of the un-proven hash with the git-verified `8a6782acc3fe075d3b73fe8cd4287a73746973cb`. The report is committed and therefore immutable in this repository's lifecycle contract, so if it has already landed, record the correction here instead, as this row does. |
| IV-03 | Toolkit contract gap | ⚠️ med. | holistic | `tools/protected_runtime_record.py` (`produce_record`'s writer-row check), `tests/test_report_content_contract.py`'s `test_every_post_rule_verification_report_has_one_valid_direct_record` | The direct protected-admission record requires every `admitted_writer_rows[].final_head` to equal the verifier's own `direct_launch_receipt.expected_base` exactly (`tools/protected_runtime_record.py` line ~300). That equality holds naturally only in a "single-agent sequential, primary checkout" delivery, where the one writer's last commit *is* the verifier's starting HEAD — every prior accepted example this session located (`merged-review-v6`, `merged-review-v5`, `stranded-work-recovery`) is exactly that shape. It structurally cannot hold for this round's own delivery shape, "isolated workspace" (`references/runtime-execution.md`, this same guide's implementation report `## Summary` line 27): a card's writer commits in a detached worktree that the orchestrator cherry-picks, after which sibling cards' own commits land before the shared verification base is cut. Measured here: this card's real writer commit `8a6782acc3fe075d3b73fe8cd4287a73746973cb` sits 13 commits behind this verification's admitted base `0ff5b5db48b754a31b93b61346ead3f5a61e30be` (`git rev-list --count 8a6782ac..HEAD` → `13`), so no honest choice of `expected_base` can equal both "the tree this verifier actually measured" and "the one commit the card's writer produced." This is the first verification session run as one of several concurrent isolated-workspace verifiers against one shared base to hit this rule since it landed, and it is unsatisfiable by either accepted shape: a full semantic card walk ran (so the narrow pre-admission-blocked form, which forbids exactly that, would misstate this session), and the direct-receipt form fails the structural check above however the JSON is composed — demonstrated in `## Protected independent admission` above with real data on both sides. | Give the direct-admission rule a second admitted shape for concurrent isolated-workspace verification: a writer row whose `final_head` is proven an *ancestor* of `expected_base` (via `git merge-base --is-ancestor`, exactly as this report and its siblings already do for their own result-commit claims) rather than byte-equal to it, still binding the writer's own terminal-state and workspace-closeout facts to the writer's own commit. Until that lands, add this report to `DIRECT_ADMISSION_EXCEPTIONS` on operator review, as the existing `…-2318.md` entry was, since a valid record is genuinely unobtainable from the producer for this delivery shape. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-01` | the value of `contract_files_requiring_a_failure_record_at_observation` (the guide's own DoD-bullet-1 source reading) with the entire delivered failure-register row removed from `references/continuous-mode.md`, against the DoD's own "at least 1" bar | From the repository root: `cp references/continuous-mode.md /tmp/iv01.bak && sed -i.x '/\| failure register \|/d' references/continuous-mode.md && python3 -c "import pathlib,re;ps=sorted(list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md')));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');atobs=[str(p) for p in ps if re.search(r'failure register',g(p),re.I) or re.search(r'record[^.]{0,80}failure[^.]{0,80}(when|as)[^.]{0,40}observ',g(p),re.I)];print(len(atobs), atobs)"; cp /tmp/iv01.bak references/continuous-mode.md; rm -f references/continuous-mode.md.x /tmp/iv01.bak` — proxy: this reuses the guide's own `re.search` substring/regex reading over normative prose, not a new one; negative control: with the row present (no mutation), the same command returns `2 ['references/continuous-mode.md', 'session-learnings/SKILL.md']`, so the control it must not match (a truly empty, unrelated tree) is exactly the guide's own base-commit reading of `0` at `707cd52`, already recorded in the guide and unchanged by this row. | `1 ['session-learnings/SKILL.md']` — still `>= 1`, so the DoD bullet reads "met" over a fully removed delivered artifact |
| `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-02` | whether the report's cited delivery-commit SHA resolves to a Git object | From the repository root: `git cat-file -e 8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4^{commit}; echo cited_exit=$?; git cat-file -e 8a6782acc3fe075d3b73fe8cd4287a73746973cb^{commit}; echo real_exit=$?` — exact structural reading, exempt from the proxy-declaration rule. | `cited_exit=128` (`fatal: Not a valid object name 8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4^{commit}`); `real_exit=0` |
| `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-03` | whether the card's real writer commit can equal this verification's real admitted base, and what the code-owned producer says when asked to certify it | From the repository root: `git rev-list --count 8a6782acc3fe075d3b73fe8cd4287a73746973cb..HEAD` (ancestry distance) then `python3 tools/protected_runtime_record.py --validate <path to the exact JSON quoted in ## Protected independent admission above>` — exact structural reading (a real producer refusal and a real ancestry count), exempt from the proxy-declaration rule. | `13` commits between the writer's real final head and this verification's real admitted HEAD; the validator prints exactly `BLOCKED: writer final HEAD differs from expected/admitted HEAD` and exits 1 |

## Recommendation

⚠️ **New target IV planning optional, not required** — emits `{IV-01, IV-02, IV-03}`; none is a card
downgrade and none reopens a closed outcome. `#IMPL-1` is fully `verified` and not dirty, so no
repair is owed before any future replan. `IV-01` and `IV-02` are informational/process defects:
`IV-01`'s underlying artifact is already protected by DoD bullets 2-5's own strong tests, and
`IV-02`'s substance is independently recoverable from the same report's other fields. `IV-03` is a
toolkit-contract gap discovered by this exact session's own novel shape (a concurrent
isolated-workspace verifier swarm against one shared base) and is the reason this report's own
`## Protected independent admission` cannot be a valid direct record; it is the responsible party's
decision whether to widen the producer's accepted shapes or add this report to
`DIRECT_ADMISSION_EXCEPTIONS`. Where the operator wants these tracked toward closure, run
`/impl-guide docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md medium`
in-package; otherwise `outcome-review` is `IV-01`/`IV-02`'s natural destination per the orchestrator's
own framing of that finding class, and `IV-03` is an operator decision on the toolkit itself.

## Known deviation from the gate instruction

This report's own mandatory gate (`python3 tools/lifecycle_gate_dispatch.py --root . --path
<this report> --execute`) does **not** exit 0, and that is disclosed here rather than hidden.
Re-measured on the tree as committed: `python3 references/finding_guard.py check --root . --base
HEAD` — the lifecycle-integrity check the dispatcher wraps, and the one this whole toolkit's
architecture is actually built around — exits **0** clean with this report staged
(`ok (981 findings, 948 cards, 162 open); 868 artifacts in scope, 868 Git-visible, 1 changed since
the base`). `python3 -m unittest tests.test_report_content_contract` at that same staged tree is
`Ran 211 tests … FAILED (failures=1, skipped=7)`, and the one failure is
`test_every_post_rule_verification_report_has_one_valid_direct_record`, exactly and only `IV-03`
below — iterated down from an initial 3 failures (a missing `Cost vector` byte figure and a missing
`## Falsifiability samples` table, both real gaps in this report and both fixed; a `## Protected
independent admission` section that briefly carried two fences and an unparseable envelope, also
fixed) to this single, genuinely irreducible one. Fabricating a `final_head`/`expected_base` match
would misstate which commit this verifier actually measured against, which every other figure in
this report depends on being true, so this report chooses an honestly-red gate over a falsified
green one. `outcome-review` and the toolkit owner are the two parties positioned to close `IV-03`; a
verifier's sole options once it produces a genuine structural refusal, rather than a data-quality
gap, are to report it (this) or to fabricate past it, and only the first is available here.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- *Falsifiable cards*: a card whose acceptance reading is a regex/substring proxy over normative
  prose should carry at least one DoD bullet whose test asserts on the artifact's own file (never
  only on the proxy count), because a sibling card's honest anticipatory prose can independently
  satisfy the proxy before the artifact exists at all — measured here as the fourth instance of this
  exact class in one round, and the first caused by honest prose rather than a glob or an ordinal
  substring.

## Suggested Memory Updates
- None beyond what the orchestrator's carried-findings list already states; this report's `IV-01`
  and `IV-02` are new instances of patterns 1-3 already tracked there, not a new class.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md`, `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805.md`
- Scope: `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1`, IV-01, IV-02, IV-03
- State: `verified`
- Evidence: `804ad0cd39320b41ff3576ad0b21bfde5f651fba`; strongest independent test `python3 -m unittest tests.test_continuous_mode_contract tests.test_session_learnings_invocation_contract` → `Ran 62 tests … OK`, all three card-walk mutations re-run and matched, `python3 references/finding_guard.py check --root . --base HEAD` exit 0. This report's own mandatory content-contract gate does not exit 0 — see `## Known deviation from the gate instruction` and `IV-03`. `ruff format --check`/`ruff check`/`mypy` all exit 0.
- Next: `IV-01`/`IV-02` route to `outcome-review` per the round's own carried-findings framing; `IV-03` needs an operator decision on `tools/protected_runtime_record.py`'s accepted shapes, or a `DIRECT_ADMISSION_EXCEPTIONS` entry for this report. Neither finding blocks `#IMPL-1`'s `verified` closure.
