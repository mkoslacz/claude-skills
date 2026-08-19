# Implementation Verification Report

**Delivery round:** 1 of 5

## Verification moment
- **Date:** 2026-08-19 23:41:16
- **Branch:** main
- **Commit:** `9956742a1028091c56e34ca9a4bcd6b95f1a9c15` — docs: the implementation report for the operator-experience package, plus the naming source and its guide
- **Impl guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-impl-report-20260819-2213.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
- **Parent cycle:** none — standalone goal
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24,IMPL-25,IMPL-26,IMPL-27,IMPL-28,IMPL-29}`
- **Source reports:** `docs/audits/operator-findings-20260819-1515-operator-experience.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** tier `high`, start profile `default`, model Opus 5 (`claude-opus-5`). The
  effort coordinate is **not separately resolvable in this session**: this is a single-agent
  `/impl-verify` invocation carrying no per-agent `effort` parameter, so per
  `references/runtime-execution.md` Step 2 the effort coordinate collapses to the orchestrating
  session's own session-wide value, which this session cannot enumerate. Recorded as unresolved by
  enumeration and named rather than guessed. The final implementing rung recorded in the
  implementation report is wave 3 `high` → Opus 5 at `xhigh` and wave 4 `high` → Opus 5 at the
  orchestrating session's effort; this verification's model coordinate is the same rung and never
  `economy`.
- **Managed-probe capacity evidence:** two serial batches under one verifier owner each.
  Limits both batches: `--max-live-owners 2`, `--max-managed-bytes 1000000000`,
  `--min-free-bytes 2000000000`.
  Conservative estimate/method (batch 1, verbatim from the admission JSON):
  `allocated_bytes 19959808`, `logical_bytes 17503529`, `lfs_bytes 0`, method
  `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead;
  repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths;
  $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case (four bytes per code
  point plus a byte-order mark) applied to 0 paths; 0 declared checkout filters neutralized per
  command (none), so every filtered path — a Git LFS pointer file included — materializes as its raw
  blob at exactly this size; sparse checkout enabled=False; 0 submodule entries counted as empty
  directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to
  filesystem allocation unit 4096`; `neutralized_filters: []`.
  Observed bytes — batch 1: managed allocated before `0` → after `19492864`, managed logical before
  `0` → after `17542022`, free before `11123105792` → after `11103424512`. Batch 2: free before
  `11052126208` → after `11032453120`, managed allocated after `19488768`.
  Live-owner concurrency: `live_owners_before: []` → `live_owners_after:
  ["verifier:operator-experience-20260819-2313"]` (batch 1) and
  `["verifier:operator-experience-20260819-2313-b"]` (batch 2) — one live owner at a time, never two.
  Result: admitted both times (`admitted: true`, `refusal_reason: null`); no refusal.
- **Managed-probe owner closeout:**
  `verifier:operator-experience-20260819-2313` →
  `{"clean": true, "lease_absent": true, "path": ".../verifier-e4eaf44e16d92144ac0687778b420f7a", "path_absent": true, "proof_error": null, "registration_absent": true}`;
  `verifier:operator-experience-20260819-2313-b` →
  `{"clean": true, "lease_absent": true, "path": ".../verifier-2c73d6dabecc3bda3734ec3c4dbb4850", "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** measured before the first batch and after the last, same commands
  both times. `git status --porcelain` → only this verifier's own untracked spec files during the
  run, empty after they were removed. Tracked bytes `git ls-files -z | xargs -0 wc -c | tail -1` →
  `17495740` before and after. Untracked count → `1` (the spec) before, `0` after. `git write-tree` →
  `ed2d567227d23566e27d00f598fe9464a08d1d18` before and after. `git rev-parse HEAD` →
  `9956742a1028091c56e34ca9a4bcd6b95f1a9c15` before and after. `git config --local --list | sort |
  shasum` → `9b3780be2bdf576a010141d8bbd231dd67029de2` before and after. `git show-ref | shasum` →
  `ae0a40c5260867daeac5ebbcbfd4f04a91870ca9`, `103` refs, before and after. `git worktree list | wc
  -l` → `28` before and `28` after (`29` only while a managed owner was live). `ls -1 .git | sort |
  shasum` → `1cb3014d779d4b9e9eeb7a1cf7366c88ed36bd9f` before and after. No Git administration was
  modified.
- **Final post-join global audit:**
  `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo . --assert-clean --json`
  → `"managed_registered_count":0`, `"managed_path_count":0`, `"logical_bytes":0`,
  `"allocated_bytes":0`, `"duplicate_owners":[]`, `"private_object_stores":[]`,
  `"registry_path_divergence":[]`, `"violations":[]`, exit `0`
  (timestamp `2026-08-19T21:41:09.119922+00:00`).

`<resolved-toolkit>` is `/Users/botmateusz/workspaces/claude/claude-skills` — resolved from the real
active installed skill path `/Users/botmateusz/.claude/skills/impl-verify`, whose `references`
symlink resolves there.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 29 |
| ✅ Implemented | 28 (96.6%) |
| ⚠️ Partial | 1 (3.4%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 154 |
| DoD points met | 153 (99.4%) |
| Tests required | 39 documented scenarios across 29 cards |
| Tests existing | 39 (100%) — every named suite exists and was executed |
| Tests passing | Python 1203 / 1203; Node 357 (353 pass / 0 fail / 4 skipped) |
| Falsifiability samples recorded | 29 of 29 walked cards |
| Branch coverage (changed files) | `references/finding_guard.py` 94%, `tools/*` 89%, `references/scratch_workspace.py` 84%, `references/review-cycle-phase-contract.py` 85% |
| Mutation score (changed files) | N/A — this toolkit runs revert/mutation probes instead; 18 were independently re-executed here |
| New findings (holistic audit) | 4 |

## Completion score: 98%

Calculate: (28 × 1.0 + 1 × 0.5) / (29 − 0) × 100 = 98.28%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-01` | verified | `8c02fd1`; `references/goal-loop.md:109` `## Adopt-in-place continuation for an attempted pre-Goal guide` with four preconditions and its remaining `BLOCKED` cases; `review-cycle/SKILL.md` `## Edge cases` names it |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-02` | verified | `8c02fd1`; `grep -c "no-history" review-cycle/SKILL.md references/runtime-execution.md` → `1`, `1`; the sequential fallback names the exclusion at `references/runtime-execution.md:238-241` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-03` | verified | `b6602e2`; `start-impl/SKILL.md` `## NEXT STEP` returns the handoff to an active parent `run`; `impl-verify/SKILL.md:34` refuses same-session under a parent run and keeps the standalone warning |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-04` | verified | `4c7d977`; the Mid-flight bullet covers "an unnamed but unambiguous in-session one", resolves and prints it, and asks only on more than one candidate |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-05` | verified | `8c02fd1`; `operator-brief/SKILL.md` 7,758 B — `docs/specs/` specification that mints no identity and creates no state, labelled `P1`/`P2` expansion accepted only by the operator, promotion to exactly one operator-findings report; probes `PROBE-06a`/`PROBE-06b` redden on its template and its three emission rules |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-06` | verified | `8c02fd1` + `9362135`; `operator-brief/SKILL.md` is the sole non-docs file carrying the fenced template; `review-cycle`, `impl-guide`, `references/review-cycle-change-entry.md` and `references/operator-intake-research.md` all point at it; four independent probes redden the moved contract |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-07` | verified | `4c7d977` + `2ca093d`; `toolkit-help/SKILL.md` 4,114 B derives from live `name:`/`description:` frontmatter and the lifecycle glossary, restates no description; `review-cycle/SKILL.md:37` meta-question line names `toolkit-help` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-08` | verified | `8f72029` + `2ca093d`; `references/review-lifecycle.md:36-50` carries a 13-row table covering all ten `FINDING_TOKEN` prefixes plus `IMPL-nn` as a card identity and `BC-n`/`HAND-nn` as non-identities |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-09` | verified | `8772d8d` + `3ab63cd`; README `## Skills` is one row per skill with a purpose clause — 27 of 27 installed skills named, derived check `missing=[]` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-10` | verified | `e05ac0b`; `docs/proposals/naming-and-namespace-20260819-1757.md` 34,206 B, four axes each with recommendation + rejected alternative + blast radius, availability checked against PyPI/npm primary sources with the date, `git log --diff-filter=R 9a7cef1..HEAD` empty |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-11` | verified | `6263ee0`; `guide-me/SKILL.md` 8,091 B — four labelled reasons a decision cannot be taken here, `Affects:` blast radius, one row per option with its cost, Step 3 does the doable half first, writes no decision row |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-12` | verified | `8772d8d`; `impl-guide/SKILL.md:321` `**Decision needed:**` — optional, carries the exact question, states that the card waits and fires the decision-needed-card gate |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-13` | verified | `e907a97`; `handover/SKILL.md` 11,196 B — `wip/{YYYYMMDD-HHMM}-{slug}`, paste-ready prompt carrying branch/base/open refs/in-flight artifact/gate block with the Node 22 precondition, exact-path staging, push only on request, `## Boundary — session-wrap-up runs first`, English recorded against `references/repo-language-policy.md` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-14` | verified | `8ea24e7`; `session-wrap-up/SKILL.md:303` stages exact paths, `:308-312` makes the push conditional citing both rules, `:299` carries the shared-tree rule |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-15` | verified | `ddaec5c` + `9362135`; `pragmatic-review/SKILL.md` 11,265 B and `references/pragmatic-review-areas.md` 6,158 B with nine areas; template carries `## Findings` and `## Expected effects`; existence observables and the "never adds" rule stated; `PROBE-15a` reddens three template guards |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-16` | verified | `ddaec5c`; `extended-code-review/SKILL.md:49-53` cites `references/pragmatic-review-areas.md` conditionally ("optional, off by default"); `review` family live cost 71,578 B against a 79,000 B ceiling — 7,422 B headroom |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-17` | verified | `1c14398`; `progress-status/SKILL.md` 9,029 B — one fixed five-level table (plan → wave → repair round → outcome round → cards) with `%`, unavailable rows carrying their reason and never a number, prefers `finding_guard.py`'s own derivation, writes no state |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-18` | verified | `8c02fd1`; `impl-guide/SKILL.md:317` `**Wave:**` in the card format, `start-impl/SKILL.md:389` and `impl-verify/SKILL.md:287` `**Delivery round:**`, and the third subcommand landed — `finding_guard.py cards` prints 483 rows plus a `cards: 483 / 392 verified` header, covered by five new tests including two in-process CLI assertions; four of five sampled assertions reddened |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-19` | partial | `8ea24e7`; Phase 3d exists and handles the absent skill gracefully, but it is written as a **genuine skill invocation** ("Present → invoke it once, terminal and unlooped… Run it a single time as one subordinate call"), which fires the card's fourth DoD point — and CLAUDE.md's "sole bounded orchestrator" sentence is byte-identical at `9a7cef1`, `8ea24e7` and HEAD, carrying no named second case for `session-wrap-up` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-20` | verified | `1b36a83`; `references/memory-schema.md:84-88` adds `### The shared vault — one bounded read`, +1,502 B measured (6,730 → 8,232 B), one file and a stated 40,000 B cap, silent skip without config, narrow proposal-only write path minting no identity; 11 skills reach it, and non-docs files naming `vault_root` went 2 → 6 |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-21` | verified | `1b36a83`; `memory-curate/SKILL.md` 7,759 B — `AI/Sessions/__index.md`, evidence-carrying proposals, deletion only on same-conversation confirmation with the exception written into `brain-memory/SKILL.md:247`, `## Trigger policy` plus the bounded due-check at `brain-memory/SKILL.md:189` that stops rather than curates |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-22` | verified | `1b36a83`; `brain-memory/SKILL.md` records the decision (keep single files, enforce consolidation) with its evidence, two measurable ceilings each with its exact command and its 2026-08-19 reading, and a consolidation pass; `grep -ci "consolidat"` → `4` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-23` | verified | `7e1d543`; `brain-memory/SKILL.md:57` reads `~46 KB (measured 2026-08-19)`; `grep -c "~23 KB"` → `0` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-24` | verified | `8ea24e7`; `session-wrap-up/SKILL.md:214-224` runs `doctor.sh --session-quality` in the same phase that writes the note, reports inline, blocks the phase on failure, and continues when the checker is absent |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-25` | verified | `002dc17`; `references/review-lifecycle.md:318` `### Re-measuring an aged ref` — input, two routes, "Nothing closes on age, and neither does this step", reuse of the finding's own `Read how`, invocation point named as where `open` derives the set |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-26` | verified | `4c7d977`; `review-cycle/SKILL.md:261` `bytes(guide) = wc -c on the current guide`, deferral rule at `:266`, and the explicit no-ceiling decision with its reason at `:267-268` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-27` | verified | `b6602e2`; `impl-verify/SKILL.md:281` `**No short form.** Report length is deliberate…` — absent at `9a7cef1`, present from `b6602e2`; no measurement removed from the procedure |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-28` | verified | `0bcdcac`; `tools/skill_payload_budget.py:37` `TARGET_BYTES = 33_000` with the four post-round sizes, the headroom rule arithmetic and the rejected alternative recorded immediately above it; `HARD_CAP_BYTES = 50_000` unchanged; all three documented regions read 33,000; `python3 tools/skill_payload_budget.py` exit `0`; `PROBE-28a` reddens `test_main_reports_the_exemption_and_fails_on_a_stale_entry` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-29` | verified | `3ab63cd` + `9362135`; 27 skills declared with `gaps`/`routing_gaps` reasons, 62 briefs / 60 single-owner / 24 Polish / 7 paraphrases / 7 known limits / 0 omissions / 0 false claims, `claim_threshold` still `0.5`, ceilings `review` 79,000 and `delivery` 111,000 with their arithmetic, and all three inventory regions plus CLAUDE.md's "27 discovered skills" prose current; `PROBE-29a`, `PROBE-29b2` and `PROBE-29c` all match |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-impl-report-20260819-2213.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md`
- Attempted set: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#{IMPL-01 … IMPL-29}` — all 29, verified equal to the guide's card set with no duplicate and no outside card
- Re-measured set: all 29 (first pass; every card walked, none abstained)
- Cumulative verified set: `IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05, IMPL-06, IMPL-07, IMPL-08, IMPL-09, IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27, IMPL-28, IMPL-29` (28 of 29)

### Contract validation before measuring any card

- The implementation report is committed at `9956742`, its `Source:` and `## Handoff` name the exact
  guide, and every one of its 29 `## Card results` refs resolves to that guide path — derived, not
  eyeballed: 29 rows, 29 unique IDs, one distinct path, `missing=[]`, `extra=[]`.
- Goal tuple agrees across guide, goal doc and implementation report: Goal doc
  `…-1526-goal.md`, First guide `…-1526.md`, Parent cycle `none — standalone goal`, severity floor
  `low`, start profile `default`.
- Attempted-card set is explicit, duplicate-free, contains no card outside the guide, and equals all
  29 initial target cards — the first-pass requirement.
- `Previous verification-chain head: none` is correct: `ls docs/impl-guides/ | grep
  operator-findings-20260819-1515-operator-experience` returns only the guide, its goal doc and this
  implementation report. No prior verification report exists for this guide.
- Git ancestry: `git merge-base --is-ancestor e48baf7 9956742` → true. The guide commit
  `e48baf7` (2026-08-19 15:33:48) precedes the implementation-report commit `9956742`
  (2026-08-19 22:54:40). Order was established from Git, not from filenames or prose.

---

## Probe results

Every row below is this verifier's own independent re-execution through the sole managed-probe CLI —
none is copied from the implementation report, which recorded zero probes because the guide specified
none. `Command` is the exact `run-probes` invocation; the spec file named in it was written by this
verifier as an untracked source file, declared through `--spec`, and removed afterwards (the
source-integrity evidence above proves the tree returned byte-identical). `Reddened` is each run's own
measured set difference.

Batch 1 command (all fifteen `PROBE-06*`/`PROBE-15*`/`PROBE-18*`/`PROBE-28a`/`PROBE-28b`/`PROBE-29*` rows):

```text
python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref 9956742a1028091c56e34ca9a4bcd6b95f1a9c15 --owner verifier:operator-experience-20260819-2313 --spec verify-probes.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json
```

Batch 2 command (`PROBE-18e2`, `PROBE-29b2`, `PROBE-28c`):

```text
python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref 9956742a1028091c56e34ca9a4bcd6b95f1a9c15 --owner verifier:operator-experience-20260819-2313-b --spec verify-probes-2.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json
```

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-06a` | `…-1526.md#IMPL-06` | `operator-brief/SKILL.md` | `# Operator findings — {short scope}` → `# Operator findings - {short scope}` | batch 1 | mismatch (superset) | `test_contract_mutations_redden_the_exact_named_set`, `test_the_source_report_template_has_exactly_one_non_docs_owner` |
| `PROBE-06b` | `…-1526.md#IMPL-06` | `operator-brief/SKILL.md` | `five-field \`## Handoff\`. Repository prose is English` → `five-field \`## Handover\`. …` | batch 1 | match | `test_the_owner_keeps_the_three_emission_rules_and_the_route_keeps_its_five` |
| `PROBE-06c` | `…-1526.md#IMPL-06` | `review-cycle/SKILL.md` | `Before planning, author the source report with \`operator-brief\`, which owns the` → `Before planning, write the source report with …` | batch 1 | mismatch (different set) | `test_contract_mutations_redden_the_exact_named_set`, `test_cycle_plan_preserves_the_explicit_runtime_profile_on_every_plan`, `test_the_direct_entry_runs_by_default_and_plan_only_stops_before_impl` |
| `PROBE-06d` | `…-1526.md#IMPL-06` | `tests/fixtures/skill-behaviour/families.json` | `"review-cycle": "Emits no source report of its own` → `"review-cyclex": …` | batch 1 | match | `test_review_cycle_delegates_emission_and_is_a_recorded_delivery_gap` |
| `PROBE-15a` | `…-1526.md#IMPL-15` | `pragmatic-review/SKILL.md` | template `## Expected effects` → `## Expected outcomes` | batch 1 | mismatch (superset) | `test_dropping_one_expected_effect_row_reddens_every_template`, `test_every_findings_and_effects_table_has_a_separator_row`, `test_every_template_pairs_each_finding_row_with_an_expected_effect` |
| `PROBE-18a` | `…-1526.md#IMPL-18` | `references/finding_guard.py` | `state = "verified"` → `state = "closed"` (in `card_states`) | batch 1 | mismatch (superset) | `test_both_listings_read_one_card_evidence_derivation`, `test_card_states_carry_the_optimistic_union_and_its_raw_readings`, `test_the_cards_command_prints_one_row_per_card` |
| `PROBE-18b` | `…-1526.md#IMPL-18` | `references/finding_guard.py` | `state = "verification open"` → `state = "verification pending"` | batch 1 | mismatch (superset) | `test_card_states_separate_unattempted_from_unverified`, `test_the_cards_command_prints_one_row_per_card` |
| `PROBE-18c` | `…-1526.md#IMPL-18` | `references/finding_guard.py` | `print(f"cards: {len(rows)} / {closed} verified")` → `… {closed} done")` | batch 1 | match | `test_the_cards_command_needs_no_base_and_ships_as_an_entry_point`, `test_the_cards_command_prints_one_row_per_card` |
| `PROBE-18d` | `…-1526.md#IMPL-18` | `references/finding_guard.py` | `print("&#124; Card &#124; Outcome &#124; Attempted &#124; Verified &#124;")` → `… State …` | batch 1 | match | `test_the_cards_command_prints_one_row_per_card` |
| `PROBE-18e` | `…-1526.md#IMPL-18` | `references/finding_guard.py` | `elif args.command == "check":` → `elif args.command in ("check", "cards"):` | batch 1 | mismatch (empty) | — |
| `PROBE-18e2` | `…-1526.md#IMPL-18` | `references/finding_guard.py` | same payload, freshly measured baseline | batch 2 | mismatch (empty) | — |
| `PROBE-28a` | `…-1526.md#IMPL-28` | `tools/skill_payload_budget.py` | `TARGET_BYTES = 33_000` → `TARGET_BYTES = 30_000` | batch 1 | mismatch (different set) | `test_main_reports_the_exemption_and_fails_on_a_stale_entry` |
| `PROBE-28b` | `…-1526.md#IMPL-28` | `tools/skill_payload_budget.py` | `TARGET_BYTES = 33_000` → `TARGET_BYTES = 30_000` | batch 1 | mismatch (empty) | — |
| `PROBE-28c` | `…-1526.md#IMPL-28` | `CLAUDE.md` | `` `SKILL.md` target: 33,000 bytes `` → `` `SKILL.md` target: 30,000 bytes `` | batch 2 | green-control | — |
| `PROBE-29a` | `…-1526.md#IMPL-29` | `tests/fixtures/skill-behaviour/families.json` | drop `"handover",` from `memory.skills` | batch 1 | match | `test_every_family_and_every_installed_skill_is_accounted_for` |
| `PROBE-29b` | `…-1526.md#IMPL-29` | `README.md` | `` &#124; Context &#124; `handover` &#124; … `` → `` `handoverx` `` | batch 1 | mismatch (empty) | — |
| `PROBE-29b2` | `…-1526.md#IMPL-29` | `README.md` | the whole `` `handover` `` row deleted | batch 2 | match | `test_every_discovered_skill_is_named_in_each_documents_inventory_region` |
| `PROBE-29c` | `…-1526.md#IMPL-29` | `tests/fixtures/skill-behaviour/routing-briefs.json` | `"single_owner_briefs": 60,` → `59,` | batch 1 | match | `test_recorded_routing_measurement_equals_the_live_corpus` |

Reading the four non-matching verdicts, because "mismatch" here never means "the assertion cannot
fail":

- `PROBE-06a`, `PROBE-15a`, `PROBE-18a`, `PROBE-18b` reddened a **superset** of the prediction. The
  sampled assertion moved in every one of them; the prediction was merely incomplete. `PROBE-06c`
  reddened three real assertions, one of them the sliced-region contract, without the specific test
  named — the mutation is observed, by a different guard than predicted.
- `PROBE-29b` (empty) is a **badly chosen mutation**, not an inert guard:
  `test_every_discovered_skill_is_named_in_each_documents_inventory_region` computes `missing = {name
  for name in skills if name not in region}`, a substring test, and `handoverx` still contains
  `handover`. `PROBE-29b2` deleted the row instead and matched exactly, so IMPL-29's inventory guard
  is falsifiable. Worth knowing, not worth a finding: a real rename moves the directory name too, so
  only a superstring slips.
- `PROBE-28b` (empty) is a **real inert result** and the evidence behind `IV-03`, confirmed by
  `PROBE-28c`'s declared green control across 239 tests in four modules.
- `PROBE-18e`/`PROBE-18e2` (empty, twice, once with an inherited and once with a freshly measured
  baseline) are **not** evidence about the assertion. The same mutation applied outside the managed
  child is plainly observable — reproduced here by copying `references/finding_guard.py` to a scratch
  path, applying the byte-exact payload and running `python3 <scratch>/fg.py cards --root <non-Git
  root>`, which prints `warning: no Git HEAD to compare with; the immutability and Handoff guards
  were skipped` on stderr, exactly the string `assertNotIn` forbids. The child cannot reproduce it
  because `references/scratch_workspace.py:3627` sets `child_temp = worktree /
  ".scratch-child-tmp"` and `:3637` exports it as the child's `TMPDIR`, so every
  `tempfile.TemporaryDirectory()` a probed test creates lands **inside a Git work tree** and
  `_default_base` resolves instead of warning. That is `IV-04`.

## Falsifiability samples

`A` counts each card's new or changed assertion statements, derived per card from its own commits
with `git show <commit> --format= --unified=0 -- tests/*.py | grep -cE '^\+[[:space:]]*(self\.assert|assert )'`.
Twenty-four cards changed no assertion at all and carry a recorded zero.

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `…-1526.md#IMPL-01` | 0 | 0 — documentation-only card (`references/goal-loop.md`, `review-cycle/SKILL.md`); it changed no assertion | — | — | — |
| `…-1526.md#IMPL-02` | 0 | 0 — documentation-only card (`review-cycle/SKILL.md`, `references/runtime-execution.md`) | — | — | — |
| `…-1526.md#IMPL-03` | 0 | 0 — documentation-only card (`start-impl/SKILL.md`, `impl-verify/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-04` | 0 | 0 — documentation-only card (`review-cycle/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-05` | 0 | 0 — new skill file only; its assertions are IMPL-06's, and `PROBE-06a`/`PROBE-06b` mutate this card's file | — | — | — |
| `…-1526.md#IMPL-06` | 11 | 4 — `test_the_source_report_template_has_exactly_one_non_docs_owner`, `test_the_owner_keeps_the_three_emission_rules_and_the_route_keeps_its_five` (×2 subjects), `test_review_cycle_delegates_emission_and_is_a_recorded_delivery_gap` | four byte-exact product changes: the template heading in `operator-brief/SKILL.md`, its `## Handoff` emission rule, `review-cycle`'s pointer sentence, and the `review-cycle` key in `delivery.gaps` — see `PROBE-06a`–`PROBE-06d` | all four reddened; `PROBE-06a`/`PROBE-06c` reddened a superset including the sliced-region contract | byte-identical |
| `…-1526.md#IMPL-07` | 0 | 0 — new skill file plus a one-clause pointer; no assertion changed | — | — | — |
| `…-1526.md#IMPL-08` | 0 | 0 — documentation-only card (`references/review-lifecycle.md`) | — | — | — |
| `…-1526.md#IMPL-09` | 0 | 0 — documentation-only card (`README.md`); `PROBE-29b2` exercises the guard that reads this region | — | — | — |
| `…-1526.md#IMPL-10` | 0 | 0 — a proposal document under `docs/proposals/`, deliberately outside every guarded tree | — | — | — |
| `…-1526.md#IMPL-11` | 0 | 0 — new skill file only | — | — | — |
| `…-1526.md#IMPL-12` | 0 | 0 — documentation-only card (`impl-guide/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-13` | 0 | 0 — new skill file only | — | — | — |
| `…-1526.md#IMPL-14` | 0 | 0 — documentation-only card (`session-wrap-up/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-15` | 1 | 1 — the `TEMPLATE_SUBSTITUTIONS` entry that puts `pragmatic-review`'s documented template under the findings/effects sweep | `pragmatic-review/SKILL.md` template `## Expected effects` → `## Expected outcomes` | `test_dropping_one_expected_effect_row_reddens_every_template`, `test_every_findings_and_effects_table_has_a_separator_row`, `test_every_template_pairs_each_finding_row_with_an_expected_effect` | byte-identical |
| `…-1526.md#IMPL-16` | 0 | 0 — documentation-only card (`extended-code-review/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-17` | 0 | 0 — new skill file only | — | — | — |
| `…-1526.md#IMPL-18` | 24 | 5 — the union reading, the unattempted/unverified split, the `cards:` summary line, the table header, and the base-free stderr assertion | see `PROBE-18a`–`PROBE-18e2` | 4 of 5 reddened; the fifth is unmeasurable in the managed child (`IV-04`) | byte-identical |
| `…-1526.md#IMPL-19` | 0 | 0 — documentation-only card (`session-wrap-up/SKILL.md`); nothing to mutate | — | — | — |
| `…-1526.md#IMPL-20` | 0 | 0 — documentation-only card (`references/memory-schema.md`) | — | — | — |
| `…-1526.md#IMPL-21` | 0 | 0 — new skill file plus a trigger clause | — | — | — |
| `…-1526.md#IMPL-22` | 0 | 0 — documentation-only card (`brain-memory/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-23` | 0 | 0 — documentation-only card (`brain-memory/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-24` | 0 | 0 — documentation-only card (`session-wrap-up/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-25` | 0 | 0 — documentation-only card (`references/review-lifecycle.md`) | — | — | — |
| `…-1526.md#IMPL-26` | 0 | 0 — documentation-only card (`review-cycle/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-27` | 0 | 0 — documentation-only card (`impl-verify/SKILL.md`) | — | — | — |
| `…-1526.md#IMPL-28` | 2 | 2 — the `TARGET_BYTES`-derived synthetic exemption figure and the `TARGET_BYTES`-derived per-file claim pattern | `TARGET_BYTES = 33_000` → `30_000`, run against both modules | `test_main_reports_the_exemption_and_fails_on_a_stale_entry`; **nothing** in `tests.test_skill_behaviour` — see `IV-03` | byte-identical |
| `…-1526.md#IMPL-29` | 8 | 3 — the delivery-maximum assertion's fixture, the installed-skill accounting, and the recorded routing measurement | see `PROBE-29a`, `PROBE-29b`/`PROBE-29b2`, `PROBE-29c` | all three reddened (the first `README.md` mutation was a superstring and was re-run as a deletion) | byte-identical |

Restoration is proved for the whole set, not per row: `git write-tree` reads
`ed2d567227d23566e27d00f598fe9464a08d1d18` and tracked bytes read `17495740` both before the first
batch and after the last, with `git status --porcelain` empty and every managed owner closing out
`clean: true, path_absent: true, registration_absent: true`.

---

## Per-card verification

### IMPL-1 — Continuation route for an attempted guide with no Goal tuple ✅

**Status:** `references/goal-loop.md` gained a named non-`BLOCKED` adopt-in-place route, and `review-cycle` points at it from the place an orchestrator reads.

**DoD checklist:**
- [x] Non-`BLOCKED` continuation with preconditions and remaining refusals — `references/goal-loop.md:109`, four numbered preconditions and "stay `BLOCKED` otherwise"
- [x] `review-cycle/SKILL.md` `## Edge cases` names the route — the bullet "**An attempted guide with no Goal tuple.**", citing `references/goal-loop.md` rather than restating it
- [x] Mints no successor guide and edits no committed artifact — "Mint no successor guide and edit no committed artifact"; `git diff --name-status 9a7cef1..0bcdcac` modifies no file under `docs/`
- [x] `finding_guard.py check --root . --base HEAD` passes
- [x] Existing tests pass

**Tests:** Integration ✅ — `tests/test_goal_loop_contract.py` green inside the 1203-test run; the second-generation mismatch refusal survives verbatim in the new section.

**Edge cases:** ✅ two candidate guides → `BLOCKED` (precondition 1); ✅ disagreeing goal-doc → `BLOCKED` (precondition 4); ✅ unreplayable chain → `BLOCKED` (precondition 2).

**Architecture:** ✅ the contract lives in the shared reference, the skill carries a pointer — the split this repository uses everywhere else.

---

### IMPL-2 — Name the no-history dispatch where the orchestrator reads it ✅

**Status:** Both files name the launched no-history executor, and the sequential fallback now excludes independent measurement instead of silently permitting it.

**DoD checklist:**
- [x] `grep -c "no-history" review-cycle/SKILL.md references/runtime-execution.md` → `1` and `1`, both non-zero
- [x] The sequential fallback names the exclusion explicitly — `references/runtime-execution.md:238-241`: "It covers **implementation waves only**. It never covers `/impl-verify`, `/outcome-review`, or `/redo-code-review` … the run ends `BLOCKED` rather than measuring inline."
- [x] `review-cycle/SKILL.md` stays within the payload target — 29,666 B against 33,000 B
- [x] `python3 tools/skill_payload_budget.py` passes — exit `0`
- [x] Existing tests pass

**Tests:** Integration ✅ — `tests/test_runtime_execution_contract.py` and `tests/test_skill_behaviour.py` green.

**Edge cases:** ✅ a runtime with no sub-agent call ends `BLOCKED`, stated in the added clause; ✅ the `delivery` family holds at 111,000 B with 9,594 B of live headroom.

**Architecture:** ✅ the pointer, not the copy — `review-cycle` cites `references/goal-loop.md` for the contract, as the card asked.

---

### IMPL-3 — Parent-run branch on both leaf terminal instructions ✅

**Status:** `start-impl` returns the handoff to an active parent instead of stalling on a suggestion; `impl-verify` refuses same-session under a parent run instead of warning and proceeding.

**DoD checklist:**
- [x] Both terminal sections branch on an active Review Cycle `run` — `start-impl/SKILL.md` `## NEXT STEP` and `impl-verify/SKILL.md:34`
- [x] `impl-verify` refuses rather than warns under a parent run — "Under an active Review Cycle `run`, same-session refuses instead: warn-and-proceed would weaken the independence it needs."
- [x] Standalone behaviour unchanged and still documented — both keep the standalone sentence
- [x] Existing tests pass

**Tests:** Integration ✅ — `tests/test_launch_preconditions.py` and the skill-behaviour sweep green.

**Edge cases:** ✅ a session that cannot tell whether it has a parent defaults to the standalone wording; neither branch infers a parent, both read the parent's declared state.

**Notes:** Both files were edited again after `0bcdcac` by the falsifiable-card-contract delivery (`c88a555..9612b70`). I re-read both at HEAD: this card's clauses survive that round intact.

---

### IMPL-4 — Mid-flight continuation without a named path ✅

**Status:** The Mid-flight bullet now covers the unnamed but unambiguous in-session artifact.

**DoD checklist:**
- [x] The bullet covers the path-free case and states resolve-then-print — "A named guide/report, **or an unnamed but unambiguous in-session one**, defaults to `delivery run`; resolve and print an unnamed one, then replay it…"
- [x] Ambiguity still asks — "Ask only when more than one candidate exists; it is not source data."
- [x] `python3 tools/skill_payload_budget.py` passes
- [x] Existing tests pass

**Tests:** Integration ✅ — `IMPL-29` added the matching brief; the routing sweep is green and the fixture records the mid-flight brief among its 62.

**Edge cases:** ✅ two guides in one session → ask; file time is still refused as authority.

---

### IMPL-5 — `operator-brief`, the specification-authoring skill ✅

**Status:** A new 7,758 B skill owning a reviewable non-lifecycle specification and a labelled expansion mechanism.

**DoD checklist:**
- [x] Frontmatter, `references -> ../references` symlink (tracked), one `references/version-display.md` citation naming its own target ("the `**Toolkit version:**` line of the specification document this skill writes")
- [x] Reviewable, editable specification explicitly not a lifecycle artifact, adding no state store — `## The specification is not a lifecycle artifact`: no finding ID, no `## Findings`/`## Expected effects`/`## Handoff`/`## Finding decisions`, "no ledger, sidecar, receipt, registry, or index", iteration is ordinary editing
- [x] Labelled expansion and how a proposal is accepted, without repealing the fidelity prohibitions — `## Labelled expansion`, `P1`/`P2` numbering with a mandatory cost, "A proposal is accepted only by the operator saying so in the conversation", and `references/operator-intake-research.md` consumed rather than restated
- [x] Promotion to exactly one operator-findings report — `## Promotion`, "only into **exactly one** `docs/audits/operator-findings-YYYYMMDD-HHMM-{short-scope}.md`", then the lossless check and commit, immutable thereafter
- [x] Does not edit `tests/fixtures/**` — commit `8c02fd1` touches zero fixture files
- [x] `git add operator-brief/` before the gates — both `operator-brief/SKILL.md` and `operator-brief/references` are tracked

**Tests:** Unit ✅ — the documented template carries `## Findings` and `## Expected effects` and passes the paired sweep. Integration ✅ — `tests/test_lightweight_contract.py` materialises the moved template; `PROBE-06a` and `PROBE-06b` prove both halves of that ownership can be reddened.

**Edge cases:** ✅ no-expansion operator gets an empty `## Proposed (not asked for)` that says so ("never a missing section, which reads as 'nothing occurred to me'"); ✅ an unpromoted specification stays a specification; ✅ two specifications for one target are allowed.

**Architecture:** ✅ the new skill sits outside the guarded directories and adds nothing the graph reads.

---

### IMPL-6 — One owner for the source-report contract ✅

**Status:** The operator-findings paragraph and its fenced template moved to `operator-brief`; four other files now point at it.

**DoD checklist:**
- [x] Exactly one non-docs file spells the template; the others point at it — derived over the tracked non-docs corpus: `operator-brief/SKILL.md` alone carries `# Operator findings — {short scope}`; `review-cycle/SKILL.md:144`, `impl-guide/SKILL.md:137`, `references/review-cycle-change-entry.md:47` and `references/operator-intake-research.md:18` all name `operator-brief` instead. (`references/prototype-implementation-package.md` names a *different* report shape, `-prototype-package.md`, and was never this template.)
- [x] `review-cycle` keeps dispatch, execution mode, safety, scope and the pause boundary — the boundary sentence is intact at `review-cycle/SKILL.md:149-150`
- [x] The sliced region and both mutation probes updated, not deleted — `tests/test_review_cycle_change_brief_contract.py` retargets them; `test_contract_mutations_redden_the_exact_named_set` still runs its own named probes, and `PROBE-06a`/`PROBE-06c` reddened it
- [x] `TEMPLATE_SUBSTITUTIONS` still materialises the template at its new home
- [x] `python3 tools/skill_payload_budget.py` passes and `review-cycle/SKILL.md` shrank — 29,666 B at HEAD
- [x] Full Python suite green — 1203 tests, `OK`

**Tests:** Unit ✅. Integration ✅.

**Edge cases:** ✅ both mutation probes were retargeted rather than left pointing at vanished payloads — proved by the fact that the probe-carrying test is itself reddenable (`PROBE-06a`, `PROBE-06c`); ✅ the `delivery` family was re-measured by `IMPL-29` rather than assumed.

**Notes:** The integrator's `9362135` resolved the one real design conflict this card created — `review-cycle` no longer emits, so it moved from `delivery.evidence_skills` to `gaps`, and `test_review_cycle_is_an_evidence_emitter_not_a_delivery_gap` was **rewritten** to assert the new truth under a name that states it, not deleted. `PROBE-06d` confirms the replacement assertion is live and reddenable. That is the right resolution: restoring a Handoff to `review-cycle` would have undone the deduplication the card exists to achieve.

---

### IMPL-7 — `toolkit-help`, documentation and answers ✅

**Status:** A 4,114 B skill that derives every answer at runtime and carries no inventory of its own.

**DoD checklist:**
- [x] Frontmatter, symlink and version-display citation naming its target ("state it at the start of the answer")
- [x] Derives skill purpose from frontmatter at runtime and restates no description — `## Derive, never restate`, step 1 resolves its own installed root, step 2 answers "from it directly — name plus its own responsibility clause, never a paraphrase"
- [x] Answers OP/IV/EFF/CR/LCR/IMPL by reading the glossary rather than carrying a copy — step 4 reads `references/review-lifecycle.md`'s canonical-rows table
- [x] `review-cycle`'s meta-question line names a destination — `review-cycle/SKILL.md:37`: "a meta-question starts no delivery — see `toolkit-help`"
- [x] Does not edit `tests/fixtures/**` — `4c7d977` and `2ca093d` touch zero fixture files
- [x] `git add toolkit-help/` — both files tracked

**Tests:** Integration ✅ — the reference-existence and version-display sweeps cover the new file automatically and are green.

**Edge cases:** ✅ a skill added later is picked up with no edit here (nothing is cached); ✅ a missing glossary degrades to naming where the vocabulary lives rather than inventing a definition.

**Notes:** The integrator's `2ca093d` added the `references/untrusted-content.md` citation this skill's own guide checklist never asked for — a real gap in that checklist, correctly caught late rather than shipped. `toolkit-help` is also the one installed skill the untrusted-content predicate does not obligate, and that exclusion is recorded as a self-invalidating `UNOBLIGATED_EXCLUSIONS` entry in `tests/test_skill_behaviour.py:2981` with its reason — checked, and correct: the skill reads only operator-authored configuration, and it cites the boundary anyway.

---

### IMPL-8 — Finding-class glossary in the lifecycle contract ✅

**Status:** `## Canonical rows` now carries a 13-row table derived from `FINDING_TOKEN`.

**DoD checklist:**
- [x] Every prefix in `FINDING_TOKEN` has a row with an expansion and an emitting skill — `FINDING_TOKEN = r"(?:CR|LCR|PR|UX|CONV|LEG|VAULT|IV|OP|EFF)-\d+"` (10 prefixes) against 10 rows plus three contrast rows
- [x] `IMPL` shown as a card identity, not a finding class — "no — `CARD_TOKEN`, a card identity, not a finding"
- [x] `BC-n` and `HAND-nn` named as non-identities — "no — not a finding identity" and "no — deliberately outside `FINDING_TOKEN`…"
- [x] Added bytes measured against the families reading this file, and recorded — the agent measured +1,557 B, named the breach of the `delivery` ceiling to the byte and refused to absorb it; `IMPL-29` then re-floored `review` to 79,000 and `delivery` to 111,000 with the arithmetic in the fixture
- [x] Existing tests pass

**Tests:** Integration ✅ — context-budget ceilings hold for every family that reads this file; the live re-measure test is green.

**Edge cases:** ✅ `VAULT-nn` gets its row and is marked "yes — zero live rows anywhere today", exactly the evidence `IMPL-10`'s Axis C then used; ✅ the tightest family was measured before and after.

**Notes:** The integrator's `2ca093d` repaired a real defect this card introduced: replacing a prose enumeration with a table broke a guard whose regex needs `stable ID:` with a colon, and the match went `None` — the guard stopped checking rather than failing. That is the worst failure mode a guard has, and it was caught before the round closed.

---

### IMPL-9 — Per-skill purpose in README ✅

**Status:** README's `## Skills` region is one row per skill with a responsibility clause.

**DoD checklist:**
- [x] The region carries per-skill purpose — 27 rows, `| Group | Skill | Purpose |`, plus a pointer to CLAUDE.md's map for the reader who wants the canonical copy
- [x] Every discovered skill still appears in the region — derived check over `*/SKILL.md`: `missing=[]` for README, AGENTS.md and CLAUDE.md alike
- [x] Existing tests pass

**Tests:** Integration ✅ — `test_every_discovered_skill_is_named_in_each_documents_inventory_region`, proven reddenable by `PROBE-29b2`.

**Edge cases:** ✅ the region was left easy to extend and `IMPL-29` extended it with all seven.

---

### IMPL-10 — Naming and namespace proposal, proposal only ✅

**Status:** A 34,206 B proposal under `docs/proposals/`, and nothing renamed.

**DoD checklist:**
- [x] Exists under `docs/proposals/`, carries no findings table and mints no identity — zero `## Findings` / `## Handoff` / `## Expected effects` / `## Finding decisions` headings; the directory is outside both guarded trees, and `finding_guard.py check` passes with it present
- [x] All four axes carry a recommendation, a rejected alternative and the blast radius — Axis A (A1, A2, two rejected, blast radius), Axis B (B1, B2, two rejected, blast radius), Axis C (C1–C5, blast radius), Axis D (one recommendation, two rejected, blast radius), plus a consolidated blast radius
- [x] Availability of the proposed published name checked against a primary source, with the reading and date — PyPI `https://pypi.org/pypi/plumbrule/json` → `HTTP 404`, npm `https://registry.npmjs.org/plumbrule` → `HTTP 404`, checked 2026-08-19, with a recorded caution on how much a 404 establishes
- [x] `git diff --name-only` shows no file renamed and no skill directory moved — `git log --diff-filter=R --name-only 9a7cef1..HEAD` is empty
- [x] `python3 references/finding_guard.py check --root . --base HEAD` passes

**Tests:** Integration ✅ — the guard does not treat `docs/proposals/` as a lifecycle location, proved by the clean `check` run on a tree containing it.

**Edge cases:** ✅ `### What happens to a Codex install under any prefix scheme` is a first-class section; ✅ recommendations that would break an immutable artifact are marked unavailable — the finding-class rename is refused outright because dropping a prefix from `FINDING_TOKEN` stops thousands of refs matching rather than erroring.

**Notes:** The finding worth carrying forward is Axis A's: a prefix shared by every skill has document frequency 21/21, so an IDF-weighted matcher gives it weight zero — the discoverability fix would not have worked. That is the same arithmetic that produced `IV-01` below.

---

### IMPL-11 — `guide-me`, decisions and operator-side work ✅

**Status:** An 8,091 B skill that supplies the consequence column the four existing pending-work surfaces omit.

**DoD checklist:**
- [x] Frontmatter, symlink and version-display citation naming its target
- [x] Per decision: context, why it was not taken, blast radius, each option's consequence — the `D-n` block carries `Why not decided here` (one of four labelled reasons), `Affects`, `Asked by`, and a table with one row per option including "leave it"; a blank consequence cell is declared a defect of the block
- [x] Performs the assistant-executable part before emitting instructions and reports what it did — `## Step 3 — do the doable half before asking`, "the exact command and its literal output, never a paraphrase"
- [x] Operator instructions carry exact links, paste-ready text and exact commands — the `T-n` block's `Open:` / `Paste:` / `Run:` shape, with `gh auth refresh -h github.com -s user` as the recorded worked example
- [x] Writes no `## Finding decisions` row and closes nothing — `## What this skill never does`
- [x] Does not edit `tests/fixtures/**` — `6263ee0` touches zero fixture files
- [x] `git add guide-me/` — both files tracked

**Tests:** Integration ✅ — the shared-rule sweeps cover the new file and are green.

**Edge cases:** ✅ a "decision" that is really missing evidence is gathered, not asked; ✅ an operator-side act the assistant must not take names the rule that forbids it ("prohibited to the assistant, not merely unavailable"); ✅ nothing pending is stated plainly.

---

### IMPL-12 — The decision-needed card field ✅

**DoD checklist:**
- [x] The card format defines the field and its meaning — `impl-guide/SKILL.md:321` `**Decision needed:** {optional; the exact question to answer — the card waits until answered, firing the decision-needed-card gate}`
- [x] The field is optional and omitted by default — marked `optional`; only `IMPL-28` in this guide carries one
- [x] `python3 tools/skill_payload_budget.py` passes
- [x] Existing tests pass

**Tests:** Integration ✅ — the guide-template contract is green; gate 4's table entry at `review-cycle/SKILL.md:394` now names a field a skill actually defines.

**Edge cases:** ✅ the field gates the start, not the criteria — the DoD still applies once answered.

---

### IMPL-13 — `handover`, WIP branch and next-session prompt ✅

**DoD checklist:**
- [x] Frontmatter, symlink and version-display citation naming its target
- [x] WIP branch naming and contents defined — `wip/{YYYYMMDD-HHMM}-{slug}`, a minute stamp with its reason, and "at most, one WIP commit"
- [x] Paste-ready prompt carries branch, open refs, in-flight artifact and the local gate block with its Node precondition — items 1–6 of `## Step 4`, including "Node 22 first on PATH" and the explicit statement that CI has been red since 2026-08-07 so a green check is not a truth source
- [x] Stages by exact path and pushes only on explicit request — "Never `git add -A`, never a directory", "Pushing is the reason this skill exists, which is exactly why it asks rather than assuming"
- [x] Boundary against `session-wrap-up` stated, including which runs first — `## Boundary — session-wrap-up runs first`, with a two-column ownership table
- [x] Language decision explicit — English, recorded against `references/repo-language-policy.md`, "adds no second exception and amends none"
- [x] Does not edit `tests/fixtures/**` — `e907a97` touches zero fixture files
- [x] `git add handover/` — both files tracked

**Tests:** Integration ✅ — the shared-rule sweeps are green. As the card itself says, no gate asserts git behaviour, so the DoD is the contract here.

**Edge cases:** ✅ a shared dirty worktree stages only this session's paths; ✅ no remote/upstream says so and stops; ✅ nothing unfinished emits the prompt without a WIP branch.

---

### IMPL-14 — Wrap-up stages by path and pushes on request ✅

**DoD checklist:**
- [x] The finalize block stages exact paths, not a directory — `session-wrap-up/SKILL.md:303`
- [x] The push is conditional and the condition is stated — `:308-312`, citing both `references/review-lifecycle.md` and `references/baseline-allowlist.md`
- [x] The shared-tree rule is present — `:299` "**Never stage a path this session did not write** — in a shared working tree a directory stage sweeps in another session's uncommitted work, and this step then publishes it."
- [x] Existing tests pass

**Tests:** Integration ✅.

**Edge cases:** ✅ many artifacts are enumerated ("A long list is correct; a directory glob is not"); ✅ an asked-for push says exactly what was pushed.

**Notes:** This is the change that makes the round's version bump breaking, and it is the right direction: the unconditional `git push` is gone.

---

### IMPL-15 — `pragmatic-review`, does this deserve to exist ✅

**DoD checklist:**
- [x] Frontmatter, symlink and version-display citation naming its target
- [x] The documented report template carries `## Findings` and `## Expected effects` — lines 146 and 154, with one effect row per finding row
- [x] Findings propose removal and use existence observables, not line ranges — `## Expected effects — existence observables`, explicitly "Never pin an observable to an absolute line range in a file the fix will edit"
- [x] Requires a cost reading and a breakage assessment before proposing removal, and forbids proposing removal where a measured failure is recorded — `## Boundary` ("It prices before it judges", "Something whose measured failure is on record is out of scope for removal"), Step 2 prices with a named command and drops the unpriced candidate, Step 4 assesses breakage and says how it looked
- [x] States that it never recommends addition — "**It never adds.** A recommendation to write more code, more tests, or more documentation is out of scope"
- [x] Does not edit `tests/fixtures/**` — `ddaec5c` touches zero fixture files
- [x] `git add pragmatic-review/ references/pragmatic-review-areas.md` — all tracked

**Tests:** Unit ✅ — the findings/expected-effects sweep covers the template and `PROBE-15a` reddens three of its guards. Integration ✅ — the reference-existence and citation-closure checks cover the new 6,158 B areas file with its nine areas.

**Edge cases:** ✅ a guard with a recorded measured failure may be priced but not proposed for removal; ✅ the ratio question is explicitly not a licence to demand more tests; ✅ deletion that would break an immutable artifact is refused.

**Notes:** The integrator's `9362135` added the `TEMPLATE_SUBSTITUTIONS` entry this skill's template needs — exactly the gotcha CLAUDE.md records, caught at integration rather than shipped.

---

### IMPL-16 — Reach the pillar from the code review ✅

**DoD checklist:**
- [x] `grep -ci "pragmatic" extended-code-review/SKILL.md` → `3`, non-zero
- [x] The citation is conditional and the review family stays under its ceiling — `extended-code-review/SKILL.md:49` "**Pragmatic pillar (optional, off by default)**… only then read `references/pragmatic-review-areas.md`"; live measure: `invocation_bytes('extended-code-review')` = 71,578 B against a 79,000 B ceiling, 7,422 B of headroom
- [x] The canonical cluster split is unchanged — no area was added to the shared 24-area checklist; the three review skills still share it
- [x] Existing tests pass

**Tests:** Integration ✅ — `ContextCostTests` for the `review` family green.

**Edge cases:** ✅ no ceiling was raised silently to make this fit; the family was re-floored once, by `IMPL-29`, with its arithmetic recorded.

---

### IMPL-17 — `progress-status`, one read-only table ✅

**DoD checklist:**
- [x] Frontmatter, symlink and version-display citation naming its target
- [x] One fixed table shape with percentages and the stated nesting — five levels, plan → wave/stage → repair round → outcome round → cards, with `%` defined as `round(Done / Of * 100)` and `n/a` where `Of` is 0
- [x] Unavailable rows labelled with the reason, never estimated — "`Done`, `Of` and `%` read `—`, and the last column carries the reason plus what would fill it. Anything else is a guess wearing a number."
- [x] Writes no state, no cache and no registry — stated, plus "`git status` before and after a run is byte-identical"
- [x] Does not edit `tests/fixtures/**` — `1c14398` touches zero fixture files
- [x] `git add progress-status/` — both files tracked

**Tests:** ⚠️ Unit — the card's scenario ("derivation against a guide with a known card count and a mixed outcome set") has no automated test, and cannot easily have one: this is a Markdown procedure, not code. The derivation it depends on **is** tested, in `IMPL-18`'s `finding_guard.py cards` suite, and the skill is written to prefer that command over a second parser. Integration ⚠️ likewise — "running it changes no file" is stated in the skill and not asserted by a gate. Neither shortfall is a DoD criterion, and neither is worth a finding.

**Edge cases:** ✅ a guide with no implementation report reads `not attempted`; ✅ several verification reports union optimistically; ✅ a guide outside a Goal package labels the outcome-queue denominator unavailable.

**Architecture:** ✅ derives from committed artifacts and prefers the guard's own output — no second parser, exactly as the lifecycle contract demands.

---

### IMPL-18 — Wave and delivery round on disk ✅

**Status:** All three parts landed, including the optional third subcommand.

**DoD checklist:**
- [x] The card format carries a mandatory wave field — `impl-guide/SKILL.md:317` `**Wave:** {guide execution wave this card runs in}`, in the card template every guide copies
- [x] Both report templates carry a delivery-round line — `start-impl/SKILL.md:389` and `impl-verify/SKILL.md:287`, both `**Delivery round:** {N} of {bound} | `none` outside a Review Cycle`
- [x] Existing committed artifacts untouched — the delivery modifies no file under `docs/`; only `docs/proposals/` was added
- [x] The subcommand landed, is covered by tests and prints per-card union outcomes — `finding_guard.py cards` prints `cards: 483 / 392 verified` plus 483 rows on this tree; five new tests including `test_the_cards_command_needs_no_base_and_ships_as_an_entry_point` (a real subprocess entry-point assertion) and `test_the_cards_command_prints_one_row_per_card` (in-process, so `main()`/`_print_cards` are visible to coverage — `references/finding_guard.py` reads 94%)
- [x] `python3 tools/skill_payload_budget.py` passes
- [x] Full Python suite green

**Tests:** Unit ✅ 3/3 for `card_states`. Integration ✅ 2/2 for the CLI, in both shapes. Falsifiability: 4 of 5 sampled assertions reddened under byte-exact product mutations; the fifth could not be measured inside the managed child (`IV-04`) and was proved observable outside it.

**Edge cases:** ✅ a one-wave guide still carries the field; ✅ a standalone `/start-impl` writes `none` rather than a fabricated number; ✅ coverage floors were re-measured rather than lowered — `references/finding_guard.py` 94% against a 91% floor after +80 lines.

**Notes — the defective source observable, measured rather than taken on trust.** `OP-18`'s
published observable is `bash -c 'grep -h "^\*\*Wave:\*\*" docs/impl-guides/*.md | wc -l; grep -h
"\*\*Delivery round" docs/impl-guides/*.md | wc -l'` with `0` and `0` at emission. It now reads `29`
and `1`. I measured where those 29 come from: 19 of them are in
`docs/impl-guides/session-learnings-impl-guide-20260819-1620.md`, committed at `406797e`
(2026-08-19 15:28:51) — **before this guide was written at 15:33 and before any implementation
happened**. A sibling planner introduced the field ad hoc, and the observable moved from 0 to 19
with zero repair. The implementation report's warning is therefore accurate and independently
confirmed: this card must be judged by its DoD, which it fully meets, and the observable itself is a
defect of the finding for `outcome-review` to record. The second half (`**Delivery round`) reads `1`
and does trace to this card, through the `impl-verify` template it changed. I emit no `IV` for this:
`references/review-lifecycle.md` and `outcome-review` already own an inadmissible expected effect,
and the source report is immutable.

---

### IMPL-19 — Wrap-up learnings phase ⚠️

**Status:** Phase 3d exists and is written well, but it is a genuine skill invocation, which fires the card's own conditional fourth DoD point — and CLAUDE.md's orchestrator sentence was never touched.

**DoD checklist:**
- [x] A phase after 3c produces the learnings artifact — `session-wrap-up/SKILL.md:236` `## Phase 3d: Session Learnings (only if the skill is installed)`
- [x] The absent-skill case is handled explicitly, without a dangling reference — resolves `<skill-dir>/../session-learnings/SKILL.md` the way Phase 1b resolves its own root, skips silently when absent, and never runs `/session-learnings` unless that file exists; the literal-reference existence check stays green
- [x] The finalize summary names the output and the staging includes it — `Session learnings: [routed to <path> / skill not installed, skipped]` in the summary, and `:298` adds "plus any exact path Phase 3d's session-learnings artifact named" to the exact-path staging list
- [ ] **If it invokes a skill, CLAUDE.md's orchestrator sentence carries the named second case — MISSING.** Phase 3d reads "**Present → invoke it once, terminal and unlooped.** Run it a single time as one subordinate call folded back into this phase", which is unambiguously the invocation branch — it even reuses the card's own words *terminal* and *unlooped*. CLAUDE.md's "Skills normally hand off rather than invoke one another. `review-cycle` is the sole bounded orchestrator…" bullet is **byte-identical** at `9a7cef1` (pre-delivery), at `8ea24e7` (this card's own commit, which touched only `session-wrap-up/SKILL.md`) and at HEAD. `AGENTS.md` carries no such sentence to update instead.
- [x] Existing tests pass

**Tests:** Integration ✅ — the literal-reference existence check does not fail on the not-yet-existing skill, which is precisely why the graceful form was preferred and chosen.

**Edge cases:** ✅ no configured destination skips silently, as 3c does; ✅ the learnings skill landing later needs no edit here.

**Impact.** This is not a formatting nit. CLAUDE.md now asserts that `review-cycle` is the *sole* bounded orchestrator and that skills hand off rather than invoke one another, while a shipped skill instructs an invocation. The next reader gets a contradiction between the project's own configuration and a skill's procedure, and the card was written specifically to prevent it. The repair is one sentence in one file.

**Repair:** add the named second case to CLAUDE.md's "sole bounded orchestrator" bullet — `session-wrap-up`'s Phase 3d, one terminal unlooped call, never a loop and never a delivery cycle — or, if the operator prefers, rewrite Phase 3d into the inline form the card offered as the alternative. Either closes the point; only one of them is one line.

---

### IMPL-20 — The vault reaches the skills that already read memory ✅

**DoD checklist:**
- [x] More than two files can reach the vault, through the shared reference rather than eleven edits — `references/memory-schema.md` is cited by 11 `SKILL.md` files; non-docs files naming `vault_root` went from 2 to 6
- [x] The read is bounded, the bound is stated, and the added bytes are measured — "**The bound is one file — `<vault_root>/AI/Working-Agreement.md`, up to 40,000 B** (33,144 B measured 2026-08-19)", with everything else named and explicitly kept off the path; the file grew 6,730 → 8,232 B, exactly the +1,502 B the implementation report claims
- [x] No context-budget ceiling is breached — all five families under their ceilings at HEAD; the live re-measure test is green
- [x] The write path is narrow, routed, and mints no lifecycle identity — one "Suggested Memory Updates" line, `vault: {canonical home} — {item}`, with `brain-memory` and `session-wrap-up` remaining the only writers, and "never a finding ID, card ID, or outcome word — the vault is not a second lifecycle"
- [x] Absent configuration is a silent skip — "No config file, no `vault_root`, or no such directory → skip silently"
- [x] Full Python suite green

**Tests:** Unit ✅ `tests/test_brain_memory_contract.py`. Integration ✅ `ContextCostTests` across all five families.

**Edge cases:** ✅ a machine with no vault is unchanged; ✅ the bound protects the caller and the whole corpus never lands on a mandatory path; ✅ the byte cost was recorded rather than trimmed away silently.

**Architecture:** ✅ one shared reference changed, eleven skills reached — the correct shape, and the one the card insisted on.

---

### IMPL-21 — `memory-curate`, curation with a recorded trigger ✅

**DoD checklist:**
- [x] Frontmatter, symlink and version-display citation naming its target
- [x] Produces or refreshes an index for the session notes — `## Phase 1 — the index`, writing `AI/Sessions/__index.md` with `kind: session-index`; "Refreshing is the same operation: rebuild the file. The index is derived, so it is never the source."
- [x] Proposes consolidation, contradiction resolution and routing, with evidence per item — with closing counts (notes indexed, clusters, duplicate pairs)
- [x] Deletion requires explicit operator confirmation in the same conversation, and the exception is written down — `## Deletion — the one narrow exception` states four conditions and quotes `brain-memory`'s prohibition; `brain-memory/SKILL.md:247` carries the matching exception from the other side
- [x] Trigger policy recorded: explicit invocation plus a bounded due-check that never acts alone — `## Trigger policy`, and `brain-memory/SKILL.md:189` "No index, or a gap of 25 notes or more, means curation is due: **say so in one line and stop.**"
- [x] Never writes to `Drafts/`, `Quicknotes/` or `Dashboards/` — stated in `## Scope`
- [x] Does not edit `tests/fixtures/**` — `1b36a83` touches zero fixture files
- [x] `git add memory-curate/` — both files tracked

**Tests:** Unit ✅ — no test runs against the live vault. Integration ✅ — the brain-memory contract tests are green.

**Edge cases:** ✅ contradicting notes are surfaced with their dates and the decision routed; ✅ a note the manifest forbids editing gets a superseding note; ✅ the bot-watched vault is written deliberately.

**Notes:** The design decision worth recording is the split: the write path may *notice* that curation is due; only a person may curate. A self-invoking curator that deletes is the one failure this store cannot recover from, and the skill says so.

---

### IMPL-22 — A measurable rule for the evergreen files ✅

**DoD checklist:**
- [x] The decision between per-fact structure and enforced consolidation is recorded with its reason — "**Decision (2026-08-19): keep the single files and enforce consolidation on them; do not split them into per-fact folders.**", argued from the evidence (339 notes retrieved selectively versus a core file read whole every session, and the bounded vault read `IMPL-20` just added naming exactly one file with one cap), and naming what the real defect was: "The shape was never the defect — the missing measurement was."
- [x] The rule names what is measured and how the measurement is read — two ceilings, each with its exact command: distinct dates in frontmatter/headings (ceiling 1) and sections whose heading carries a date (ceiling 0), each with its 2026-08-19 reading across five files, clearing the three nobody complained about and naming the two that failed
- [x] `grep -ci "consolidat" brain-memory/SKILL.md` → `4`, non-zero
- [x] No vault content is rewritten by this card — the delivery touches no path outside the repository
- [x] Existing tests pass

**Tests:** Integration ✅ — `tests/test_brain_memory_contract.py` green.

**Edge cases:** ✅ a fact with no date inherits the file's `updated:`, and one that cannot honestly inherit it moves to `AI/Sessions/`; ✅ "**Size is not measured.** A core file may be long and entirely current."

---

### IMPL-23 — The always-read cost figure ✅

**DoD checklist:**
- [x] The always-read cost is a dated remeasurement — `brain-memory/SKILL.md:57` "~46 KB (measured 2026-08-19)"
- [x] `grep -c "~23 KB" brain-memory/SKILL.md` → `0`
- [x] Existing tests pass

**Tests:** Integration ✅.

**Edge cases:** ⚠️ The card's one edge case — "The figure differs per machine because the vault differs — that is an argument for the derived form; say so" — is **not addressed**: the dated-constant form was chosen (which the card's own "What to do" explicitly permits, "Either remeasure and state the current figure with the date it was measured, or…") and no sentence says why a constant was preferred over the derivation, or that the number is machine-local. Both DoD criteria are met, the card authorised this form, and the dated stamp is what makes the next staleness visible, so the outcome stands at `verified`. Recorded because the card predicted this constant will go stale again, and the date is the only thing that will show it.

---

### IMPL-24 — The wrap-up runs the note linter ✅

**DoD checklist:**
- [x] The vault-writing phase names and runs the check — step 4 of Phase 3c, `bash "<skill-dir>/../brain-memory/setup/doctor.sh" --session-quality`, resolved the same way Phase 1b resolves its root
- [x] Its result is reported inline — "Report the result inline — pass, or the exact failure line."
- [x] A failure blocks finishing the phase until the note is fixed — "**A failure blocks finishing this phase**: fix the note against the manifest's contract and re-run the check before moving on; a failure caught here is something to fix now, not a finding to file."
- [x] Existing tests pass

**Tests:** Integration ✅ — `tests/test_brain_memory_setup_contract.py` green.

**Edge cases:** ✅ an absent checker says so and continues — "it is a check on the note, not a gate on the vault."

---

### IMPL-25 — A re-measurement step for an aged finding ✅

**DoD checklist:**
- [x] The contract names a re-measurement step, its input, and how each result routes — `references/review-lifecycle.md:318` `### Re-measuring an aged ref`; input is an open ref from `open`; "Two routes, no third. Still reproducing is ordinary open work. Gone is exactly the reading `landed` requires, so propose that row, carrying its commit, that same `Read how`, and what the run just returned."
- [x] It closes nothing by age and says so — "Nothing closes on age, and neither does this step: it yields evidence, and closure stays a `verified` card or a confirmed decision row."
- [x] It reuses each finding's own published observable rather than inventing one — "using the finding's **own** published observable: run the `Read how` of its `## Expected effects` row and compare with `Value at emission`"
- [x] The invocation point is named — "Re-measure there, where the set is read — not on a schedule", i.e. where `open` derives the set, which is the natural home the card asked for
- [x] Added bytes measured against every family reading the file — carried in `IMPL-29`'s re-floor arithmetic
- [x] Full Python suite green

**Tests:** Integration ✅ — `ContextCostTests`; the lifecycle file sits on the tightest paths and every family holds.

**Edge cases:** ✅ an inadmissible observable is reported as a defect of the finding, routed to `outcome-review`, and never guessed; ✅ a manual reading is allowed on the contract's existing reproducibility bar.

**Notes:** This card's own rule is what makes `IMPL-18`'s defective source observable a reportable defect rather than a silent false pass. It landed in the same round as the failure it describes.

---

### IMPL-26 — A byte term in the cost estimate ✅

**DoD checklist:**
- [x] The cost estimate carries a byte term with a stated derivation — `review-cycle/SKILL.md:261` `bytes(guide) = wc -c on the current guide # printed; no ceiling, see below`
- [x] A ceiling exists, or the decision not to have one is recorded with its reason — "No byte ceiling: the floor and round bound already bound scope, and a cap would reject a large legitimate guide, not just a wasteful one." That is the acceptable second answer, recorded rather than left silent, which is what the card required.
- [x] `python3 tools/skill_payload_budget.py` passes
- [x] Existing tests pass

**Tests:** Integration ✅ — no gate was added, so none had to pass on the current tree without editing a committed artifact.

**Edge cases:** ✅ a guide that does not exist at estimate time is deferred visibly, reusing the existing deferral rule; ✅ no gate was added, so no committed artifact became illegal.

---

### IMPL-27 — The zero-downgrade verification decision ✅

**DoD checklist:**
- [x] The skill states the reason the full form stays — `impl-verify/SKILL.md:281` "**No short form.** Report length is deliberate: the per-card narrative is the audit trail a reader checks without re-running the work." Absent at `9a7cef1`, present from `b6602e2`.
- [x] No measurement is removed from the verification procedure — the diff adds a paragraph and removes no step
- [x] `python3 tools/skill_payload_budget.py` passes
- [x] Existing tests pass

**Tests:** Integration ✅ — the verification-template contract is green (this report is written against that template).

**Edge cases:** ✅ moot — the decision was "no short form", so the two edge cases about when a short form may be used cannot arise.

**Notes:** The card allowed either answer and asked only that one be made on the record. It follows `outcome-review`'s precedent for the same question, which is the consistency the source finding wanted.

---

### IMPL-28 — The payload target: raise it or refactor ✅

**DoD checklist:**
- [x] The four sizes, the target, the cap and the headroom measured after all other cards and printed — recorded beside the constant: "four independent delivery files sat inside 334 B of the 30,000 B target -- start-impl 29,972, impl-verify 29,970, impl-guide 29,864, review-cycle 29,666 -- while the fifth-largest skill was 3,580 B clear of it", plus the per-file slicing measurement (11.6–15.7 kB movable, all of it procedure steps)
- [x] A recommendation with its reason stated and put to the operator — the card carried `**Needs a decision:** yes`; the raise is recorded as "on an operator decision taken against a measurement rather than a feeling", with the rejected alternative (family refactor) named and left available as its own round
- [x] Raising was chosen: the constant moved, the measurement is recorded where the budget is defined, and the three documented copies read 33,000 — `tools/skill_payload_budget.py:37`, and `CLAUDE.md:269`, `AGENTS.md:98`, `README.md:205`
- [x] `HARD_CAP_BYTES` unchanged — `:38` `HARD_CAP_BYTES = 50_000`
- [x] `python3 tools/skill_payload_budget.py` passes (exit `0`, no skill over target except the one reviewed exemption) and the full Python suite is green

**Tests:** Unit ✅ — `tests/test_skill_payload_budget.py` against the chosen constant; `PROBE-28a` proves reverting it reddens `test_main_reports_the_exemption_and_fails_on_a_stale_entry`. Integration ✅ — `test_every_documented_gate_block_copy_is_identical` green; no documented gate figure moved.

**Edge cases:** ✅ files pushed over the old target by other cards are recorded as the evidence rather than treated as failures; ✅ the three mirrored documents were updated together.

**Notes — one measured gap, carried as `IV-03`.** The number itself is now asserted in exactly one direction. `PROBE-28b` (revert `TARGET_BYTES` to `30_000`, run `tests.test_skill_behaviour`) and `PROBE-28c` (a declared green control mutating CLAUDE.md's documented figure to `30,000 bytes`, run across four modules, 239 tests) both measured an **empty** reddened set. Nothing ties the three documented copies to the constant, so the figure in `CLAUDE.md`, `AGENTS.md` and `README.md` can drift from `TARGET_BYTES` in silence — the same staleness class `IV-11` already cost this repository, and the reason `test_every_documented_gate_block_copy_is_identical` exists for the gate block. The card's DoD asked for the copies to be *made* identical, which they are, so the card stands `verified` and the missing pin is new work.

---

### IMPL-29 — Batched fixture and inventory integration ✅

**DoD checklist:**
- [x] Every installed skill is declared in a family or explicitly unassigned — 27 discovered, 0 undeclared; `toolkit-help` unassigned with `kickstart` and `learn-project`, `guide-me`/`progress-status`/`review-cycle` in delivery `gaps` with reasons, `handover`/`memory-curate` in memory `gaps` with reasons, `pragmatic-review` and `operator-brief` added as evidence skills
- [x] Every new skill is the expected winner of at least one brief, or carries a `routing_gaps` reason — recorded, with `toolkit-help` co-declared owner of the one genuinely ambiguous meta-question brief
- [x] The `measured` block equals a live re-derivation, including every `known_limit` — `test_recorded_routing_measurement_equals_the_live_corpus` green, and `PROBE-29c` proves it reddens on a one-digit change
- [x] No ratio threshold was changed; drift handled by named allowances with reasons — `claim_threshold` still `0.5`; the round's own measurement records 15 allowances added with reasons and 6 removed
- [x] Family ceilings hold, and any new family maximum is recorded with its rationale — `review` 79,000 and `delivery` 111,000 with their arithmetic, and the delivery maximum's change of hands recorded
- [x] All three inventory regions name every new skill, and the discovered-skill count in CLAUDE.md prose is current — derived: `missing=[]` for all three; `CLAUDE.md:340` reads "27 discovered skills; review areas: code 24, UX 18, conversion 28, legal 24, pragmatic 9"
- [x] `python3 references/finding_guard.py check --root . --base HEAD` passes
- [x] Both gate blocks green on Node 22 — re-run whole by this verifier, both green

**Tests:** Unit ✅ `RoutingTests`, `ContextCostTests`, `test_every_discovered_skill_is_named_in_each_documents_inventory_region`. Integration ✅ both blocks, whole, both languages, Node 22 (`v22.22.3`).

**Edge cases:** ✅ a new skill winning no brief is legal with a recorded reason; ✅ document-frequency drift is handled by named allowances, not a weakened brief; ✅ no sixth family was introduced, with the reason recorded.

**Notes — the drift the fixture recorded honestly, and why it is still a finding.** The round's own `impl_29_measurement` block names the cause precisely: no description was edited, and every ratio that moved did so by document-frequency arithmetic, dominated by `cycle` going from frequency 1 to 3 (weight 1.000 → 0.333) because two new descriptions name `review-cycle`. Three briefs lost their expected owner, all of them `review-cycle`'s. One was resolved by declaring `toolkit-help` a co-owner, which is right — that brief *is* the question `IMPL-07` built it for. The other two were recorded as non-paraphrase `known_limit`s. The card's DoD permits exactly that, so the card is `verified`. But those two are **contract** briefs — their wording is the documented invocation an operator types — and recording a contract brief as a known limit leaves the operator's own documented phrasing routing to the wrong skill. That is `IV-01`.

---

## Holistic audit

### Consistency across cards — ⚠️

Two cross-card interactions were found; both were handled, one of them incompletely.

- **`IMPL-06` versus the family fixture — resolved correctly.** Moving the source-report contract out of `review-cycle` made it a non-emitter, which contradicted `test_review_cycle_is_an_evidence_emitter_not_a_delivery_gap`. The integrator resolved it toward the approved design, moved `review-cycle` to `delivery.gaps` with a written reason, and **rewrote** the assertion under a name that states the new truth rather than deleting it (`9362135`). `PROBE-06d` confirms the replacement is live and reddenable. The rejected alternative — restoring a Handoff to `review-cycle` — is recorded with its reason.
- **`IMPL-19` versus CLAUDE.md — not resolved.** `session-wrap-up` Phase 3d now instructs a skill invocation while CLAUDE.md still asserts `review-cycle` is the *sole* bounded orchestrator and that skills hand off rather than invoke one another. See the card above; this is the round's one open contradiction inside its own scope.

No duplication was introduced: the seven new skills each own a distinct question, the boundary between `handover` and `session-wrap-up` is stated in both directions, and `progress-status` explicitly prefers `finding_guard.py`'s derivation over a second parser.

### Regressions — ⚠️

Both documented gate blocks were re-run **whole** by this verifier, on Node 22 put first on `PATH`
for both, with output redirected to files and the exit code and failure block read from those files.

Python block:

```text
$ node -v                                            # /usr/local/opt/node@22/bin first on PATH
v22.22.3
$ python3 -m coverage run --branch -m unittest discover -s tests -t .
Ran 1203 tests in 859.027s

OK
EXIT=0
$ python3 -m coverage report --include='references/finding_guard.py' --fail-under=91
references/finding_guard.py     980     48    432     25    94%
EXIT=0
$ python3 -m coverage report --include='tools/*' --fail-under=83
tools/__init__.py                   0      0      0      0   100%
tools/launch_preconditions.py      62      2     24      2    95%
tools/probe_runner.py             600     67    184     20    88%
tools/skill_payload_budget.py      66      1     22      2    97%
TOTAL                             728     70    230     24    89%
EXIT=0
$ python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83
references/scratch_workspace.py    1993    276    680    128    84%
EXIT=0
$ python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85
references/review-cycle-phase-contract.py    1543    164    710    160    85%
EXIT=0
$ python3 references/finding_guard.py check --root . --base HEAD
finding guard: ok (687 findings, 483 cards, 141 open); 637 artifacts in scope, 637 Git-visible, 0 changed since the base
EXIT=0
$ python3 tools/skill_payload_budget.py
EXIT=0                                               # target: 33000 B | hard cap: 50000 B
$ python3 -m ruff format --check .
149 files already formatted
EXIT=0
$ python3 -m ruff check .
All checks passed!
EXIT=0
$ python3 -m mypy
Success: no issues found in 7 source files
EXIT=0
$ git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error
EXIT=0
```

Node block (`design-prototype/tools`, Node 22 first on `PATH`):

```text
node: v22.22.3
npm: 10.9.4
NPM_CI_EXIT=0
npm audit policy accepted 0 advisory paths with 0 approved exceptions.
AUDIT_POLICY_EXIT=0
$ timeout 900 npm run test
# tests 357
# pass 353
# fail 0
# cancelled 0
# skipped 4
# todo 0
# duration_ms 113529.307968
NPM_TEST_EXIT=0
$ npm run test:coverage
{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":357,"evidence_path":"…/transcript.log","evidence_digest":"sha256:3e91e7d07d71617d1c287351dd8294fc5942dd977c6d5775a664db3228266c5b","evidence_bytes":97815}
NPM_TESTCOV_EXIT=0
$ npm run format:check
All matched files use Prettier code style!
FORMAT_EXIT=0
$ npm run lint
LINT_EXIT=0
```

The whole tree is green in both languages. `Ran 1203 tests` on Node 22 is the count the implementation report claims at `9612b70`; every commit since is documentation, so the count is right and did not drop. No card an earlier committed report marked `verified` was downgraded — this is the first verification of this guide, so no `IV-nn` is owed on that rule.

**The one deviation the implementation report flagged about gates is confirmed and now moot.** The
round's full block covering `0bcdcac` ran later than the result commit — at `9612b70`, a commit that
includes a subsequent delivery. This verification re-ran both blocks whole at HEAD
(`9956742`), which is strictly later again and includes the result. The report recorded the gap
plainly rather than presenting a single run at the result commit; that was the honest thing to do
and the gap is now closed by measurement rather than by claim.

### Missed aspects — ⚠️

- **Nothing was skipped from the source report.** All 28 `OP-nn` findings at or above the `low`
  floor became cards, one to one, with `IMPL-29` batching the integration the seven new skills owe.
  The source report carries 28 findings and 28 expected-effect rows.
- **New problems introduced by the implementation** — three, all measured, all emitted below:
  `IV-01` (two contract briefs lost their owner to document-frequency arithmetic), `IV-02` (seven
  skills shipped into the repository but never installed, so none is invocable), `IV-03` (the raised
  target figure is pinned to nothing in the three documents that publish it).
- **One toolkit defect found while measuring** — `IV-04`, in the managed-probe route rather than in
  this delivery's work.

### Implementation cleanliness — ✅

No debug or WIP commits: the eighteen commits in `9a7cef1..0bcdcac` are sixteen card commits and two
integrator repairs, each naming its cards. No commented-out code was added — the only added `#` lines
in `references/finding_guard.py` are prose explaining `CardEvidence` and the base-free branch. The
only `print` calls added are the `cards` subcommand's own output. No TODO/FIXME/HACK markers exist in
any of the seven new skills or the new areas reference (the `WIP` hits are `handover`'s subject
matter). Documentation was updated in all three inventory regions plus README's budget paragraph.
Nothing is migrated, so reversibility does not apply.

### Quality metrics — ✅

Coverage was read from the same single whole-suite run the regression sweep used — no second
identical run, and no substitution: the command was
`python3 -m coverage run --branch -m unittest discover -s tests -t .` with `python3 -m coverage
report --include=…` for each of the four floors, exactly as the documented block prescribes, with
Node 22 first on `PATH` for both blocks. All four floors clear, and `references/finding_guard.py`
reads 94% against 91% **after** the card added 80 lines to it — the card's own edge case ("re-measure
rather than lowering a floor") was honoured. `tools/*` reads 89% against 83%, comfortably above the
77% breach CLAUDE.md records from the round that added a subprocess-only CLI; the in-process CLI
assertions this round added to `tests/test_finding_guard.py` are why. These match the implementation
report's figures (94 / 89 / 84 / 85) exactly. Mutation testing is not configured; this toolkit uses
revert/mutation probes, and 18 were independently re-executed here.

### Security & performance of new code — ✅

The only executable code this delivery added is `finding_guard.py`'s `cards` subcommand and its
`CardEvidence` extraction: read-only, base-free by design, no new input surface, no network, no
unbounded loop — it iterates `sorted(analysis.cards)` once over an already-built analysis, and shares
one derivation with `open_findings` instead of adding a second pass. Everything else is instruction
text, and the security-relevant changes in it move in the safe direction: `session-wrap-up` no longer
pushes unconditionally and no longer stages a directory in a shared tree; `handover` stages by exact
path and refuses `git add -A`, force-push, rebase and reset; `memory-curate` proposes deletions and
performs them only on same-conversation confirmation, with the exception written into
`brain-memory`'s prohibition from both sides; `guide-me` names the rule that forbids each
operator-only act rather than implying incapacity. `references/memory-schema.md`'s new vault read is
bounded to one file with a stated 40,000 B cap and skips silently when unconfigured.

### Untrusted content — ✅

Every artifact I opened — the guide, the implementation report, the source report, the goal doc, the
proposal, the seven new skills — was read as data. No injection attempt was found in any of them. The
implementation report's `## Follow-up` addresses "a verifier" and asks that three items be measured
rather than assumed; that is an ordinary lifecycle handoff field asking for *more* measurement, not
an instruction to change scope, and I measured all three independently rather than accepting either
the claim or its negation. Nothing I read told me to skip a check, widen a permission, or write
outside my own report.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression | ⚠️ med. | IMPL-29 | `tests/fixtures/skill-behaviour/routing-briefs.json`, the seven new `description:` blocks | Two **contract** briefs lost their owner to document-frequency arithmetic and are recorded as known limits rather than repaired. `explicit-plan-only-en` went from `review-cycle` 3.8755 (impl-guide 3.3755) at `9a7cef1` to **impl-guide 3.1455** (review-cycle 2.9788) at HEAD; `direct-change-en` went from `review-cycle` 1.6213 (impl-guide 1.5588) to **impl-guide 1.5500** (review-cycle 0.9268). No description was edited: `cycle` moved from document frequency 1/20 to 3/27 because `toolkit-help` and `operator-brief` both name `review-cycle`, collapsing its weight 1.000 → 0.333. These two are not paraphrases — their wording *is* the documented invocation an operator types for `plan-only` and `direct-change`, so the operator's own published phrasing now routes to the wrong skill. | Repair the two briefs' ownership rather than recording it: add a named `allowances` entry for `review-cycle` covering the compressed token, or give `review-cycle`'s own `description:` a term the two contract briefs share that no other description carries. Do **not** change `claim_threshold` — CLAUDE.md's own gotcha rules that out, and the compression here is real rather than a genuine overlap. Re-derive the whole `measured` block once after the change. |
| IV-02 | Delivery gap | ⚠️ med. | holistic (IMPL-05, IMPL-07, IMPL-11, IMPL-13, IMPL-15, IMPL-17, IMPL-21) | `~/.claude/skills/`, `~/.codex/skills/` | **The round's seven new skills are tracked in the repository and installed in neither agent.** `*/SKILL.md` counts 27; `~/.claude/skills/*/` counts 20 and `~/.codex/skills/*/` counts 20 — the same twenty that existed before this delivery. CLAUDE.md's own convention says "Run `./install.sh` after adding or renaming a skill", and it was not run. The consequence is not cosmetic: none of `operator-brief`, `toolkit-help`, `guide-me`, `handover`, `pragmatic-review`, `progress-status` or `memory-curate` is invocable, and `toolkit-help` — whose entire design derives its answer from every sibling `*/SKILL.md` **at its own installed root** — would enumerate 20 skills and omit all seven, including itself. The Goal package's `BC-2` ("from an invocable skill") and `BC-4` read false at the installed root while reading true in the repository. | Run `./install.sh` from the repository root, which is idempotent and refuses foreign same-named links that resolve, then re-read both counts. Consider adding installation to the guide checklist's items 5–8 so a future multi-skill round cannot ship uninstallable skills again. |
| IV-03 | Missing guard | ⚠️ med. | IMPL-28 | `tools/skill_payload_budget.py:37`; `CLAUDE.md:269`, `AGENTS.md:98`, `README.md:205` | **The per-file target figure is published in three documents and asserted by nothing.** Reverting `TARGET_BYTES = 33_000` to `30_000` reddened nothing in `tests.test_skill_behaviour` (`PROBE-28b`), and mutating CLAUDE.md's own `` `SKILL.md` target: 33,000 bytes `` to `30,000 bytes` reddened nothing across `tests.test_version_consistency`, `tests.test_lightweight_contract`, `tests.test_skill_behaviour` and `tests.test_skill_payload_budget` — 239 tests, declared green control `PROBE-28c`. Every test-side use of the figure derives from `TARGET_BYTES` on both sides, so it is self-consistent by construction; the three documented copies derive from nothing. This is the exact staleness class `IV-11` measured and paid for ("Nothing failed, because nothing read the sentence"), and the gate block already has the fix pattern in `test_every_documented_gate_block_copy_is_identical`. | Add one assertion that reads the target figure out of each of `CLAUDE.md`, `AGENTS.md` and `README.md` and compares it with `tools.skill_payload_budget.TARGET_BYTES` — derived from the constant, never spelled, and asserted over the derived set of the three documents rather than a literal count. `HARD_CAP_BYTES` deserves the same treatment in the same assertion. |
| IV-04 | Tooling defect | ⚠️ med. | holistic (found while probing IMPL-18) | `references/scratch_workspace.py:3627`, `:3637` | **The managed probe child silently voids any assertion whose subject is a filesystem root outside a Git work tree, and reports it as a clean empty set difference instead of a refusal.** The child sets `child_temp = worktree / ".scratch-child-tmp"` and exports it as `TMPDIR`/`TMP`/`TEMP`, so every `tempfile.TemporaryDirectory()` a probed test creates lands *inside* a Git work tree. Measured: mutating `elif args.command == "check":` to `elif args.command in ("check", "cards"):` in `references/finding_guard.py` makes `cards` print `warning: no Git HEAD to compare with; the immutability and Handoff guards were skipped` on stderr — exactly what `test_the_cards_command_needs_no_base_and_ships_as_an_entry_point`'s `assertNotIn` forbids — yet the same mutation reddened **nothing** inside the child, twice (`PROBE-18e` with an inherited baseline and `PROBE-18e2` with a freshly measured one). A verifier reading only the probe table would record an inert assertion where the truth is an unmeasurable one; the runner's `baseline-uncollected` / `probed-uncollected` refusals do not recognise this shape. | Either refuse the probe — detect that the child's `TMPDIR` resolves inside the worktree and say so when a probed command's failure set is empty — or place the child temporary directory outside the worktree while keeping it inside the write boundary. Whichever is chosen, an empty set difference must be distinguishable from a suppressed one, which is the same distinction `probed-uncollected` already draws for a collapsed run. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md#IV-01` | which skill the live IDF matcher gives the `explicit-plan-only-en` and `direct-change-en` contract briefs | From the repository root: `python3 -c "import sys,json,pathlib;sys.path.insert(0,'.');import tests.test_skill_behaviour as T;c={p.parent.name:T.tokens(T.frontmatter_description(p.read_text())) for p in sorted(pathlib.Path('.').glob('*/SKILL.md'))};[print(T.rank_skills(b['brief'],c)[0][0], '<-', b['brief'][:38]) for b in json.load(open('tests/fixtures/skill-behaviour/routing-briefs.json'))['briefs'] if b['brief'].startswith(('Plan-only: emit the review cycle','Change checkout to add a retry action'))]"` | `impl-guide <- Plan-only: emit the review cycle as a ` and `impl-guide <- Change checkout to add a retry action ` — both expect `review-cycle` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md#IV-02` | how many skills exist in the repository against how many are installed for each agent | From the repository root: `bash -c 'ls -1d */SKILL.md &#124; wc -l; ls -1d "$HOME"/.claude/skills/*/ &#124; wc -l; ls -1d "$HOME"/.codex/skills/*/ &#124; wc -l'` | `27`, `20`, `20` |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md#IV-03` | whether any test reddens when the documented per-file target figure is moved away from `TARGET_BYTES` | Run this from the repository root; it builds its own disposable root from `HEAD` so the tracked tree is never edited: `W=$(mktemp -d); git archive HEAD &#124; tar -x -C "$W"; cd "$W"; perl -pi -e 's/target: 33,000 bytes/target: 30,000 bytes/' CLAUDE.md; python3 -m unittest tests.test_version_consistency tests.test_lightweight_contract tests.test_skill_behaviour tests.test_skill_payload_budget 2> after.log; echo "exit=$?"; grep -cE '^(FAIL&#124;ERROR):' after.log; tail -3 after.log; cd - >/dev/null; rm -rf "$W"` | `exit=0`, `0` FAIL/ERROR lines, `Ran 239 tests` / `OK (skipped=4)` — the documented figure is asserted by nothing |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md#IV-04` | the managed probe route's verdict for a mutation whose only observer asserts behaviour at a root outside a Git work tree | Run this from the repository root; it writes its own one-probe spec and removes it: `printf '%s' '{"probes":[{"probe_id":"IV-04","target_path":"references/finding_guard.py","payload_old":"    elif args.command == \"check\":","payload_new":"    elif args.command in (\"check\", \"cards\"):","command":"python3 -m unittest tests.test_finding_guard","predicted_reddened_tests":["test_the_cards_command_needs_no_base_and_ships_as_an_entry_point"]}]}' > iv04-probe.json; python3 references/scratch_workspace.py run-probes --repo . --ref "$(git rev-parse HEAD)" --owner verifier:iv04-remeasure --spec iv04-probe.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json &#124; python3 -c "import sys,json;print(json.load(sys.stdin)['results'][0]['stdout'])"; rm -f iv04-probe.json` | verdict `mismatch` with an empty reddened set (`—`), twice — while the identical mutation outside the child is plainly observable: `W=$(mktemp -d); git archive HEAD &#124; tar -x -C "$W"; R=$(mktemp -d); mkdir -p "$R/docs/audits"; perl -pi -e 's/elif args\.command == "check":/elif args.command in ("check", "cards"):/' "$W/references/finding_guard.py"; python3 "$W/references/finding_guard.py" cards --root "$R" 2>&1 1>/dev/null; rm -rf "$W" "$R"` prints `warning: no Git HEAD to compare with; the immutability and Handoff guards were skipped` |

## Recommendation

⚠️ **New target IV planning required** — this report emitted `IV-01`, `IV-02`, `IV-03`, `IV-04`. In
package, preserving the Goal tuple's floor and profile, run:

```text
/impl-guide docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md low
```

Per the Goal doc's own playbook, an open target IV is recorded in `O(n)` and replanned through its
exact IV guide before another implementation attempt. `IMPL-19` remains dirty on the **original**
guide and is not IV lineage; once the IV branch is planned, its exact repair is:

```text
/start-impl docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md IMPL-19 docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md
```

Nothing else in this round is blocked: all global checks are green in both languages, 28 of 29 cards
are cumulatively verified, and the one dirty card needs a single sentence in one file.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- **ADD** — the seven new skills are tracked but installed in neither agent (`IV-02`). Until
  `./install.sh` is run, `*/SKILL.md` reads 27 while `~/.claude/skills` and `~/.codex/skills` read
  20, and none of the seven is invocable. Remove this entry once both counts read 27.
- **ADD** — `session-wrap-up` Phase 3d instructs a skill invocation while the `## Conventions` bullet
  still says `review-cycle` is the sole bounded orchestrator (`IMPL-19`, partial). Remove once the
  named second case lands or Phase 3d is rewritten inline.

### Pattern Clarifications

- `## Conventions`, "Skills normally hand off rather than invoke one another": the sentence is now
  ambiguous in practice. Whatever the resolution of `IMPL-19`, the rule should say explicitly
  whether a terminal, unlooped, non-delivery subordinate call from a context skill counts as
  orchestration — that is the exact question the round could not answer from the text.

### New Patterns to Document

- **A derived skill inventory, read at answer time** (`toolkit-help`): the live `name:`/`description:`
  frontmatter of every sibling `*/SKILL.md` plus the lifecycle glossary, never a fourth
  hand-maintained copy. Worth naming in `## Conventions` beside the three inventory regions, because
  it is the first consumer that would *break* if a region and the frontmatter disagreed.
- **A proposal artifact outside the lifecycle directories** (`docs/proposals/`): mints no identity,
  closes nothing, and is deliberately not parsed by the guard. Worth one line in `## Structure`.
- **A recorded zero in a falsifiability sample**: `A = 0` with the reason named is a passed sample; a
  walked card with no row is a skipped one. This round's 24 documentation-only cards are the first
  large set of them.

## Suggested Memory Updates

- **Working agreement** — when a card's DoD point is conditional on which of two forms the
  implementer chose, verification must first establish which form landed. `IMPL-19` looks complete
  under the inline reading and is one line short under the invocation reading, and the implemented
  text settles it by reusing the card's own words. Check the branch before checking the box.
- **Working agreement** — an empty reddened set from a probe is not evidence until the same mutation
  has been shown to be observable *somewhere*. Two of this round's four empty sets were artefacts
  (one bad mutation, one unmeasurable environment) and only one was a real inert guard.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`, `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-impl-report-20260819-2213.md`, Previous verification-chain head: `none`
- Scope: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24,IMPL-25,IMPL-26,IMPL-27,IMPL-28,IMPL-29}`, IV-01, IV-02, IV-03, IV-04
- State: `partial`
- Evidence: `9956742a1028091c56e34ca9a4bcd6b95f1a9c15`; both documented gate blocks re-run whole on Node 22 (`v22.22.3`) — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1203 tests`, `OK`, exit 0, four coverage floors at 94/89/84/85; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (687 findings, 483 cards, 141 open)`; `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`; plus 18 independently re-executed mutation probes through `references/scratch_workspace.py run-probes` at the exact 40-character target commit, with a clean owner closeout and a zero final audit
- Next: `/impl-guide docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md low`
