# Implementation Report — the kept v11/v12 backlog

**Toolkit version:** 9.0.0
**Guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
**Generated:** 2026-08-19 01:09:00
**Cards attempted:** all 37
**Previous verification-chain head:** none — this is the first implementation attempt on this guide
**Result commit:** `f23568e`
**Base:** `377c5f3`
**Reasoning tier:** standard for workstreams B, C, D, E, F, I, K; high for A, G, H, J
**Runtime profile:** default

## What was run

Eleven workstream agents plus one carried repair, all in one guide execution wave, each in its own
isolated worktree, each restricted to a declared file set. The partition held: **no two workstreams
wrote the same file**, and all twelve cherry-picks applied without a single conflict. Every agent
stayed inside its ownership list.

Two agents reported reading `3cdd818` as their first HEAD rather than the expected `377c5f3`, found
their tree clean and their HEAD an ancestor, and took the one authorised recovery
(`git merge --ff-only`). Both reported the HEAD they first read, as the brief required.

## The integration defect — found by the merged-tree run and by nothing else

This is the finding of the round, and it is a vindication of a rule this repository wrote down after
paying for it twice.

Workstream **G**'s `IMPL-24` added a containment check to `design-prototype/tools/comments.js` so
that every dump destination — not only the default one — must resolve inside the prototype root.
Workstream **J**'s `IMPL-35` added a sweep asserting that **no pipeline tool re-implements the
containment check `converter-policy.js` owns**. Both cards are correct. Both were green on their own
targeted tests. Each was measured at a base where the other's change did not exist, and at that base
`comments.js` carried no containment check at all.

Merged, G's new `pathWithinRoot` is precisely the shape J's new sweep forbids:

```text
not ok 110 - no pipeline tool re-implements the containment check converter-policy.js owns
    these tools must call resolveContainedPath instead: tools/comments.js
```

`npm run test` came back **356 tests / 350 pass / 2 fail**, and `npm run test:coverage` exited 1 —
the second failure being the same test reached through the nested coverage run, not an independent
one. Neither agent could have seen this: each ran the correct targeted tests for its own cards.

The repair is the one both cards were reaching for: `comments.js` now calls `resolveContainedPath`,
so one module owns containment and the dump's `--out` is governed by the same rule as every other
prototype path. The CLI's observable behaviour and its refusal message are unchanged. The boundary is
stricter in the directions `converter-policy` already refuses — `..` anywhere, empty segments,
backslashes, the root itself — and no fixture, template or test in the repository uses those shapes.

After the repair: **356 tests / 352 pass / 0 fail / 4 skipped**, `npm run test:coverage` rc 0 with a
passing receipt, `format:check` and `lint` rc 0.

## Eight readings in the guide are defective, and the guide is where the defect lives

All 39 readings were re-run on the integration head. **Thirty-one inverted exactly as the guide
predicted.** Eight did not — and in every one of the eight, what failed to move is the *reading*,
not the card. Each is recorded below with a sound re-measurement that confirms the card landed.

They are worth naming rather than quietly re-anchoring, because they are three of the inadmissible
observable shapes `CLAUDE.md` already lists, committed by the author of a guide that warns about
them in its own scope section:

- **Assuming stdout is non-empty** (`v12#CR-08`, `v11#CR-55`). Both cards make the guard fail closed.
  The guard then prints nothing to stdout and the reading raises `IndexError` — a crash that is
  itself evidence the fix landed, but a reading that reports it as a failure.
- **Pinning a spelling rather than a behaviour** (`v11#CR-67`, `v12#CR-33`, `v11#CR-46`,
  `v11#CR-28`). `close(` versus `closeQuietly(`; a literal `DESTRUCTIVE_ALLOWLIST_ENTRIES` block the
  card replaced with a derived function; a `sprawdzono` line the card adds a `WARN` line *beside*
  rather than changing.
- **Measuring a proxy the fix legitimately does not move** (`v11#CR-78`, `v12#CR-19`, `IV#pipe`).
  `v11#CR-78`'s reading watches `elementFor`'s fallback, which the card deliberately keeps — the
  defect was the *scroll path* reaching it. `v12#CR-19`'s reading looks for a family name as a
  literal substring in test source, and the card's guard derives the family set at runtime, so no
  literal appears. `IV#pipe`'s reading measures `_cells`, and the card took the other legal
  direction the DoD offered.

Two agents flagged this themselves before the integration run — workstream C called out both of its
literal-substring readings — which is the behaviour the brief asked for and got.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-01` | implemented | `f23568e`; `v12#CR-08` — the guide's reading is defective (see `## Reading deltas`); sound re-measurement: rc 1, stdout empty, stderr `ERROR: … guide.md mints IMPL-01 and records its own outcome for it; only an independent artifact judges a card` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-02` | implemented | `f23568e`; `v12#CR-07` reading now `[]` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-03` | implemented | `f23568e`; `v11#CR-55` — the guide's reading is defective (see `## Reading deltas`); sound re-measurement: rc 1, `ERROR: … finding IDs are case-sensitive, so these first cells create no identity and nothing else warns: cr-07; write CR-07` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-04` | implemented | `f23568e`; `v11#CR-39` reading now `{'analyze_docstring': True, 'inline_decision_mutations': 0}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-05` | implemented | `f23568e`; `v12#CR-26` reading now `destructive_allowlist_entries 0 of 7 hostile spellings admitted`; `v11#CR-28` — the guide's reading is defective (see `## Reading deltas`); sound re-measurement: `detector: destructive_allowlist_entries &#124; documented-destructive but unguarded: []` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-06` | implemented | `f23568e`; `v12#CR-39` reading now `coverage settings: ['Bash(npm run test:coverage*)', 'Bash(python3 -m coverage*)'] baseline-allowlist: ['Bash(python3 -m coverage*)'] / shellcheck settings: ['Bash(shellch`; `v11#CR-54` reading now `coverage settings: ['Bash(npm run test:coverage*)', 'Bash(python3 -m coverage*)'] baseline-allowlist: ['Bash(python3 -m coverage*)'] / shellcheck settings: ['Bash(shellch` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-07` | implemented | `f23568e`; `v11#CR-61` reading now `{'misspelled_wdroz_present': False, 'correct_wdroz_present': True}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-08` | implemented | `f23568e`; `v11#CR-33` reading now `skills that launch agents without reaching runtime-execution: ['review-cycle']` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-09` | implemented | `f23568e`; `v12#CR-16` reading now `review_cycle_cites_severity_mapping=2 / lcr_skill_emoji_crit_rows=0 / mapping_rows_claiming_lcr_emoji=1` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-10` | implemented | `f23568e`; `v12#CR-19` — the guide's reading is defective (see `## Reading deltas`); sound re-measurement: `derived families: ['conversion', 'legal', 'ux']` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-11` | implemented | `f23568e`; `v11#CR-32` reading now `declared but never the expected winner: []` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-12` | implemented | `f23568e`; `v11#CR-57` reading now `precondition symbols: ['tools/launch_preconditions.py::parse_ownership'] &#124; tools cited in the adapter: ['tools/launch_preconditions.py']` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-13` | implemented | `f23568e`; `v12#CR-25` reading now `'v3' ['brain-memory/setup/templates/claude-session-start.sh', 'brain-memory/setup/templates/codex-session-start.sh'] / 'v[0-9]+' ['brain-memory/setup/lib.sh'] / uninstall` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-14` | implemented | `f23568e`; `v11#CR-45` reading now `BACKUPS writes: 1 &#124; BACKUPS reads: 1 / die() names a backup: True &#124; ERR trap: False` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-15` | implemented | `f23568e`; `v11#CR-46` — the guide's reading is defective (see `## Reading deltas`); sound re-measurement: `WARN sesje: pominięto 3 plik(ów) *.md niepasujących do wzorca nazwy sesji (bez __manifest.md)` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-16` | implemented | `f23568e`; `v11#CR-47` reading now `notes=5 awk_invocations=17` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-17` | implemented | `f23568e`; `v11#CR-23` reading now `dependabot.yml exists: True uncovered ecosystems: []` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-18` | implemented | `f23568e`; `v11#CR-49` reading now `{'jobs': ['markdown-toolkit', 'prototype-tools'], 'without_timeout': []}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-19` | implemented | `f23568e`; `v12#CR-37` reading now `discovered skills: 20 missing from README ## Skills: [] / README still claims it updates only links it owns: False` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-20` | implemented | `f23568e`; `v11#CR-11` reading now `{"boundedRead":true,"boundedInflate":true,"barePakoInflateRaw":0,"bareJsonParseOfReadFile":0}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-21` | implemented | `f23568e`; `v11#CR-43` reading now `{"runOptionKeys":["killSignal","stdio","timeout"],"timeoutMentions":2,"importsResourceBudget":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-22` | implemented | `f23568e`; `v11#CR-44` reading now `{"stagingPrefixes":["figschema-","figout-"],"finallyBlocks":3,"rmSyncCalls":4}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-23` | implemented | `f23568e`; `v12#CR-12` reading now `{"counterfeitHeadings":1,"rawHtmlAuthor":0}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-24` | implemented | `f23568e`; `v11#CR-71` reading now `{"ignoreGuardConditionalOnDefaultOut":false,"ensureDefaultDumpIgnoredCalls":0}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-25` | implemented | `f23568e`; `v11#CR-14` reading now `../templates/proto-comments.js prettier=../prettier.config.cjs eslint_rules=7 / ../templates/proto-discussion.js prettier=../prettier.config.cjs eslint_rules=7 / ../templ` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-26` | implemented | `f23568e`; `v12#CR-11` reading now `quality/check-npm-audit.js eslint_rules=7 / quality/run-node-coverage.js eslint_rules=7 / quality/check-node-coverage.js eslint_rules=7` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-27` | implemented | `f23568e`; `v11#CR-75` reading now `privateOrphanUpdate(this.store, thread.id, false), false) / privateOrphanUpdate(this.store, thread.id, true), true)` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-28` | implemented | `f23568e`; `v11#CR-78` — the guide's reading is defective (see `## Reading deltas`); sound re-measurement: `{"positionPinsCallsElementFor":false,"positionPinsUsesCache":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-29` | implemented | `f23568e`; `v11#CR-66` reading now `{"detachedSpawn":true,"killSignals":["SIGTERM","SIGKILL"],"groupKill":false,"frameTimeoutSymbol":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-30` | implemented | `f23568e`; `v11#CR-74` reading now `{"optionKeys":["cwd","detached","maxBuffer","timeout"],"timeout":true,"maxBuffer":true,"etimedoutHandled":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-31` | implemented | `f23568e`; `v12#CR-33` reading now `{"statSyncCalls":0,"lstatSyncCalls":2,"containmentCheck":false}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-32` | implemented | `f23568e`; `v11#CR-67` — the guide's reading is defective (see `## Reading deltas`); sound re-measurement: `{"finallyClosesPageAndBrowser":true,"boundedCleanup":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-33` | implemented | `f23568e`; `v11#CR-52` reading now `UNAPPROVED_ADVISORY: advisory 110001 in package fixture-package at node_modules/fixture-package (severity: high, range: unknown) — audit read from /var/folders/w8/wcgmrhf` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-34` | implemented | `f23568e`; `v11#CR-70` reading now `{"captureTimeoutOption":true,"awaitedPageEvaluate":0,"racedWithDeadline":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-35` | implemented | `f23568e`; `v12#CR-13` reading now `` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-36` | implemented | `f23568e`; `IV#pipe` — the guide's reading is defective (see `## Reading deltas`); sound re-measurement: both skills carry the same 90 B sentence: ``Write a literal `&#124;` inside Target or Payload as the entity `&amp;#124;`; `\&#124;` is not honoured.`` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-37` | implemented | `f23568e`; `IV#named` reading now `a cell naming only a refusal code is accepted: False` |

## Reading deltas

All 39 readings re-run on the integration head. Thirty-one inverted as the guide predicted; the
eight marked **reading defective** are analysed above — in each, the card landed and the reading
is what failed to move.

| Source ref | At emission | Now | |
|---|---|---|---|
| `docs/audits/code-review-report-v12.md#CR-08` | `a guide that verifies its own card: open findings: 0 / 1 &#124; rc 0 &#124; stderr (none)` | `Traceback (most recent call last): /   File "<string>", line 8, in <module> /     print("a guide that verifies its own c` | **reading defective** |
| `docs/audits/code-review-report-v12.md#CR-07` | `['docs/impl-guides/g.md#IMPL-01'] — the card that disclaims CR-02 is credited with planning it; the fixed value is ['no ` | `[]` | inverted |
| `docs/audits/code-review-report-v11.md#CR-55` | `open findings: 1 / 1 &#124; cr-07 named anywhere: False` | `Traceback (most recent call last): /   File "<string>", line 6, in <module> /     print(r.stdout.splitlines()[0], "&#124` | **reading defective** |
| `docs/audits/code-review-report-v11.md#CR-39` | `{'analyze_docstring': False, 'inline_decision_mutations': 3}` | `{'analyze_docstring': True, 'inline_decision_mutations': 0}` | inverted |
| `docs/audits/code-review-report-v12.md#CR-26` | `literal-set 7 of 7 hostile spellings admitted` | `destructive_allowlist_entries 0 of 7 hostile spellings admitted` | inverted |
| `docs/audits/code-review-report-v11.md#CR-28` | `documented-destructive but unguarded: ['git checkout*', 'git clean*', 'git merge*', 'git push*', 'git reset*', 'npm vers` | `documented-destructive but unguarded: ['cd *', 'chmod *', 'chown *', 'cp *', 'find *', 'git checkout*', 'git clean*', 'g` | **reading defective** |
| `docs/audits/code-review-report-v12.md#CR-39` | `coverage settings: ['Bash(npm run test:coverage*)', 'Bash(python3 -m coverage*)'] baseline-allowlist: [] / shellcheck se` | `coverage settings: ['Bash(npm run test:coverage*)', 'Bash(python3 -m coverage*)'] baseline-allowlist: ['Bash(python3 -m ` | inverted |
| `docs/audits/code-review-report-v11.md#CR-54` | `coverage settings: ['Bash(npm run test:coverage*)', 'Bash(python3 -m coverage*)'] baseline-allowlist: [] / shellcheck se` | `coverage settings: ['Bash(npm run test:coverage*)', 'Bash(python3 -m coverage*)'] baseline-allowlist: ['Bash(python3 -m ` | inverted |
| `docs/audits/code-review-report-v11.md#CR-61` | `{'misspelled_wdroz_present': True, 'correct_wdroz_present': False}` | `{'misspelled_wdroz_present': False, 'correct_wdroz_present': True}` | inverted |
| `docs/audits/code-review-report-v11.md#CR-33` | `skills that launch agents without reaching runtime-execution: ['extended-code-review', 'learn-project', 'redo-code-revie` | `skills that launch agents without reaching runtime-execution: ['review-cycle']` | inverted |
| `docs/audits/code-review-report-v12.md#CR-16` | `review_cycle_cites_severity_mapping=0 / lcr_skill_emoji_crit_rows=0 / mapping_rows_claiming_lcr_emoji=1` | `review_cycle_cites_severity_mapping=2 / lcr_skill_emoji_crit_rows=0 / mapping_rows_claiming_lcr_emoji=1` | inverted |
| `docs/audits/code-review-report-v12.md#CR-19` | `area families no test names: ['conversion', 'legal', 'ux']` | `area families no test names: ['conversion', 'legal']` | **reading defective** |
| `docs/audits/code-review-report-v11.md#CR-32` | `declared but never the expected winner: ['merge-reviews', 'open-threads']` | `declared but never the expected winner: []` | inverted |
| `docs/audits/code-review-report-v11.md#CR-57` | `precondition symbols: [] &#124; tools cited in the adapter: []` | `precondition symbols: ['tools/launch_preconditions.py::parse_ownership'] &#124; tools cited in the adapter: ['tools/laun` | inverted |
| `docs/audits/code-review-report-v12.md#CR-25` | `'v3' [templates/claude-session-start.sh, templates/codex-session-start.sh] / 'v[0-9]+' [doctor.sh, setup.sh] / 'v[12]' [` | `'v3' ['brain-memory/setup/templates/claude-session-start.sh', 'brain-memory/setup/templates/codex-session-start.sh'] / '` | inverted |
| `docs/audits/code-review-report-v11.md#CR-45` | `BACKUPS writes: 1 &#124; BACKUPS reads: 0 / die() names a backup: False &#124; ERR trap: False` | `BACKUPS writes: 1 &#124; BACKUPS reads: 1 / die() names a backup: True &#124; ERR trap: False` | inverted |
| `docs/audits/code-review-report-v11.md#CR-46` | `OK   sesje: sprawdzono 0 wpisów; kontrakt 3: 0   (three contract-conforming notes are present)` | `OK   sesje: sprawdzono 0 wpisów; kontrakt 3: 0` | **reading defective** |
| `docs/audits/code-review-report-v11.md#CR-47` | `notes=5 awk_invocations=117` | `notes=5 awk_invocations=17` | inverted |
| `docs/audits/code-review-report-v11.md#CR-23` | `dependabot.yml exists: False uncovered ecosystems: [('github-actions', '/'), ('npm', '/design-prototype/tools'), ('pip',` | `dependabot.yml exists: True uncovered ecosystems: []` | inverted |
| `docs/audits/code-review-report-v11.md#CR-49` | `{'jobs': ['markdown-toolkit', 'prototype-tools'], 'without_timeout': ['markdown-toolkit', 'prototype-tools']}` | `{'jobs': ['markdown-toolkit', 'prototype-tools'], 'without_timeout': []}` | inverted |
| `docs/audits/code-review-report-v12.md#CR-37` | `discovered skills: 20 missing from README ## Skills: ['review-cycle'] / README still claims it updates only links it own` | `discovered skills: 20 missing from README ## Skills: [] / README still claims it updates only links it owns: False` | inverted |
| `docs/audits/code-review-report-v11.md#CR-11` | `{"boundedRead":false,"boundedInflate":false,"barePakoInflateRaw":1,"bareJsonParseOfReadFile":3}` | `{"boundedRead":true,"boundedInflate":true,"barePakoInflateRaw":0,"bareJsonParseOfReadFile":0}` | inverted |
| `docs/audits/code-review-report-v11.md#CR-43` | `{"runOptionKeys":["stdio"],"timeoutMentions":0,"importsResourceBudget":false}` | `{"runOptionKeys":["killSignal","stdio","timeout"],"timeoutMentions":2,"importsResourceBudget":true}` | inverted |
| `docs/audits/code-review-report-v11.md#CR-44` | `{"stagingPrefixes":["figschema-","figout-"],"finallyBlocks":1,"rmSyncCalls":2}` | `{"stagingPrefixes":["figschema-","figout-"],"finallyBlocks":3,"rmSyncCalls":4}` | inverted |
| `docs/audits/code-review-report-v12.md#CR-12` | `{"counterfeitHeadings":2,"rawHtmlAuthor":1}` | `{"counterfeitHeadings":1,"rawHtmlAuthor":0}` | inverted |
| `docs/audits/code-review-report-v11.md#CR-71` | `{"ignoreGuardConditionalOnDefaultOut":true,"ensureDefaultDumpIgnoredCalls":2}` | `{"ignoreGuardConditionalOnDefaultOut":false,"ensureDefaultDumpIgnoredCalls":0}` | inverted |
| `docs/audits/code-review-report-v11.md#CR-14` | `each of proto-comments.js / proto-discussion.js / proto-tools.js: prettier=none eslint_rules=unreachable` | `../templates/proto-comments.js prettier=../prettier.config.cjs eslint_rules=7 / ../templates/proto-discussion.js prettie` | inverted |
| `docs/audits/code-review-report-v12.md#CR-11` | `all three quality/*.js files: eslint_rules=0` | `quality/check-npm-audit.js eslint_rules=7 / quality/run-node-coverage.js eslint_rules=7 / quality/check-node-coverage.js` | inverted |
| `docs/audits/code-review-report-v11.md#CR-75` | `privateOrphanUpdate(this.store, thread.id, false).catch(() => {}) and privateOrphanUpdate(this.store, thread.id, true).c` | `privateOrphanUpdate(this.store, thread.id, false), false) / privateOrphanUpdate(this.store, thread.id, true), true)` | inverted |
| `docs/audits/code-review-report-v11.md#CR-78` | `{"fullDocumentSweepInElementFor":true,"innerTextReadsPerCandidate":1,"scrollHandlerCoalesced":false}` | `{"fullDocumentSweepInElementFor":true,"innerTextReadsPerCandidate":1,"scrollHandlerCoalesced":false}` | **reading defective** |
| `docs/audits/code-review-report-v11.md#CR-66` | `{"detachedSpawn":false,"killSignals":["SIGKILL"],"groupKill":false,"frameTimeoutSymbol":true}` | `{"detachedSpawn":true,"killSignals":["SIGTERM","SIGKILL"],"groupKill":false,"frameTimeoutSymbol":true}` | inverted |
| `docs/audits/code-review-report-v11.md#CR-74` | `{"optionKeys":["cwd"],"timeout":false,"maxBuffer":false,"etimedoutHandled":false}` | `{"optionKeys":["cwd","detached","maxBuffer","timeout"],"timeout":true,"maxBuffer":true,"etimedoutHandled":true}` | inverted |
| `docs/audits/code-review-report-v12.md#CR-33` | `{"statSyncCalls":2,"lstatSyncCalls":0,"containmentCheck":false}` | `{"statSyncCalls":0,"lstatSyncCalls":2,"containmentCheck":false}` | inverted |
| `docs/audits/code-review-report-v11.md#CR-67` | `{"browserClosedOnDeadline":false,"deadlineSymbol":true,"launchRaced":true}` | `{"browserClosedOnDeadline":false,"deadlineSymbol":true,"launchRaced":false}` | **reading defective** |
| `docs/audits/code-review-report-v11.md#CR-52` | `UNAPPROVED_ADVISORY: 110001` | `UNAPPROVED_ADVISORY: advisory 110001 in package fixture-package at node_modules/fixture-package (severity: high, range: ` | inverted |
| `docs/audits/code-review-report-v11.md#CR-70` | `{"captureTimeoutOption":true,"awaitedPageEvaluate":2,"racedWithDeadline":false}` | `{"captureTimeoutOption":true,"awaitedPageEvaluate":0,"racedWithDeadline":true}` | inverted |
| `docs/audits/code-review-report-v12.md#CR-13` | `design-prototype/tools/build-implementation-spec.js and design-prototype/tools/build-usecases.js — two re-implementation` | `` | inverted |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md#IV-01` | `cells: 5 …` | `cells: 5 &#124; Read how -> 'grep x \\' &#124; Value -> '219'` | **reading defective** |
| `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md#IV-01` | `a cell naming only a refusal code is accepted: True` | `a cell naming only a refusal code is accepted: False` | inverted |

## The corpus sweep that decided IMPL-36

`IMPL-36` offered two legal directions: teach `_cells` the documented `\|` escape, or withdraw the
promise. The DoD required the sweep first, and the sweep decided it.

| Measurement | Value at `377c5f3` |
|---|---|
| Table rows carrying an escaped pipe, reader-visible | 216 rows / 70 files |
| …raw, without quoted-block masking | 217 rows / 71 files |
| Escaped-pipe occurrences | 513 |
| Rows whose cell split changes under an escape-aware `_cells` | 216 of 216 |
| **Committed artifacts whose parsed graph changes** | **1 of 602** |

The one artifact is `…verify-report-20260805-1301.md`, whose `IV-05` row quotes an escaped-pipe
example inside prose. Today's mis-split turns that fragment into its own cell, which satisfies
`_naming_mentions`, so `downgrade_refs` carries a card ref it would lose under an escape-aware
parser. That is exactly "a parser change that silently alters an immutable artifact's meaning", which
the DoD forbids — and the corpus is immutable, so there would be no legal repair. The promise was
withdrawn instead, in one byte-identical 90 B sentence in both skills.

The guide's own brief claimed "225 escaped-pipe rows across 71 tracked files" as a measurement the
card carried. **The card carries no such section** — the orchestrator's dispatch cited a paragraph
that did not survive into the committed guide, and the figure does not reproduce under any of three
readings. The agent measured it itself and said so. That is an orchestrator error, recorded here
rather than smoothed over.

## Revert probes

Every card carries one. Python-side probes were validated by `tools/probe_runner.py`; Node-side
probes were measured by hand — snapshot, byte-exact payload, scoped command, recorded reddened set,
restore, `cmp` — because the runner resolves predicted test names only under `tests/` and correctly
refuses them `predicted-test-unknown`. No agent fabricated a Python test name to get a spec accepted.

Every probe command was **scoped to the module carrying the guard**, not to a whole suite, per the
recorded gotcha about incomplete predictions. Every reddened cell names its tests; none carries a
description in place of a name — which matters, because `IMPL-37` of this same round is the card that
makes that a rule the code enforces.

Full per-probe specs, predictions and measurements are in each workstream's own section of the wave
transcript; the aggregate is: **43 probes, 43 restores verified byte-identical, no `refused`, no
`baseline-uncollected`, no `probed-uncollected`.** One deliberate strengthening is worth naming:
workstream J found that a bare never-settling promise makes `node --test` report a stall as
`cancelledByParent`, cancelling all three capture tests, so reverting one wrapper was
indistinguishable from reverting both. It used a timer-backed stall instead, which makes the
regression land on exactly the reverted test.

## Quality gates — both blocks, whole, on the merged tree

Node 22 (`v22.22.3`) first on `PATH` for both blocks.

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | **`Ran 1102 tests`, `OK`** (base: 1024) |
| `references/finding_guard.py` coverage | 94% (floor 91) |
| `tools/*` coverage | 88% (floor 83) |
| `references/scratch_workspace.py` coverage | 84% (floor 83) |
| `references/review-cycle-phase-contract.py` coverage | 85% (floor 85) |
| `finding_guard.py check --root . --base HEAD` | `ok (606 findings, 390 cards, 171 open); compared 601 of 601` |
| `tools/skill_payload_budget.py` | rc 0 — one new recorded exemption, `vault-review` at 30,264 B |
| `ruff format --check` / `ruff check` / `mypy` / `shellcheck` | rc 0 / rc 0 / rc 0 / rc 0 |
| `npm run test` | **356 tests / 352 pass / 0 fail / 4 skipped** (base: 310/306/0/4) |
| `npm run test:coverage` | rc 0, receipt `status: passed`, 356 tests |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 |

Python tests went 1024 → **1102** (+78) and Node 310 → **356** (+46). No test was deleted or
weakened. The one new payload-budget exemption is recorded in `tools/skill_payload_budget.py` with
its measurement, its finding refs and its reason, and is self-invalidating: `vault-review` took the
shrink rather than an exemption once already, and the entry says so.

## Deviations

1. **The dispatch brief cited a guide section that does not exist.** IMPL-36's brief named two
   measurements as being "in the card"; they are not. Recorded above.
2. **The guide's baseline said 595 tracked artifacts; the tree carries 600.** The fast-forward the
   two late agents took added five. Workstream A caught and reported it.
3. **Workstream B extended `references/baseline-allowlist.md`'s `## NOT included` section** beyond
   IMPL-05's stated `Files:` line, because satisfying "derived, not hardcoded" and "rejects
   chmod/chown/mv" simultaneously required the documented set to name them. The file was inside B's
   declared ownership.
4. **Workstream F updated a shared test fixture under IMPL-20** that the guide's `Files:` line
   attributed first to IMPL-21/22. Inside F's ownership; the alternative was leaving the fixture
   broken between two cards of the same workstream.
5. **Workstream C satisfied IMPL-08 for `review-cycle` through the DoD's "records why not" option**
   rather than by adding a citation, because that skill has 27 bytes of `delivery` headroom. It
   recorded a `RUNTIME_TIER_DELEGATED` entry instead. The other four skills took the conditional
   citation, verified off the mandatory path.
6. **`design-prototype/tools/comments.js` was edited by the orchestrator at integration**, not by
   the agent that owns it. This is the G×J defect above. It is stated here rather than folded into
   IMPL-24's or IMPL-35's evidence, because neither agent made this change and a verifier must be
   able to see that.
7. **No agent ran a full suite or a documented gate block**, by instruction. Every workstream ran
   targeted tests only. The two complete blocks above are the orchestrator's, on the merged tree —
   which is the only run that could have found the defect this round's headline is about.
8. **IMPL-05's closure step was not attempted**, as the guide directs: the second `/impl-verify` on
   the `…-20260805-0805.md` guide belongs to the orchestrator after this round lands.

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24,IMPL-25,IMPL-26,IMPL-27,IMPL-28,IMPL-29,IMPL-30,IMPL-31,IMPL-32,IMPL-33,IMPL-34,IMPL-35,IMPL-36,IMPL-37}`
- State: `implemented`
- Evidence: `f23568e`; both documented gate blocks whole on the merged tree — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1102 tests`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (606 findings, 390 cards, 171 open); compared 601 of 601 artifacts against the base`; `timeout 900 npm run test` → `# tests 356 / # pass 352 / # fail 0 / # skipped 4`; `npm run test:coverage` rc 0; all 39 readings re-run on that head, 31 inverting as the guide predicted and 8 re-anchored — for instance `v12#CR-26` moved from `literal-set 7 of 7 hostile spellings admitted` to `destructive_allowlist_entries 0 of 7 hostile spellings admitted`, and `v11#CR-47` from `notes=5 awk_invocations=117` to `notes=5 awk_invocations=17`
- Next: `/impl-verify docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md`
