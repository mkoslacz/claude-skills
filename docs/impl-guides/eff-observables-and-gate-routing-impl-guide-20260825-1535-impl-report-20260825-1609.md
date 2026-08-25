# Implementation Report — admissible effect readings, and a gate terminator that routes

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`
- **Source report:** `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`, `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
- **Severity floor:** medium
- **Start profile:** promoted
- **Invocation mode:** initial/full (first attempt on this guide)
- **Verification feedback:** `none — initial/full attempt on this guide`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt on this guide`
- **Attempted card subset:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04`
- **Result commit:** `2c643c05525940acfc0b1c0c11e8436ec92a9825` (the last card's commit; each card also has its own, named per row in `## Card results`)
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Claude Code (`claude-desktop`, harness 2.1.237) on darwin 24.6.0. **Three sub-agents ran genuinely in parallel** — their harness launch timestamps are `2026-08-25T13:42:11.807Z`, `.808Z` and `.808Z` — over disjoint file sets in the shared working directory. `IMPL-03` and `IMPL-04` were given to **one** agent because both edit `tests/test_report_content_contract.py`, and the plan forbids one path under two agents; that constraint, not caution, is why three agents ran four cards.
- **Reasoning tier applied:** all three agents on model `claude-opus-5`, read from their harness launch records rather than asserted. `high`-tier cards (IMPL-01, IMPL-02) at effort `xhigh`; the `standard` pair carrying `**Starting profile:** promoted` (IMPL-03, IMPL-04) at effort `medium`, the recorded promoted rung for standard. Effort was per-agent, an explicit launch selector; the orchestrating session itself resolved to `claude-opus-5` / `xhigh`.
- **Agent bases:** all three reported `f24f6b6bf500e6d9e9255808b889bdbe8378f9fa` and each recomputed the worker-protocol digest `8a36796…65d5c` and matched it. The recovery contract's fast-forward arm was never reached. Each was told in advance that a sibling's in-flight edits would appear in `git status` and that this is not a dirty-tree stop condition — without that, the first agent to look would have stopped correctly and wrongly.
- **Routing receipt:** four implementation actions across three agents, plus one integration action. Sources: this guide and the four `EFF-nn` refs in its Handoff Scope; open set at start `98 / 761`. Route: the single surviving staged plan and guard reader. Authority: launched sub-agent per workstream at its declared tier. Expected base `f24f6b6` for all three; started HEAD identical in every case; workspace shared, with managed detached worktrees for probes. Execution owner is the orchestrating session; **verdict ownership is not claimed here** — independence comes from the separate fresh `/impl-verify`.
- **Cost vector:** tokens — 461,701 sub-agent output tokens, runtime-reported; money `unavailable`; wall clock — implementation **1,304 s across three concurrent agents**, against a sequential run of the same four cards that had reached 9 tool calls in the time the parallel one finished planning; integration gate timing recorded below; coordination — 3 sub-agent launches, 4 card handoffs, 0 waits, 1 recorded probe-prediction widening. **Prompt/context bytes of the families this round changed, at base and head**: `delivery` **122,274 B → 122,274 B** unchanged (`review-cycle/SKILL.md` is not its maximum; it moved 32,886 → 32,972 B, still 28 B under the 33,000 B per-file target); `review` **110,112 B → 110,112 B** unchanged; no ceiling moved, and every family's recorded maximum still matches a live remeasure byte-exactly.
- **Baseline tests:** 1,676 (the round-2 integration figure at the wave base).
- **Final tests:** **1,729** (`Ran 1729 tests in 370.8s across 38 modules (0 failed)`), against a 1,676 baseline — net **+53**, every one an addition. No test was deleted or weakened; the module count rose 37 → 38 with `tests/test_git_spawn_census.py`.
- **Branch coverage (changed files):** all four published floors measured on the delivered tree from one combined dataset and all exit 0: `references/finding_guard.py` (floor 91), `tools/*` (83), `references/scratch_workspace.py` (83), `references/review-cycle-phase-contract.py` (85). `tools/git_spawn_census.py` is new under `tools/*` and the floor still clears.
- **Mutation score (changed files):** N/A as a scalar — named falsifiability probes per bullet in `## Card walk`.
- **Managed-probe capacity evidence:** every batch carried explicit `max_live_owners`, `max_managed_bytes` and `min_free_bytes`; `IMPL-01` raised `max_live_owners` to 3 because two siblings could hold leases concurrently, which is the correct response to parallelism rather than a relaxation. Estimates by "git ls-tree blob sizes rounded to filesystem allocation unit 4096"; every owner closed clean with `restorations_verified` equal to its probe count and `reset_failures` 0.
- **Managed-probe owner closeout:** every owner closed `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`. **Two agents explicitly declined to treat their own `audit --assert-clean` reading as the wave-global zero check**, on the ground that siblings could allocate after they read it; the protocol assigns that check to the integrator, and it is recorded below.
- **Source-integrity evidence:** measured before report creation. Worktree count beyond the primary checkout: 2 (`git worktree list | wc -l` minus one), both pre-existing and foreign to this round. `impl-save/*` tag count: 0 (`git tag -l 'impl-save/*' | wc -l`). `worktree-wf_*` branch count: 0 (`git branch --list 'worktree-wf_*' | wc -l`). Untracked files 0; index, refs and local Git config unchanged. No shared Git administration was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → exit 0, `managed_path_count` 0, `allocated_bytes` 0, empty `violations`, `registry_path_divergence`, `duplicate_owners` and `private_object_stores` — taken by the integrator after all three agents reached a terminal state, which is why neither agent's own reading was accepted as this check.
- **Total cards:** 4 | ✅ 4 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | implemented | `db974b267d93b800ce418713666e32e4f4a6fa2c`; terminators named as `BLOCKED` beside the table **0 of 3 → 3 of 3**. The new contract test derives both groups from the terminator table's own cells rather than listing three names, so a fifth terminator is covered the day it is added. `review-cycle/SKILL.md` 32,972 B, 28 B under target. **`EFF-02`'s own reading is unchanged at `0 of 1` and could not move** — its only denominator is a committed, immutable ledger; the agent reported that rather than claiming movement. |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | implemented | `2c643c05525940acfc0b1c0c11e8436ec92a9825`; recorded recipe **0** (defect reproduced exactly), adapted `PATH` recipe **672**, and the new in-process census **672 git processes / 38 tests run**, exit 0. Five probes, all `match`. The census refuses an uncounted run: an unloadable module and a module collecting no tests each exit **2** with `measured: false`, verified independently by the integrator. |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03` | implemented | `46b6fe9`; the shipped predicate published as `cost_vector_reading()` with its documented command executed verbatim → `0 of 6` post-boundary carriers. Case-insensitivity demonstrated both ways; a report that merely quotes the field in a table carries no field. |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04` | implemented | `04e8387`; gated reading `len(narrow_to_unsettled(post, settled_report_paths()))`, and a **second, separate** reading carrying the ungated **178 reports / 169 field carriers / 165 resolving tier rows** with floors **8** and **16**. Blinding the parser still fires a floor under the gated reading. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | `tests.test_skill_behaviour.TerminalBlockOperatorRoutingTests` | replace the new clause with the old implication-only wording (`PROBE-A1`) | match — `test_every_blocked_terminator_is_named_as_one_beside_the_table` reddens |
| `edge 2` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | the same test, deriving groups from the table's own cells | none applied | `cited, not covered` — the test derives BLOCKED-closing and exempt terminators from the table rather than listing names, so `floor met` is named as excluded rather than left for the reader to subtract |
| `edge 3` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | `tools/skill_payload_budget.py` | none applied | `cited, not covered` — `review-cycle/SKILL.md` is 32,972 B, 28 B under the 33,000 B target, budget exit 0 |
| `edge 4` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | `git log -1 -- <ledger>` | none applied | `cited, not covered` — the committed ledger still names `0f13e60`; the card forbids touching it and nothing did |
| `edge 1` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `test_a_window_in_which_nothing_spawned_raises_rather_than_reporting_zero` | delete the `subprocess_spawns == 0` guard (`PROBE-C1`) | match — reddens that test **and** `test_it_restores_the_constructor_after_a_refusal`; the first prediction named only the former and was widened rather than the command narrowed |
| `edge 2` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `test_a_counter_that_observes_nothing_raises_rather_than_counting` | `if counter.git <= before:` → `if False:` (`PROBE-C4`) | match |
| `edge 3` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | the census output itself | none applied | `cited, not covered` — the run prints `git_processes` beside `tests_run`, so a fall in one is never readable as a fall in the other; verified by the integrator at 672 / 38 |
| `edge 1` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03` | `test_the_dimension_is_matched_whatever_its_case_or_number` | none applied | `cited, not covered` — demonstrated both ways, `Prompt/context bytes` and `prompt/context byte` |
| `edge 2` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03` | `test_a_report_only_quoting_the_field_in_a_table_carries_no_field` | none applied | `cited, not covered` — a report quoting the dimension without a `Cost vector` field bullet is not a subject, which is what made the pre-package census drift 15 of 15 → 15 of 16 |
| `edge 3` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03` | `cost_vector_reading()` run through its own published command | none applied | `cited, not covered` — the documented command was executed verbatim and printed `0 of 6`; a bullet naming the dimension with no number is a defect |
| `edge 1` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04` | the two readings, reported separately | none applied | `cited, not covered` — gated count and, as a second row, ungated 178 / 169 / 165 with floors 8 and 16; never collapsed into one number |
| `edge 2` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04` | `POST_RULE_REPORT_FLOOR` / `POST_RULE_TIER_ROW_FLOOR` under the gated reading | blind the field parser, then the resolution predicates | match — each fires its own floor under the gated reading as under the ungated one |
| `edge 3` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04` | the closed finding's row | none applied | `cited, not covered` — only `tests/test_report_content_contract.py` changed; `…-delivery-authoring-waste.md#OP-03` is byte-identical to its committed form |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-C1` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `tools/git_spawn_census.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICBpZiBzdWJwcm9jZXNzX3NwYXducyA9PSAwOlxuICAgICAgICByYWlzZSBDZW5zdXNFcnJvcihcbiAgICAgICAgICAgIGZcInRoZSBjb3VudGVyIG9ic2VydmVkIG5vIHNwYXduIG9mIGFueSBwcm9ncmFtIHdoaWxlIHsnLCAnLmpvaW4obW9kdWxlcyl9IFwiXG4gICAgICAgICAgICBmXCJyYW4ge3Jlc3VsdC50ZXN0c1J1bn0gdGVzdHMsIGFsdGhvdWdoIGl0cyBjYW5hcnkgd2FzIHNlZW47IGVpdGhlciB0aGUgXCJcbiAgICAgICAgICAgIFwiY291bnRlciB3YXMgZGlzcGxhY2VkIGluc2lkZSB0aGUgbWVhc3VyZWQgd2luZG93IG9yIHRoZSBtb2R1bGUgc3Bhd25zIFwiXG4gICAgICAgICAgICBcIm5vdGhpbmcgYXQgYWxsLCBhbmQgbmVpdGhlciBpcyBhIG1lYXN1cmVtZW50IG9mIGEgcHJvY2VzcyBjb3VudFwiXG4gICAgICAgIClcbiIsInRhcmdldCI6InRvb2xzL2dpdF9zcGF3bl9jZW5zdXMucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 2c643c05525940acfc0b1c0c11e8436ec92a9825 --owner worker:impl02 --spec impl02-probes-final.json --max-live-owners 3 --max-managed-bytes 3000000000 --min-free-bytes 3000000000 --json` | match | `test_a_window_in_which_nothing_spawned_raises_rather_than_reporting_zero`, `test_it_restores_the_constructor_after_a_refusal` |
| `PROBE-C2` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `tools/git_spawn_census.py` | `probe-payload:v1:eyJhZnRlciI6IjpcbiIsImJlZm9yZSI6IiAgICBpZiAiLCJuZXciOiJGYWxzZSIsIm9sZCI6Im5vdCByZXN1bHQud2FzU3VjY2Vzc2Z1bCgpIiwidGFyZ2V0IjoidG9vbHMvZ2l0X3NwYXduX2NlbnN1cy5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 2c643c05525940acfc0b1c0c11e8436ec92a9825 --owner worker:impl02 --spec impl02-probes-final.json --max-live-owners 3 --max-managed-bytes 3000000000 --min-free-bytes 3000000000 --json` | match | `test_a_failing_run_raises_rather_than_reporting_its_partial_count` |
| `PROBE-C3` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `tools/git_spawn_census.py` | `probe-payload:v1:eyJhZnRlciI6IjpcbiIsImJlZm9yZSI6IiAgICBpZiAiLCJuZXciOiJGYWxzZSIsIm9sZCI6InJlc3VsdC50ZXN0c1J1biA9PSAwIiwidGFyZ2V0IjoidG9vbHMvZ2l0X3NwYXduX2NlbnN1cy5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 2c643c05525940acfc0b1c0c11e8436ec92a9825 --owner worker:impl02 --spec impl02-probes-final.json --max-live-owners 3 --max-managed-bytes 3000000000 --min-free-bytes 3000000000 --json` | match | `test_a_module_collecting_no_tests_raises_rather_than_reporting_zero` |
| `PROBE-C4` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `tools/git_spawn_census.py` | `probe-payload:v1:eyJhZnRlciI6ImU6XG4iLCJiZWZvcmUiOiIgICAgaWYgIiwibmV3IjoiRmFscyIsIm9sZCI6ImNvdW50ZXIuZ2l0IDw9IGJlZm9yIiwidGFyZ2V0IjoidG9vbHMvZ2l0X3NwYXduX2NlbnN1cy5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 2c643c05525940acfc0b1c0c11e8436ec92a9825 --owner worker:impl02 --spec impl02-probes-final.json --max-live-owners 3 --max-managed-bytes 3000000000 --min-free-bytes 3000000000 --json` | match | `test_a_counter_that_observes_nothing_raises_rather_than_counting` |
| `PROBE-C5` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `tools/git_spawn_census.py` | `probe-payload:v1:eyJhZnRlciI6IjpcbiIsImJlZm9yZSI6IiAgICAgICAgICAgIGlmICIsIm5ldyI6IkZhbHNlIiwib2xkIjoiZXhlY3V0YWJsZSBpcyBOb25lIGFuZCBsZW4ocmVzdCkgPj0gMiIsInRhcmdldCI6InRvb2xzL2dpdF9zcGF3bl9jZW5zdXMucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 2c643c05525940acfc0b1c0c11e8436ec92a9825 --owner worker:impl02 --spec impl02-probes-final.json --max-live-owners 3 --max-managed-bytes 3000000000 --min-free-bytes 3000000000 --json` | match | `test_it_reads_executable_when_it_is_passed_positionally` |

## Architectural changes

- **A durable, executable reading replaces three prose recipes.** `tools/git_spawn_census.py` counts
  git spawns **in-process** rather than through `PATH`, so no entry-point change and no concurrent
  sibling can displace it; `cost_vector_reading()` and the gated corpus reading are published
  spellings of predicates the implementation already shipped. Each is executable from the repository,
  so a future `outcome-review` runs the reading instead of re-deriving one.
- **An uncounted run is now a typed refusal.** The census proves its counter live with a canary
  before the measured window, then refuses on four distinct paths — unloadable module, no tests
  collected, a failing run, and a window in which nothing spawned — each with its own named test.
  Exit 2, `measured: false`, and an error saying which. It cannot report `0` for "nothing was
  measured".
- **Two readings, never one number.** The corpus effect is reported as the gated count *and*, as a
  separate row, the ungated count with both floor values, so the parser-drift alarm stays visible.
- **The terminator table's own cells derive the contract test's subject groups**, rather than a
  literal list of three names, so a fifth terminator is covered the day someone adds one.

## Warnings

- **A contract test that reads another agent's file off disk can flake under parallelism.** The
  `IMPL-03` agent hit `ReviewCycleTerminationContractTests…` failing with `5 numbered heading(s)
  against 6 recorded keyword(s)` while the `IMPL-01` agent was mid-edit of `review-cycle/SKILL.md`.
  It re-ran immediately after and passed, and the post-commit module run is green. The failure was
  real, transient, and correctly attributed rather than retried blindly.
- `impl-verify/SKILL.md` remains at **9 B** of margin to the 33,000 B per-file target; the operator
  chose option A (no action now) on 2026-08-25, so the next card touching it will meet a red budget.
- `review-cycle/SKILL.md` now sits at 32,972 B — **28 B** of margin.

## CLAUDE.md Changes Made

None. This round published readings and a rule inside the artifacts that own them — the delivery
skill's own terminator section and executable modules — rather than adding prose to a file no
delivery author reads while writing a report. No new architecture, gotcha or shared mechanism arose
that CLAUDE.md does not already carry.

## Deviations from plan

1. **The guide planned two parallel waves; the operator asked for parallel and got three concurrent
   agents over four cards.** `IMPL-03` and `IMPL-04` share
   `tests/test_report_content_contract.py`, and the plan forbids one path under two agents, so they
   went to one owner in card order. That is a constraint of the file layout, not a scheduling
   preference. Measured: 1,304 s for all four cards.
2. **Three concurrency hazards had to be stated in the briefs, and two of them would have stopped an
   agent that followed the contract correctly.** A sibling's in-flight edits appear in
   `git status --porcelain`, which reads as a dirty tree and is a stop condition under the recovery
   contract; `.git/index.lock` contention makes `git commit` fail transiently; and a `PATH`-shim
   process counter would have counted siblings' subprocesses. The third is why `IMPL-02` was
   directed to the in-process counter its card already preferred — under parallelism that preference
   became a requirement.
3. **`IMPL-01` committed with the pathspec form (`git commit -- <paths>`)**, unprompted, because a
   sibling already had files staged in the shared index and the index form would have swallowed
   them. This was not in the brief.
4. **`IMPL-01` reverted its own first byte payment.** Folding `### 6. Why zero is not the default
   terminator` into the section's opening sentence reddened
   `ReviewCycleTerminationContractTests.test_the_termination_contract_boundary_and_gate_list_are_guarded`,
   which pins a deliberate bijection between the termination keywords and the section's numbered
   headings — and whose own comment names "a numbered element deleted from the skill" as one of the
   defects it exists to catch. The agent reverted rather than edit a file outside its `#### Scope`.
5. **`IMPL-02` ran five probes its card never asked for**, on the ground that every DoD point there
   is a "does not silently return zero" claim and a green test proves nothing about a guard nobody
   removed. One prediction was **incomplete** and reported as a `mismatch` first: deleting the
   zero-spawn guard also reddened a restoration test. It widened the predicted set and re-ran to a
   clean `match` rather than narrowing the command — the documented `PROBE-B2` shape.
6. **`IMPL-03`'s denominator is 6, not the 7 the guide recorded**, because the reading derives a live
   set rather than a hard-coded one and the boundary advanced between the guide and the card. The
   defective count is `0` either way. **`IMPL-04`'s gated value is 0, not 2**, for the same reason —
   its own commit settled the outstanding subjects.
7. **`EFF-02`'s observable did not move, and `IMPL-01` said so.** Its only denominator is the
   committed, immutable ledger of this cycle's own gate terminator; the reading stays `0 of 1` until
   a *future* driven turn terminates `BLOCKED` and names `guide-me`. The agent wrote that reporting
   movement would be a fabrication. The repair is prospective by construction, exactly as the card
   states.
8. **Two agents declined to treat their own `audit --assert-clean` reading as the wave-global zero
   check**, because siblings could allocate after they read it. The protocol assigns that check to
   the integrator and it is recorded in `## Summary`.

## Failed / skipped cards

None. Four cards attempted, four implemented.

## Follow-up

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`
  using this exact implementation-report path; never discover or substitute it.
- `EFF-02` closes only when a future driven turn terminates `BLOCKED` and its own ledger names
  `guide-me`. Nothing in this round could close it, and nothing pretended to.

## Handoff

- Source: `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`
- Scope: `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04`
- State: `implemented`
- Evidence: `2c643c05525940acfc0b1c0c11e8436ec92a9825`; `python3 tools/concurrent_test_run.py` → `Ran 1729 tests in 370.8s across 38 modules (0 failed)`; four coverage floors 91/83/83/85 all exit 0; `finding_guard.py check` ok; skill budget, ruff format, ruff check, mypy and shellcheck all exit 0; Node 22 block green — `npm ci`, audit policy `accepted 0 advisory paths with 0 approved exceptions`, `npm run test`, `npm run test:coverage`, `format:check` and `lint` all exit 0. Taken at load averages 84.7 → 67.0, i.e. **contended**, from unrelated host work
- Next: `/impl-verify docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`
