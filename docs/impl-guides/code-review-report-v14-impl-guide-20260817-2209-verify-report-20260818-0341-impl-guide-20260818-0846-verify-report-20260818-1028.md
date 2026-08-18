# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-18 10:28:35
- **Branch:** main
- **Commit:** `ec4b89d0f063dd251f44b414f70cd72279ac308a` — docs: record the round-2 repair evidence and the residue guard
- **Impl guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-impl-report-20260818-0938.md`
- **Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
- **First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01`
- **Source reports:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md` (`#IV-01`)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** the two halves are resolved independently, per
  `references/runtime-execution.md` and CLAUDE.md's off-scale branch. **Model half — resolved:
  Opus 5**, read from this session's own runtime identity. **Effort half — unresolved.** This
  verifier runs as a launched sub-agent; no reading of the launch call's own `effort` parameter and
  no live enumeration of accepted effort values is reachable from inside it, so nothing is recorded
  here as a point on the effort scale. The unresolved half is **not** folded into the model half to
  make the row look complete, and no list of accepted effort values is added. The final implementing
  rung recorded by the report under test is `standard`/`default` → Sonnet 5 `xhigh`; on the model
  coordinate this verification is therefore at least as strong as the card's final implementation
  rung, and it is nowhere `economy`. The degradation this leaves is stated rather than hidden: the
  effort coordinate is unproven, not proven equal.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1 --max-managed-bytes 3000000000
  --min-free-bytes 5000000000`; conservative estimate `allocated_bytes 16920576` /
  `logical_bytes 14696931` by method `git ls-tree blob sizes rounded to filesystem allocation unit
  4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case
  applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case
  applied to 0 paths; 0 declared checkout filters neutralized per command (none); sparse checkout
  enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes,
  symlink targets, and parent directories rounded to filesystem allocation unit 4096`; observed
  managed allocated bytes before/after `0` → `16523264` (logical `0` → `14731530`); free bytes
  before/after `16690049024` → `16673828864`; live-owner concurrency before `[]`, after
  `["verifier:iv01-0846-20260818"]` (max 1); result `admitted: true`, `allocation_created: true`,
  `success: true`, one spec, two probes, `returncode 0`. No refusal.
- **Managed-probe owner closeout:** owner `verifier:iv01-0846-20260818`; JSON closeout
  `{"clean": true, "lease_absent": true, "owner": "verifier:iv01-0846-20260818", "path":
  "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-a5d9b86e7c34c7c17aeafb9a74130179",
  "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** measured, not narrated, on both sides of the probe batch.
  Git residue at hand-back: `0` worktrees beyond the primary checkout
  (`git worktree list | tail -n +2 | wc -l`); `0` `impl-save/*` tags
  (`git tag -l 'impl-save/*' | wc -l`); `0` `worktree-wf_*` branches
  (`git branch --list 'worktree-wf_*' | wc -l`). `git status --porcelain` listed one untracked
  entry before the batch (`.verify-probe-specs/`, this verifier's own spec directory, created
  outside the index and removed after the batch) and **zero** entries after it; at hand-back the
  only path it lists is this report itself, staged, which is required. Tracked file count `854` →
  `854` and tracked bytes `14694437` → `14694437` (`git ls-files -z | xargs -0 wc -c`), byte-identical
  across the batch. `git config --local --list` (12 lines) and `git config --global --list` (6 lines)
  `diff`-identical before and after; `git show-ref` (49 refs) `diff`-identical; `.git/hooks` 14
  entries unchanged; `git worktree list` one row (the primary checkout) before and after; the index
  carried no staged change before this report. No shared or local Git configuration was written, no
  hook installed, no object maintenance run, and no ref, branch, tag or worktree created or deleted
  by this verification. The guard's own reading is stable across the batch:
  `python3 references/finding_guard.py check --root . --base HEAD` →
  `ok (595 findings, 345 cards, 216 open); compared 576 of 576 artifacts against the base`, rc 0.
- **Final post-join global audit:** `python3
  /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo
  /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` →
  `{"allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"private_object_stores":[],"registry_path_divergence":[],"rows":[],"unique_common_directory_count":0,"violations":[]}`,
  rc 0. Note the scope this audit has: it measures the **managed** probe root only. The
  launch-runtime residue this cycle's `IV-01` was about is measured separately, by the three
  commands recorded above, and reads `0`/`0`/`0`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 0 (0%) |
| ⚠️ Partial | 1 (100%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 13 |
| DoD points met | 12 (92%) |
| Tests required | 1 (the card's one `Test scenarios` block: unit + integration) |
| Tests existing | 1 (100%) |
| Tests passing | Python `Ran 985 tests` `OK`, 0 failed, 0 skipped; Node `# tests 310 / # pass 306 / # fail 0 / # skipped 4` (the four skips are the pre-existing Firestore/emulator cases) |
| Branch coverage (changed files) | N/A for the changed files themselves (a test module and a `SKILL.md`; neither is a floored source module). The four floored modules re-measured green: `references/finding_guard.py` 93%, `tools/*` 86%, `references/scratch_workspace.py` 84%, `references/review-cycle-phase-contract.py` 85% |
| Mutation score (changed files) | N/A — no mutation harness is configured; non-inertness measured by two independent managed revert probes, both `match` |
| New findings (holistic audit) | 0 |

## Completion score: 50%

Calculate: (0 * 1.0 + 1 * 0.5) / (1 - 0) * 100 = 50%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01` | partial | `0cd81af`. Twelve of thirteen DoD points independently re-measured met: the template bullet demands the counts, the guard class exists in the mandated shape, the boundary's two-sided proof holds under my own `git ls-tree`, both post-rule reports pass and 11/11 pre-rule reports violate, `start-impl/SKILL.md` is 29,551 B with no exemption, and my two managed revert probes (`PROBE-V1`, `PROBE-V2`) both `match`. **What is missing:** the card's named edge case — "the predicate must not be satisfiable by the word `0` alone… with no command is still a narration" — is unmet in the exact shape the same commit's template produces, and the module comment asserts the opposite. See `### IMPL-01` |

Use exactly one row per guide card. Allowed outcomes: `verified`, `partial`, `failed`,
`not checked`, `blocked`.

## Verification chain

- Report under test: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-impl-report-20260818-0938.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-verify-report-20260818-1028.md`
- Attempted set: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01`
- Re-measured set: the attempted set — the guide has exactly one card and this is its first verification, so no previously verified card exists to re-measure or to abstain on
- Cumulative verified set: empty through this new head

### Invocation-contract validation (all five checks, run before any measurement)

| Check | Result |
|---|---|
| Implementation report committed; `Source:`/`## Handoff` name the exact guide; every `## Card results` ref belongs to it | ✅ added by `ec4b89d0f063dd251f44b414f70cd72279ac308a`, sole commit touching it; both fields name the guide argument verbatim; the single card ref is `…-0846.md#IMPL-01` |
| Goal tuple agrees byte-for-byte across guide, Goal doc, and implementation report | ✅ Goal doc / First guide / Parent cycle / floor `medium` / profile `default` identical in all three (`grep` over the five fields) |
| Attempted-card set explicit, duplicate-free, inside the guide, and equal to all initial target cards on a first pass | ✅ exactly `#IMPL-01`; the guide defines exactly one card |
| `Previous verification-chain head: none` on a first pass | ✅ the report states `none`, and no verification report of this guide exists |
| Git ancestry proves the implementation-report commit newer than the guide commit | ✅ guide added by `78657e3a1608741fee369e970cce3fd1f3943d3d` (2026-08-18 08:51:18); report added by `ec4b89d…` (09:57:14); `git merge-base --is-ancestor 78657e3 ec4b89d` → 0. Path order, mtime and filename time were not used |

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V1` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01` | `docs/impl-guides/…-0846-impl-report-20260818-0938.md`, the `Source-integrity evidence` bullet | the shipped measured cell (three zero counts, each with its `git` command) → the same claim as a narration with no digit or command near any of the three keywords | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref ec4b89d0f063dd251f44b414f70cd72279ac308a --owner verifier:iv01-0846-20260818 --spec .verify-probe-specs/iv01.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --json` (child command `python3 -m unittest tests.test_report_content_contract`) | match | `test_no_post_rule_report_violates_the_source_integrity_rule`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` (`ran=37/37`) |
| `PROBE-V2` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01` | `tests/test_report_content_contract.py`, `source_integrity_narrates` body | `return not all(_measures_category(cell, pattern) for _, pattern in _RESIDUE_CATEGORIES)` → `return False` | same `run-probes` invocation and spec (child command `python3 -m unittest tests.test_report_content_contract.SourceIntegrityGitResidueInImplementationReportsTests`) | match | `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`, `test_the_predicate_reads_measured_narrated_and_partial_cells` (`ran=4/4`) |

Both probes ran through the sole managed-probe CLI in one serial batch under one
`verifier:` owner at the exact 40-character target commit; no hand-written driver was used, and the
source tree was never mutated (proven byte-identical above). `PROBE-V1` is the probe the
implementation round could not run and did not claim: at `0cd81af` the post-rule subject set was
empty, so the prospective half was vacuous. `ec4b89d` added two implementation reports **after** the
boundary, so that half is now non-inert and I measured it directly rather than reasoning about it.

---

## Independent measurements

Every number below is one I ran, not one I read out of the implementation report. Where the two
agree I say so; where they do not, my measurement is the finding.

| Claim under test | My reading | Verdict |
|---|---|---|
| `start-impl/SKILL.md` landed at 29,551 B, no `TARGET_EXEMPTIONS` entry | `wc -c` → `29551`; `python3 tools/skill_payload_budget.py` prints `start-impl 29551 B ok`, rc 0; the exemption dict names only `design-prototype` and `vault-review` | agrees |
| Boundary `0864f06` leaves zero post-boundary violators | `git ls-tree -r 0864f06 -- docs/impl-guides` carries `…-impl-report-20260818-0249.md`, so `paths_added_before("0864f06")` (whose ancestor set is `git rev-list 0864f06`, including the commit itself) places the violator pre-rule | agrees |
| One commit earlier would strand an immutable violator | `git ls-tree -r 3060a44 -- docs/impl-guides` has **no** `impl-report-20260818-0249` entry, and `git log --diff-filter=A` names `0864f06` as the adding commit — so a boundary at `3060a44` would put that immutable report in the post-rule set with no legal repair | agrees |
| Pre-rule corpus: 11 reports carry the bullet, 11 violate | my own sweep over `tracked_markdown_records()`: 65 tracked `-impl-report-` files under `docs/impl-guides/`, 52 carry no such bullet and are skipped, 11 pre-rule (11 violating), 2 post-rule | agrees |
| The post-rule set is empty and its first subject is this branch's own report | **superseded, not wrong:** it was empty at `0cd81af`; at `ec4b89d` it holds two reports, `…-2209-impl-report-20260818-0938.md` and `…-0846-impl-report-20260818-0938.md`, and **both pass** the predicate | agrees at its own commit; re-measured here |
| Full Python suite green at 985 tests (+4) | `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 985 tests in 1667.401s` `OK`, rc 0, Node 22 first on `PATH` | agrees |
| Node block green, 310/306/0 | `timeout 900 npm run test` rc 0, `# tests 310 / # pass 306 / # fail 0 / # skipped 4` (my run took 220 s, not the 99 s recorded; wall time is environmental and is not a defect) | agrees |
| Guard `ok (595 findings, 345 cards, 216 open)` | identical counts; my artifact count is `576 of 576` against the report's `574 of 574`, which is exactly the two reports `ec4b89d` added after the reading | agrees |
| The predicate rejects a narrated cell | four adversarial narrations, including the round-1 violator's cell verbatim, all read `VIOLATES` | agrees |
| The predicate rejects `"0"` alone with no command | **disagrees — see `IMPL-01` below.** A cell using the template's *own* field names, filled with `0`, and carrying **no command at all**, reads `PASSES` | my measurement |

---

## Per-card verification

### IMPL-01 — Make the implementation report's Git-residue claim measured, not narrated ⚠️

**Status:** The guard exists in the mandated shape, is load-bearing under two independent managed
revert probes, and catches every narration the round-1 failure actually took — but the card's one
named edge case is unmet in the exact cell shape the same commit's own template produces, and the
module comment states the opposite as fact.

**DoD checklist:**
- [x] `start-impl/SKILL.md`'s `Source-integrity evidence` bullet requires the three residue counts as
      measured numbers with their commands — the bullet now opens "measured, with commands:" and
      names all three categories (worktree count beyond the primary checkout, `impl-save/*` tag
      count, `worktree-wf_*` branch count) before the pre-existing prose half
- [x] New test class derives its subject set from `tracked_markdown_records()` narrowed by role name
      **and** the `docs/impl-guides/` prefix, and skips a report carrying no such cell —
      `SourceIntegrityGitResidueInImplementationReportsTests.reports()`; my sweep confirms 52 of 65
      candidates are skipped by `continue`, never failed
- [x] Boundary is a module constant consumed through the existing `paths_added_before(...)`; no
      second ancestry helper — `SOURCE_INTEGRITY_RULE_COMMIT = "0864f06"`, same 7-character shape as
      `TIER_RULE_COMMIT`, `LINE_RANGE_RULE_COMMIT` and `CHAIN_HEAD_RULE_COMMIT`; the diff adds no new
      Git helper. Both sides of the two-sided proof re-measured independently (see the table above)
- [x] A prospective test asserts no post-boundary tracked implementation report violates the rule —
      `test_no_post_rule_report_violates_the_source_integrity_rule`, now non-vacuous over two
      real subjects, and reddened by `PROBE-V1`
- [x] Pre-rule regression proof uses `assertGreaterEqual` floors, names the measured report via a
      module constant with `assertIn`, and asserts the post set's **violating dict** is `{}` — all
      three present; `PRE_RULE_SOURCE_INTEGRITY_REPORT_FLOOR` / `…_VIOLATION_FLOOR` are floors, and
      `leaked` is asserted `== {}`, never `post == []`
- [x] Constructed both-directions test asserts measured / narrated / partial — present and passing
- [x] Mutation-visibility self-probe swaps the module global, runs the pre-rule proof through a fresh
      `unittest.TestResult()`, asserts `not result.wasSuccessful()`, restores in `finally` — present;
      I additionally proved the same dependence from outside the process with `PROBE-V2`
- [x] Module comment states the exception mechanism is deliberately absent, not merely empty, citing
      the recorded stance — it cites `LINE_RANGE_RULE_COMMIT` and `CHAIN_HEAD_RULE_COMMIT` by name
- [x] Byte budget — 29,551 B measured, 449 B of headroom, no `TARGET_EXEMPTIONS` entry,
      `tools/skill_payload_budget.py` rc 0. The card permitted operator-approved growth; the round
      took the trim instead, which is the remedy CLAUDE.md ranks first
- [x] `impl-verify/SKILL.md` not touched — no commit since the guide's own commit touches it
- [x] `git diff --stat` shows only the two scoped files; no file under `docs/` edited — `0cd81af`
      touches exactly `start-impl/SKILL.md` (+14/−14) and `tests/test_report_content_contract.py`
      (+290)
- [~] A revert probe is specified with its measured reddened set — **not produced by the round.**
      The implementation report's `## Probe results` carries one row, `PROBE-S1`, which is the
      in-test mutation self-probe a *separate* DoD bullet already required; the report's own
      `## Deviations from plan` says so, and the guide's execution plan had assigned the file-level
      probe to the integrator, who recorded none. The invariant is nonetheless proven — by
      `PROBE-V1`/`PROBE-V2`, which I specified and ran, not the round
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_lightweight_contract
      tests.test_skill_behaviour` green and `skill_payload_budget.py` rc 0 — all three modules pass
      inside the full `Ran 985 tests` `OK` run; budget rc 0

**Tests:**
- Unit: ✅ 2/2 exist and pass — the constructed both-directions predicate test and the mutation
  self-probe
- Integration: ✅ 2/2 exist and pass — the prospective sweep and the pre-rule regression proof
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ *Post-rule subject set empty at landing; first real subject is this branch's own report* —
  stated in the test's own comment and in the implementation report's `## Warnings`. Superseded on
  the current tree, where the set holds two reports and both pass; I re-measured rather than assumed
- ❌ ***The predicate must not be satisfiable by the word "0" alone*** — **unmet.** The card writes:
  "A cell reading `0 worktrees` with no command is still a narration." The module comment claims it
  is handled: "The word `0` alone with no command anywhere nearby is deliberately still a failure —
  `_measures_category` below requires both, never either." Measured against the shipped predicate:

  ```text
  worktree count beyond the primary checkout: 0; `impl-save/*` tag count: 0;
  `worktree-wf_*` branch count: 0; tracked bytes unchanged; index clean; no local
  or shared Git config, refs, hooks or Git administration changed.
  ```

  `source_integrity_narrates(...)` → **False**. That cell carries no command anywhere, and it is not
  a contrived string: it is the template's own three field names, in the template's own order, with
  the numbers filled in — the single most likely shape a future author will write, because
  `start-impl/SKILL.md` is what they will copy.

  **Mechanism.** `_RESIDUE_COMMAND_SPAN = re.compile(r"`[^`]*`")` accepts *any* backtick span as
  "a command". The template mandates two of the three category names in backticks (`` `impl-save/*` ``,
  `` `worktree-wf_*` ``), and those spans sit inside the 80-character proximity window of their own
  keywords — so the category name satisfies the command half of its own pairing. In a compact cell
  the first category reaches them too. The constructed test passes only because its `digit_alone`
  fixture strips the backticks the template requires:
  `"0 worktrees. 0 impl-save/* tags. 0 worktree-wf_* branches."`
- ✅ *`paths_added_before` sees only committed adds, so a staged report lands in the post set* —
  stated in the prospective test's comment, and exercised for real by this report's staged re-run

**Architecture:** ✅ Changes are in the two scoped files, in the mandated
`ChainHeadInImplementationReportsTests` shape, with no second guard shape and no second ancestry
helper.

**Notes — the exact repair, already measured.** The narrowing that closes this is one regex, and it
mirrors a constant that already lives in the same module 900 lines above
(`COMMAND_RESULT = re.compile(r"`(?:git|npm|python3|node)\b[^`]*`\s*(?:→|->|:|,)\s*\S")`, line 1060).
Substituting `` `(?:git|npm|python3|node)\b[^`]*` `` for `_RESIDUE_COMMAND_SPAN` and re-running my
sweep gives: the template-shaped no-command cell → **VIOLATES** (hole closed); both post-rule reports
→ **still pass**; pre-rule 11 carry the bullet and 11 violate → **floors unmoved**. The repair
therefore costs nothing that currently passes. The module comment must change with it — a comment
asserting a property the code does not have is the same defect class this card exists to close, one
level up.

---

## Holistic audit

### Consistency across cards — ✅
One card, one workstream, no cross-card interaction to conflict. The new class sits directly below
`ChainHeadInImplementationReportsTests` and reuses `tracked_markdown_records()`,
`paths_added_before()`, `ROOT` and the role-name shape rather than re-deriving them; no duplication
of the ancestry or subject-set machinery was introduced.

### Regressions — ✅
Both documented gate blocks run whole, with Node 22 (`v22.22.3`) first on `PATH` for both, and every
Node invocation wrapped in `timeout 900`:

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | `Ran 985 tests in 1667.401s` `OK`, rc 0 |
| four `coverage report --fail-under` floors | `finding_guard.py` 93% / `tools/*` 86% / `scratch_workspace.py` 84% / `review-cycle-phase-contract.py` 85% — all rc 0 |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (595 findings, 345 cards, 216 open); compared 576 of 576 artifacts`, rc 0 |
| `python3 tools/skill_payload_budget.py` | rc 0 |
| `python3 -m ruff format --check .` | `129 files already formatted`, rc 0 |
| `python3 -m ruff check .` | `All checks passed!`, rc 0 |
| `python3 -m mypy` | `Success: no issues found in 6 source files`, rc 0 |
| `shellcheck --severity=error` over `git ls-files '*.sh'` | rc 0 |
| `npm ci` | rc 0, `found 0 vulnerabilities` |
| `node quality/check-npm-audit.js …` with stdout/stderr/exit-status evidence | `accepted 0 advisory paths with 0 approved exceptions`, rc 0 |
| `timeout 900 npm run test` | rc 0, `# tests 310 / # pass 306 / # fail 0 / # skipped 4` |
| `timeout 900 npm run test:coverage` | rc 0, receipt `"status":"passed","tests":310` |
| `npm run format:check` | `All matched files use Prettier code style!`, rc 0 |
| `npm run lint` | rc 0 |

All rows above were measured **before** this report was staged; `## Staged re-run` repeats the whole
Python block with it staged and records that result separately, so no number here is doing double
duty across two staged sets.

No card an earlier committed report marked `verified` was downgraded — this is the guide's first
verification and its chain head is `none` — so no `IV-nn` is owed by the downgrade rule.

### Missed aspects — ⚠️
- **Both halves of `…-0341.md#IV-01` are structurally addressed.** The cleanup half reads `0`/`0`/`0`
  under my own three commands, and the derivation half is the guard under test. Neither is closed by
  this report: closure of a finding is `outcome-review`'s reading, not a verification's.
- **The stranded citation the trim left behind.** The 449 B trim rewrote the cards-filter bullet in
  `start-impl/SKILL.md`, deleting the sentence *"the agent gets only the selected ones"*. That exact
  sentence is quoted verbatim in `tests/test_skill_behaviour.py` (the comment above `AGENT_BRIEF`,
  ~line 2643) as the *reason* the `each` requirement narrows that pattern: "`start-impl` writes 'the
  agent gets only the selected ones' about a cards filter, which hands nothing to anyone."
  `grep -c` in `start-impl/SKILL.md` → **0** now, **1** at `0cd81af^`. Behaviour is unchanged — I
  checked both regexes against the old and new bullet and neither matches either way, and
  `start-impl` remains in `AGENT_BRIEF_FLOOR` — so this is a stale rationale, not a broken guard.
  It is recorded here rather than as a finding for two reasons: it is below the package's `medium`
  floor, and it is repairable inside `IMPL-01`'s existing scope in the same round as the edge case
  above. It does, however, contradict the implementation report's claim that the trimmed prose was
  "verified against every test that reads that file before touching anything" — the cheapest
  correction is to restore the quoted sentence to the test comment as a historical citation, or to
  re-anchor the comment on the shape rather than on the deleted sentence.
- **The class-level question is recorded, not silently deferred.** Both the guide and the
  implementation report state that this is the fifth cycle on "a rule lives in repository prose and
  no code derives it from the artifact it describes", the second consecutive round to close one
  *cell*, and that a sixth instance should plan the class rather than the cell. I agree with the
  scoping and note that the edge-case gap above is itself a *sixth* instance in miniature — prose
  (the module comment) asserting a property no code enforces — inside the very guard built to end
  that class.

### Implementation cleanliness — ✅
No `TODO`, `FIXME`, `XXX`, `WIP` or `DEBUG` marker in either scoped file. No commented-out code. No
debug or WIP commit: `0cd81af` is a single conventional commit naming its card, and `ec4b89d` adds
only the two reports. No committed report was edited — `…-impl-report-20260818-0249.md` remains
immutable and false, and the pre-rule corpus is what records that, exactly as the card required. No
migration. Documentation: the template change *is* the documentation change; `CLAUDE.md` needed no
edit for this card and got none.

### Quality metrics — ✅
Quality tooling is configured; the fallback hierarchy resolves to coverage (no mutation harness).
**One whole-suite run, not two:** the coverage form
(`python3 -m coverage run --branch -m unittest discover -s tests -t .`) is the documented block's own
command and carries no environment guard or selector the plain form carries, so no substitution is
owed and `Tests passing` is read from it. Node coverage ran as its own documented gate
(`npm run test:coverage`) under Node 22, which the block requires as a measurement contract. The
changed files are a test module and a `SKILL.md`, so neither carries a coverage floor of its own; all
four floored modules re-measured at or above their floors. This matches the implementation report's
`N/A` and its "all four floors still pass".

### Security & performance of new code — ✅
No new input surface, endpoint, query, loop or retry. The guard is a bounded regex sweep over an
already-enumerated tracked-file set; `_measures_category` scans a fixed 80-character window per
keyword match, so its cost is linear in cell length. The probe route never executed target-supplied
programs: both children ran `python3 -m unittest` inside the managed boundary, the source tree was
proven byte-identical across the batch, and the managed root audits to zero.

---

## Concurrent artifact present during this verification

A second, unrelated verification report was created and staged in this working tree **by another
session** while this one was running:
`docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md`
(mtime 10:41, self-dated 10:36:14). It verifies the *first* guide of this cycle
(`…-2209.md#IMPL-06`) against `…-2209-impl-report-20260818-0938.md`, with chain head `…-0341.md`. I
did not author, stage, edit or commit it. It is recorded rather than absorbed, because it moved
numbers this report carries.

- **Effect on my readings.** `finding_guard.py check --root . --base HEAD` read
  `ok (595 findings, 345 cards, 216 open); compared 576 of 576 artifacts` before it existed,
  `577 of 577` with only this report staged, and `ok (597 findings, 345 cards, 217 open);
  compared 578 of 578` with both staged — rc 0 every time. The delta is that sibling's two `IV-nn`
  rows, not anything this round changed. Each count below is labelled with the staged set it came
  from.
- **No lineage conflict with the report under test.** That sibling's `IV-02` finds
  `…-2209-impl-report-20260818-0938.md` naming `0cd81af` as `IMPL-06`'s result commit, when
  `0cd81af` is in fact *this* guide's `IMPL-01` commit. The defect is in that other report. The
  report I am verifying names `0cd81af` correctly, and I confirmed with `git show --numstat 0cd81af`
  that the commit carries exactly `IMPL-01`'s two scoped files (`start-impl/SKILL.md` 14/14,
  `tests/test_report_content_contract.py` 290/0) and nothing else. Nothing in that finding downgrades
  a card of this guide.
- **Nothing was removed.** The other session's staged file is left exactly as found; a verifier
  neither commits nor unstages another session's work.

---

## Staged re-run

The mandatory measurement with the round's own artifact staged. `tracked_markdown_records()` reads
`git ls-files`, so an unstaged report is invisible to every content-level gate — including
`NamedModelInReportsTests`, whose `REPORT_ROLE_NAME` matches `-verify-report-` exactly as it matches
`-impl-report-`. A defect inside *this* report would otherwise ship uncaught.

| Gate, measured with this report staged | Result |
|---|---|
| `git add …-verify-report-20260818-1028.md`, then `python3 -m coverage run --branch -m unittest discover -s tests -t .` (Node 22 first on `PATH`) | `Ran 985 tests in 1591.595s` `OK`, rc 0 |
| the four `coverage report --fail-under` floors re-read from that staged run | `finding_guard.py` 93% / `tools/*` 86% / `scratch_workspace.py` 84% / `review-cycle-phase-contract.py` 85% — all rc 0 |
| `python3 references/finding_guard.py check --root . --base HEAD` | rc 0 — `577 of 577` with this report alone staged, `578 of 578` once the concurrent artifact above joined the index |
| `python3 tools/skill_payload_budget.py` | rc 0 |
| `python3 -m unittest tests.test_report_content_contract tests.test_lightweight_contract tests.test_skill_behaviour tests.test_goal_loop_contract tests.test_runtime_execution_contract`, **both** reports staged | `Ran 279 tests in 211.424s` `OK`, rc 0 |

The last row exists because the concurrent artifact entered the index one minute into the full staged
run, so the whole-suite result above cannot by itself prove the content gates saw it. That row is the
re-measurement with both in `git ls-files`, and it is green.

**Lossless check.** The guide defines exactly one card — `### IMPL-01:` is its only card-identity
heading — and `## Card verification` carries exactly one row, for that card. No `IV-nn` was emitted,
so nothing is owed in `## Findings` or in `## Handoff` Scope. The per-card heading is
`### IMPL-01 — …`, colon-free, so it creates no card identity of its own.

---

## Findings (sorted by severity)

None emitted. The one defect this verification measured — the unmet `"0"`-alone edge case — is a
Definition-of-Done gap on a card of **this** guide, which routes to selective repair on the same
guide; this skill's own rule is that an ordinary dirty card row does not justify an `IV-nn`. No card
an earlier committed report marked `verified` was downgraded, so the downgrade rule owes no `IV-nn`
either. The stale test-comment citation is recorded under `### Missed aspects` rather than as a
finding: it is below the package's `medium` floor and is repairable inside `IMPL-01`'s existing
scope.

## Recommendation

⚠️ **Selective repair required** — exact repair set `{IMPL-01}` remains on
`docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md`.
Run:

```text
/start-impl docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md IMPL-01 docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-verify-report-20260818-1028.md
```

The repair is bounded and its shape is already measured: narrow `_RESIDUE_COMMAND_SPAN` so a
backticked *category name* cannot satisfy the command half of its own pairing (the module's existing
`COMMAND_RESULT` constant is the precedent), correct the module comment to state what the predicate
actually requires, extend the constructed test with a fixture that keeps the template's backticks,
and specify the file-level revert probe the card's twelfth DoD point asks for. Restoring or
re-anchoring the `AGENT_BRIEF` comment's stranded citation belongs in the same commit.

## Suggested CLAUDE.md Updates

**Not applied in this round, and the reason is measured rather than asserted.**
`references/post-report-apply.md` requires these to be applied and committed with the report, and
also requires that a `CLAUDE.md` over its budget be curated **back to target in the same commit**.
`wc -l CLAUDE.md` → **563 lines** against the template's own **500-line hard cap**
(`references/claude-md-template.md:10`); `wc -c` → 43,576 B. Applying ~900 B of new gotchas would
therefore oblige a multi-thousand-byte curation of the binding instruction file inside a one-card
verification that concluded `partial` — an unreviewed edit far larger than the round it would ride
on, to a file whose content several suites pin. The spill route does not rescue it either: the
default is detail in `docs/pipeline-notes.md` plus a one-line pointer in `CLAUDE.md`, and the pointer
still grows a file already 63 lines past its cap. So the updates below are handed forward, to be
applied by the `IMPL-01` repair round, which edits this exact area anyway. The over-cap `CLAUDE.md`
is recorded here as an observation, not smuggled into this round as a fix.

### Known Issues Updates

- **ADD to `## Gotchas`:** a proximity-window predicate that accepts *any* backtick span as "a
  command" is satisfied by the backticked **field name** the template itself mandates. Measured on
  `_RESIDUE_COMMAND_SPAN` in `tests/test_report_content_contract.py`: a cell reading
  ``worktree count …: 0; `impl-save/*` tag count: 0; `worktree-wf_*` branch count: 0`` carries no
  command at all and passes, while the class's own `digit_alone` fixture only fails because it
  strips those backticks. When a guard's fixture and the template it polices disagree about
  punctuation, the fixture is the one that is wrong. The same module already carries the right shape:
  `COMMAND_RESULT` requires the span to open with `git`/`npm`/`python3`/`node`.

### Pattern Clarifications

- `## Conventions`, the report-content contract shape: the four-vector defense (derived subject set,
  ancestry-gated boundary, floors over the growable half, mutation self-probe) proves the guard is
  *load-bearing* but says nothing about whether the predicate is *correct*. Both this round's probes
  matched and the predicate is still wrong in the shape it will most often meet. A fifth vector is
  owed when the rule polices a documented template: **one constructed fixture written by copying the
  template verbatim**, not paraphrased — the paraphrase is where this hole came in.
- `## Conventions`, trimming for the byte budget: a trim on a mandatory-path `SKILL.md` must be
  checked against every *verbatim quotation* of that file elsewhere in the tree, not only against the
  tests that assert on it. `grep -F` the deleted sentences across `tests/` and `references/` before
  committing; the 449 B trim in `0cd81af` left `tests/test_skill_behaviour.py`'s `AGENT_BRIEF`
  rationale quoting a sentence `start-impl/SKILL.md` no longer contains.

### New Patterns to Document

- None. This round introduced no shared mechanism — it is deliberately the second instance of an
  existing shape.

## Next step

Selective repair of `{IMPL-01}` on the same guide with the `/start-impl` command above, then a fresh
independent `/impl-verify` of this guide against that newer implementation report, naming this report
as the previous verification-chain head.

## Handoff
- Source: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-impl-report-20260818-0938.md`, `none`
- Scope: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01`
- State: `partial`
- Evidence: `0cd81afcc60de389dd9450cd17248f7b4ca9f550` at `ec4b89d0f063dd251f44b414f70cd72279ac308a`; `python3 -m unittest tests.test_report_content_contract.SourceIntegrityGitResidueInImplementationReportsTests` 4/4 green, and managed `PROBE-V1` reddening `test_no_post_rule_report_violates_the_source_integrity_rule` on a real post-rule subject; the gap is `source_integrity_narrates` returning `False` for a cell carrying the template's three field names, `0` for each, and no command
- Next: `/start-impl docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md IMPL-01 docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-verify-report-20260818-1028.md`
