*plumbrule v12.0.1*

# Implementation Report — an unsupported Node major becomes a named non-measurement

**Delivery round:** `none` — see `Goal doc` below; this guide declares no Goal package
**Source:** `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md`
- **Source report:** `docs/audits/operator-findings-20260827-1604-node-runtime-support.md`
- **Goal doc:** `none` — measured, not assumed. `grep -n -i 'goal doc' docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md` returns nothing.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Invocation mode:** partial — this report covers `IMPL-2` and `IMPL-3` only. `IMPL-1` of the same guide was attempted and evidenced by an earlier report and is deliberately not re-claimed here.
- **Verification feedback:** `none`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none for these two cards` — `python3 references/finding_guard.py open` listed both as `not attempted` at this attempt's start, which is what made them the last genuinely unimplemented planned cards in the repository.
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md#{IMPL-2, IMPL-3}` — 2 refs, matching `## Card results` row for row.
- **Worker terminal receipts:** `not applicable — no worker was launched.` Both cards were implemented by the orchestrator directly in the primary checkout, so there is no worker whose terminal state could be recorded.
- **Ownership result:** one executor, so per-worker ownership is the whole set by construction. `IMPL-3` declared one file and changed exactly it. `IMPL-2` declared `CLAUDE.md`, `AGENTS.md`, `README.md` and `.github/workflows/tests.yml`; the first three were changed and the fourth was **not** — see `## Deviations from plan` item 2. Re-measured: `git diff --name-only 2fb90e7~1..2fb90e7` names exactly four paths.
- **Installation:** `not applicable` — no skill directory was added, renamed or removed. `ls -d */SKILL.md | wc -l` reads **31**, unchanged by these cards.
- **Result commit:** `967cdedd5067c5550945951c7c55cec1700ae00f`, proved with `git cat-file -e 967cdedd5067c5550945951c7c55cec1700ae00f^{commit}` (exit 0). The two cards' own delivery commit is `2fb90e7024dda5d72235c5002d9318d54462cac1`, of which this is a descendant; the result commit is the head at which the whole-tree reading below was taken with HEAD provably unmoved for the whole run.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code, orchestrating session, **no sub-agent launched**. Workspace mode: **primary checkout**, not an isolated worktree, stated rather than hidden — the worker protocol governs launched workers and none was launched. The tree was clean before each edit and every gate below ran on it.
- **Reasoning tier applied:** the guide asks `high` for `IMPL-2` and `standard` for `IMPL-3`. No agent was launched, so neither rung was resolved through a launch call; the executing session's own coordinates are read from its launch arguments rather than assumed — `ps -eo command` yields `--effort xhigh --model claude-opus-5`. Model: `claude-opus-5`. Effort: `xhigh`. Both halves named, neither inferred from the other; this is at or above both rungs the plan asked for. Degradations: none. Off-table cards: none.
- **Agent bases:** `not applicable` — no agent. The orchestrator's starting HEAD was `967cdedd5067c5550945951c7c55cec1700ae00f` for the report and `5047aea` for the edits, both resolving under `git cat-file -e`. This guide carries **no `**Base commit:**` line** — it predates that header field — so no base-ancestry condition is claimed from it.
- **Routing receipt:** task class `implementation`, two cards, route orchestrator-direct with no delegation, authority and capability the orchestrating session's own. Actual call: none — no launch surface was invoked. Workspace: primary checkout. Execution owner: the orchestrator; **verdict owner is the independent `/impl-verify` that follows this report**. Sources/assertions/seeded defects/open set: 2 exact source refs; 0 defects seeded outside each card's own falsifiability walk; the open set at the result commit is re-measured by `python3 references/finding_guard.py check --root . --base HEAD`, exit 0. Fallback/escalation: none.
- **Cost vector:** tokens — `unavailable`; this runtime reports no per-turn total and no sub-agent ran whose journal could carry one. Money — `unavailable`. Wall clock: the two cards were implemented between `5047aea` and `2fb90e7`, `2026-09-04T17:36` to `2026-09-04T17:44` by Git committer date — **about 8 minutes** for the edits, plus one full `npm run test` of 379 tests and one repeat of the three-module Python check. Coordination: 0 workflow launches, 0 agent launches, 0 cherry-picks, 0 retries. Prompt/context bytes shipped to workers: **0 B** — the number, not a pointer: no worker was launched, so no brief was generated.
- **Baseline tests:** `admitted with a stated mismatch`. This guide records **no whole-tree baseline of its own** — it predates the guide-header baseline requirement, and `grep -c 'Test baseline' ` on it returns 0 for these two cards. The class is therefore `baseline absent`, recorded rather than silently substituted: no figure was copied from another guide to stand in for one this guide never had. The nearest reading actually taken by this session is the `Final tests` row below, measured after the work rather than before it, and it is not offered as a baseline.
- **Final tests:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py`, Node v22.22.3, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, which **is** the declared result commit. HEAD was read before and after the run and is byte-identical on both sides, so the reading provably covers exactly this tree — an earlier attempt at this figure was discarded because commits landed while it ran and `tests.test_report_content_contract` sweeps committed reports. The two failing modules are `tests.test_report_content_contract` (12 failures) and `tests.test_gate_reader_scope_contract` (1), both red over defects of immutable committed artifacts, both operator-reserved, **neither touched by either card**. No baseline was widened or created for either.
- **Branch coverage (changed files):** `not applicable as a delta` — `IMPL-3` changed a JavaScript test file and `IMPL-2` changed three Markdown documents, none of them under a Python floor's include path. All five published Python floors nonetheless exit 0 at the result commit. Node native coverage was exercised by `npm run test`, whose nested coverage run this card's own change governs.
- **Mutation score (changed files):** `N/A` as a tool score — this repository runs no mutation-testing tool. The falsifiability evidence is the two applied-and-restored walks in `## Card walk`, both run by the orchestrator with sha256 restore proofs.
- **Managed-probe capacity evidence:** `not applicable` — no managed workspace was allocated.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated.
- **Source-integrity evidence:** every figure is a command and its output at the result commit. `git worktree list | wc -l` → **14**, one primary, so beyond it → **13**. `git tag -l 'impl-save/*' | wc -l` → **2**. `git branch --list 'worktree-wf_*' | wc -l` → **70**. `git status --porcelain` → **empty**. Limits: the 13 include one foreign worktree and this session's retained `wf_*` trees, none of them these cards'; the 2 tags predate this work; the 70 branches are retained rather than deleted. **Before/after pairs are `unavailable`** — no pre-card reading of the three counts was taken. No Git configuration, ref or administration state was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, all counters zero and `"violations": []`.
- **Total cards:** 2 attempted | ✅ 2 implemented | ❌ 0 | ⏸️ 0 | 0 with an unmet DoD bullet.
- **Cards merged (shared root cause):** none — both cards keep their own identity and their own row, although they share one commit because `IMPL-2`'s subject is the behaviour `IMPL-3` establishes.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md#IMPL-2` | implemented | `2fb90e7024dda5d72235c5002d9318d54462cac1`. The card's reader returns `NOT-FOUND`: the false cause it targets — "Node 26 changes the `node --test` reporter contract" — was already absent, and nothing had replaced it. The three published copies now carry the measured cause **by cross-reference** to `design-prototype/tools/README.md`, which owns that account ("later V8 versions can change branch counters without changing product behaviour"), never by restating it. Strongest test `python3 -m unittest tests.test_version_consistency` → **33 tests, OK**, which includes `test_every_documented_gate_block_copy_is_identical` and the two CI-copy tests the card's DoD names. `read_gate_blocks(ROOT)` returns three copies and `len(set(...)) == 1`. No coverage percentage entered the added prose. DoD bullet 5 measured rather than assumed: none of the three files is on any skill's mandatory path (`invocation_files` membership empty for all 31 skills), so no family maximum moved, and `tests.test_skill_behaviour.ContextCostTests` → 43 OK. |
| `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md#IMPL-3` | implemented | `2fb90e7024dda5d72235c5002d9318d54462cac1`. The card's reader moves **1 → 0**: no `skip:` in `design-prototype/tools/test/quality/executable-quality.test.js` is gated on the runtime any more. Only the `COVERAGE_INSTRUMENTED` half remains a skip, which is what the card requires — that one avoids a recursive coverage run and fires on the coverage major too. On an unsupported major the test now ends in a **named non-measurement** naming both majors, the shape the card cites from the Python resolver. Strongest test `npm run test` on Node v22.22.3 → **exit 0, tests 379, pass 374, fail 0**, with `npm run lint` and `npm run format:check` both exit 0. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `unit` — the three published copies stay byte-identical | `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md#IMPL-2` | `tests.test_version_consistency.test_every_documented_gate_block_copy_is_identical` | the measured cause appended after the pinned sentence in all three copies | **green** — 33 tests OK; `read_gate_blocks` yields one distinct block across `CLAUDE.md`, `AGENTS.md`, `README.md` |
| `mutation` — the pinned sentence reworded instead of extended | `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md#IMPL-2` | `tests.test_version_consistency` | `# Node.js 22 must be selected on PATH for comparable native coverage.` rewritten to fold the cause into it | **4 tests went red** — `test_every_documented_gate_is_fail_closed_and_names_node_22` for each of the three documents plus `test_documented_gate_contract_reddens_provenance_and_runtime_regressions`, whose message is `mutation target: '# Node.js 22 must be selected on PATH for comparable native coverage.\n'`. The sentence is held both as a required literal and as a mutation target, so the cause was appended after it instead. This was my own first attempt, measured and reverted, and it is the reason the final shape is what it is. |
| `unit` — the runtime-gated skip is gone | `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md#IMPL-3` | the card's own reader | `skip: COVERAGE_INSTRUMENTED \|\| !NODE_COVERAGE_RUNTIME_SUPPORTED` → `skip: COVERAGE_INSTRUMENTED` plus an explicit guard in the body | reader **1 → 0** |
| `mutation` — the host's major made unsupported | `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md#IMPL-3` | `node --test test/quality/executable-quality.test.js` | `const NODE_COVERAGE_MAJOR = 22;` → `= 26;` on a Node 22 host | `match` — **exit 1, fail 1, skipped 0**, and the failure names both majors: "the coverage package command is measured only on Node 26, and this run is on Node 22". Restored; sha256 equal to the pre-mutation bytes. This is the DoD bullet "distinguishable from the coverage major without comparing skip counts", measured rather than argued. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Neither card allocated a managed workspace, so the table is deliberately empty rather than absent.
Both cards' falsifiability evidence is the in-worktree apply/run/restore walks in `## Card walk`,
each with a sha256 restore proof.

## Deviations from plan

1. **`IMPL-3` restored the truth of a sentence `IMPL-1` had made false, which is why `IMPL-2`'s
   subject changed under it.** The guide states that the gate-block comment "this suite shells out to
   node and refuses any other major" is a statement of behaviour that `IMPL-1` falsifies. Measured
   after `IMPL-3`: the suite does refuse — an unsupported major now ends in a named failure rather
   than a silent skip — so the sentence is accurate again and needed no behavioural correction.
   `IMPL-2` therefore delivered the **cause**, which was genuinely missing, rather than the
   behavioural rewrite its step 2 anticipated.

2. **`.github/workflows/tests.yml` was not changed, and the card's premise about it was checked
   rather than obeyed.** Step 2 asks for the gate-block comments to move "with `tests.yml` as the
   fourth copy". Measured: `read_gate_blocks(ROOT)` covers **three** files and not `tests.yml`, and
   the two tests that do tie CI to the published block —
   `test_ci_runs_the_coverage_commands_the_docs_publish` and
   `test_ci_starts_the_suite_through_the_published_concurrent_runner` — bind the **commands**, not
   the comments. `grep -c "Node 22 must be on PATH" .github/workflows/tests.yml` returns 0 and
   always has. Adding a comment there would satisfy no test and change no behaviour, so it was not
   done and the reason is recorded here instead.

3. **Step 4's subject needed no change, and that was measured rather than assumed.**
   `handover/SKILL.md:156,182` names "Node 22 first on PATH for the full Python and native-coverage
   gates" as a precondition it prints. After `IMPL-1` and `IMPL-3` that is still exactly true: the
   gate accepts only 22 and now refuses any other major by name. The file was read and left
   unchanged.

## Findings this round produced that no card ordered

1. **These were the last two genuinely unimplemented planned cards in the repository, and finding
   that took a correction.** An earlier pass in this session read `finding_guard.py open`'s
   `not attempted` column as an implementation status and concluded the opposite twice — once
   treating this round's own unreported cards as unimplemented, and once treating two v6-IV cards as
   unimplemented when their own recorded readers were the misleading part. The column derives
   attempts from **implementation reports' card refs**, not from the tree. The rule that survives:
   a card's recorded reading is evidence about the finding, not a status field for the
   implementation — check the Definition of Done and the tests before concluding a card is undone.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610-impl-report-20260904-1820.md`
  using this exact implementation-report path; never discover or substitute it. The verifier's first
  job is `## Card walk`'s last row: re-apply the coverage-major mutation and confirm the run fails
  by name with `skipped 0`, rather than taking this report's word for it.
- `IMPL-1` of this guide is outside this report's subset and its evidence lives elsewhere.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md`
- Scope: `docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md#{IMPL-2, IMPL-3}`
- State: `implemented`
- Evidence: `967cdedd5067c5550945951c7c55cec1700ae00f`; strongest test `npm run test` on Node v22.22.3 → exit 0, 379 tests, fail 0, beside the whole-tree Python reading in `Final tests` and `python3 references/finding_guard.py check --root . --base HEAD` exit 0
- Next: `/impl-verify docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610-impl-report-20260904-1820.md`
