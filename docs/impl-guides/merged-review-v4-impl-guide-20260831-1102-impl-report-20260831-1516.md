# Implementation Report — merged-review-v4-impl-guide-20260831-1102

**Delivery round:** 1 — standalone guide outside a Review Cycle, so no bound is declared
**Source:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md`
- **Source report:** `docs/audits/merged-review-v4.md`
- **Goal doc:** none — this guide is standalone and is not part of the learning-ingest Goal package
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full — first implementation attempt against this guide
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03`
- **Worker terminal receipts:** three canonical `worker-terminal-receipt-v1` objects below, emitted by `tools/worker_terminal_record.py` at exit 0 against the expected base 3f535f2a06414cb5426b271b9123ba30ee94ba49
- **Ownership result:** validated — three writers, disjoint owned-path sets, global changed-path set equal to the union of the three validated worker sets; collector exit 0 under `--workspace-mode shared --shared-serial`. Two further paths in the result commit are the integrator's and are deliberately **outside** every receipt; see `## Deviations from plan`.
- **Result commit:** `7afe77b986125def364632cd52da55ad7536897c`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** shared working directory, three writers executed serially and never concurrently; integrator/driver is Claude Code on claude-opus-5; Python 3.14.5 from the pinned venv, Node v22.22.3, pinned Chrome for Testing 151.0.7922.47
- **Reasoning tier applied:** planned tiers were IMPL-01 high, IMPL-02 high, IMPL-03 standard, all on the `default` start profile. **The three writers' returns do not state the model or effort each resolved to, so the per-agent half of this field is unresolved rather than reported** — it is not inherited, not assumed and not reconstructed here. The integrator half resolved to claude-opus-5 at this session's effort, which is a session-level coordinate rather than a per-card one.
- **Agent bases:** all three writers reported `final_head` 3f535f2a06414cb5426b271b9123ba30ee94ba49, equal to the expected base; the integrator confirmed HEAD was still that commit before staging. No mismatch, so no recovery was performed.
- **Routing receipt:** source `docs/audits/merged-review-v4.md`; target subset IMPL-01, IMPL-02, IMPL-03; route shared-directory serial writers plus one integrator; authority integrator/driver; capability full-route worker protocol transport, digest sha256:8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c recomputed from the resolved toolkit and matched before work; expected base 3f535f2a06414cb5426b271b9123ba30ee94ba49; started HEAD 3f535f2a06414cb5426b271b9123ba30ee94ba49; workspace shared; execution owners `worker:v4-impl-01-phase-machine`, `worker:v4-impl-02-reader`, `worker:v4-impl-03-templates`; verdict owner integrator (this report), with the independent verdict reserved to a fresh `/impl-verify`; no fallback, no escalation.
- **Cost vector:** the `runtime-cost-receipt-v1` under `## Code-owned cost evidence` is the only cost source in this report. Prompt/context bytes: 18,151 B prompt (the exact bytes of `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md`) plus 14,439 B context (`context_packet.py full-prefix --toolkit-root /Users/botmateusz/workspaces/claude/claude-skills`). Wall clock 3,527.3 s summed over the measured gate runs. Coordination: 3 launches, 3 handoffs, 5 waits, 2 retries, derived from the receipt's own event identities. Native tokens and money were unavailable from the runtime and are omitted rather than guessed.
- **Baseline tests:** Python 1,850 across 46 modules — derived, not measured at base: the 1,860 measured below minus the 10 tests this round adds (7 in `tests.test_report_content_contract`, 3 in `tests.test_review_cycle_phase_contract`). The previous round recorded 1,838; that figure was not re-measured here. Node 371.
- **Final tests:** Python 1,860 across 46 modules (+10), measured. Node 371 tests, 366 pass, 0 fail, 5 skipped (+0).
- **Branch coverage (changed files):** all five published floors measured green from the combined dataset — `references/finding_guard.py` 92% (floor 91), `tools/*` 84% (floor 83), `references/scratch_workspace.py` 83% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85), `references/learning_report_guard.py` 98% (floor 95). Node coverage receipt `design-prototype/node-coverage-receipt/v1` status `passed`, 371 tests.
- **Mutation score (changed files):** not measured as a score. 17 individual falsifying changes were applied, run and restored, and are recorded row by row in `## Card walk`. No aggregate percentage is claimed.
- **Managed-probe capacity evidence:** not applicable — no managed-probe allocation was made this round. Every change in `## Card walk` was applied in place in the shared working directory and restored, because the work under test was uncommitted by design in shared-directory mode: a managed child pins an exact 40-character commit and would have measured the base tree rather than the change. Each restore was verified by digest or by `git status --porcelain`, and both are recorded per row.
- **Managed-probe owner closeout:** no managed-probe owner was allocated, so there is nothing to close out.
- **Source-integrity evidence:** measured after the result commit — worktrees beyond the primary checkout 5 (`git worktree list --porcelain | grep -c '^worktree '` = 6 including this checkout); `impl-save/*` tag count 0 (`git tag --list 'impl-save/*' | wc -l`); `worktree-wf_*` branch count 0 (`git for-each-ref --format='%(refname)' 'refs/heads/worktree-wf_*' | wc -l`); tracked-list bytes 87,561 (`git ls-files | wc -c`); untracked-list bytes 0 (`git ls-files --others --exclude-standard | wc -c`); index-list bytes 144,111 (`git ls-files -s | wc -c`); refs 82 (`git for-each-ref | wc -l`); stashes 0 (`git stash list | wc -l`); `git status --porcelain` empty. No local or shared Git configuration, ref, or Git-administration file was modified by this round.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` was **not run**, because no managed-probe workspace was ever allocated for it to audit. The equivalent whole-tree check that was run is `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (817 findings, 563 cards, 130 open); 765 artifacts in scope, 765 Git-visible, 0 changed since the base`, exit 0.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — the three cards own disjoint surfaces

## Worker terminal receipts

```json
[{"actual_changed_paths":["references/review-cycle-phase-contract.py","tests/test_review_cycle_phase_contract.py"],"cards":["IMPL-01"],"collector_status":"normal","final_head":"3f535f2a06414cb5426b271b9123ba30ee94ba49","owner":"worker:v4-impl-01-phase-machine","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_report_content_contract.py"],"cards":["IMPL-02"],"collector_status":"normal","final_head":"3f535f2a06414cb5426b271b9123ba30ee94ba49","owner":"worker:v4-impl-02-reader","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["impl-verify/SKILL.md","start-impl/SKILL.md"],"cards":["IMPL-03"],"collector_status":"normal","final_head":"3f535f2a06414cb5426b271b9123ba30ee94ba49","owner":"worker:v4-impl-03-templates","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]
```

Collector invocation, exit 0, run **before** the integrator changed anything:

```text
python tools/worker_terminal_record.py --manifest <manifest.json> --terminal-records <records.json> \
  --changed-inventory - --expected-base 3f535f2a06414cb5426b271b9123ba30ee94ba49 \
  --workspace-mode shared --shared-serial
```

`--shared-serial` is truthful for this round: the three writers ran one at a time in one shared
working directory and never concurrently. The changed-path inventory piped on stdin was the
concatenation of `git diff --name-status --no-renames -z <base> --` and
`git status --porcelain=v1 -z --untracked-files=all`.

The same command re-run **after** the integrator's own edits exits 1 and names them, which is the
positive evidence that the receipts above do not cover integrator work:

```text
worker terminal receipt blocked: changed paths outside ownership union:
tests/fixtures/skill-behaviour/context-budget.json, tests/test_skill_behaviour.py;
global changed-path set differs from the union of validated worker sets:
global-only=['tests/fixtures/skill-behaviour/context-budget.json', 'tests/test_skill_behaviour.py'],
worker-only=[]
```

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | implemented | 7afe77b986125def364632cd52da55ad7536897c; reading `{"continuation_identity": false, "terminal_context": true}` → `{"continuation_identity": true, "terminal_context": true}`, re-measured independently by the integrator from the committed base blob and from the delivered tree; `tests.test_review_cycle_phase_contract` 149 tests OK; strongest test `CycleAContinuationTests.test_standalone_and_parented_packages_rehydrate_alike` |
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | implemented | 7afe77b986125def364632cd52da55ad7536897c; reading `Ran 170 tests` / `FAILED (failures=5)` → `Ran 177 tests` / `FAILED (failures=4, skipped=1)`, re-measured independently by the integrator (exit 1, 1,711 s); strongest test `DeclaredResultCommitGrammarTests.test_the_committed_bare_commit_reports_read_under_their_own_role` |
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | implemented | 7afe77b986125def364632cd52da55ad7536897c; reading `{"impl_verify_commit_backticked": false, "start_impl_result_commit_backticked": false}` → both `true`, re-measured independently by the integrator from the committed base blobs and from the delivered tree; `tools/skill_payload_budget.py` exit 0 and `tests.test_skill_behaviour` 224 tests OK **after** the integrator re-recorded the context-budget maximum this card's required +2 B invalidated |

Fix level: IMPL-01 shared mechanism (2 occurrences extracted deliberately — see `## Deviations from plan`); IMPL-02 inline; IMPL-03 inline.

## Gates

Every command below was run by the integrator on the delivered tree and its exit code read directly.

| # | Gate | Exit |
|---|------|------|
| 1 | `python3 tools/concurrent_test_run.py` | **1** |
| 2 | `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` (92%) | 0 |
| 3 | `python3 -m coverage report --include='tools/*' --fail-under=83` (84%) | 0 |
| 4 | `python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83` (83%) | 0 |
| 5 | `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` (85%) | 0 |
| 6 | `python3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95` (98%) | 0 |
| 7 | `python3 references/finding_guard.py check --root . --base HEAD` | 0 |
| 8 | `python3 tools/skill_payload_budget.py` | 0 |
| 9 | `python3 -m ruff format --check .` (181 files) | 0 |
| 10 | `python3 -m ruff check .` | 0 |
| 11 | `python3 -m mypy` (16 source files) | 0 |
| 12 | `git ls-files -z -- '*.sh' \| xargs -0 shellcheck --severity=error` | 0 |
| 13 | `npm ci` | 0 |
| 14 | `npm audit --json` + `node quality/check-npm-audit.js` (0 vulnerabilities, 0 exceptions) | 0 |
| 15 | `npm run test` (371 tests, 366 pass, 0 fail, 5 skipped) | 0 |
| 16 | `npm run test:coverage` (receipt `status: passed`, 371 tests) | 0 |
| 17 | `npm run format:check` | 0 |
| 18 | `npm run lint` | 0 |

### Gate 1 is red, and this round could not have made it green

`python3 tools/concurrent_test_run.py` reports `Ran 1860 tests in 383.3s across 46 modules (1 failed)`.
The one failing module is `tests.test_report_content_contract`, at `FAILED (failures=4, skipped=1)`.
All four failures live in two **committed, therefore immutable** lifecycle reports written by the
previous round, and each belongs to a rule this guide does not carry. IMPL-02's own DoD anticipates
exactly this and requires them to be named rather than silenced:

| Failing test | Report it fails on | Rule that owns it |
|---|---|---|
| `CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit` | `…-iv-guide-20260831-0002-impl-report-20260831-1016.md` | the prose-claim rule: the report claims managed-child evidence while its seven-column table carries no data row |
| `ChainHeadInImplementationReportsTests.test_no_post_rule_report_violates_the_chain_head_rule` | the same report | the same-guide chain-head rule: its `Previous verification-chain head` names a verification report of a different guide |
| `ChainHeadInImplementationReportsTests.test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` | corpus-wide, leaking on the one report above | the same chain-head rule |
| `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` | `…-verify-report-20260830-2318.md` | the `direct-protected-admission-v1` record rule |

`git status --porcelain -- docs/` was empty for the whole round: no lifecycle artifact was edited,
renamed or deleted, so none of these four could be repaired here. None is silenced, weakened or
routed around. `references/committed-artifact-repair.md` step 1 is the route for the reader half of
this class, and IMPL-02 took exactly that route for the one failure it owned.

### Post-staging re-run, and the two defects it caught in this report

CLAUDE.md requires a gate whose input includes the round's own artifacts to be measured with those
artifacts staged. This report was therefore `git add`-ed and the modules that
`grep -l tracked_markdown_records tests/*.py` names were re-run against it (skipping
`tests/contract_support.py`, which `unittest discover` cannot collect):

| Module | Exit |
|---|---|
| `tests.test_falsifiable_card_contract` (41 tests) | 0 |
| `tests.test_finding_guard` (265 tests) | 0 |
| `tests.test_goal_loop_contract` (34 tests) | 0 |
| `tests.test_lightweight_contract` (59 tests) | 0 |
| `tests.test_report_content_contract` (177 tests) | **1** |
| `tests.test_review_cycle_change_brief_contract` (31 tests) | 0 |
| `tests.test_runtime_execution_contract` (130 tests) | 0 |

That re-run was not a formality: staging this report took `tests.test_report_content_contract` from
4 failures to 8, and **two of the new failures were defects in this report**, caught before it was
committed rather than after.

1. `CostVectorStatesItsNumberTests.test_every_post_boundary_report_states_its_prompt_context_number`
   — the `Cost vector` cell named no prompt/context byte dimension at all. A local count is
   discharged by its number, never by naming the file that holds it, so the cell now states
   18,151 B prompt and 14,439 B context. `CostVectorReadingTests` leaked the same defect corpus-wide
   (`1 of 22 post-boundary carrier(s)`), and `test_the_recorded_exception_still_names_a_live_defect`
   leaked it a third time.
2. `SourceIntegrityGitResidueInImplementationReportsTests.test_no_post_rule_report_violates_the_source_integrity_rule`
   — the `Source-integrity evidence` cell paired only the worktree count with the command that
   produced it; the `impl-save/*` tag and `worktree-wf_*` branch counts were bare numbers beside
   their own field names, which the rule reads as narration rather than measurement. Each of the
   three now carries its own command span, as do the remaining counts.

After both repairs the module reports 3 failures and **none names this report**. The re-run above
records the exit codes as measured; the module's own exit stays 1 for the pre-existing reasons set
out below.

### Why that module reports 4 failures at the result commit and 3 once this report is committed

Both readings are real and neither contradicts the other. `tests/test_report_content_contract.py`
is itself the rule module, so while this round's edit to it was uncommitted `rule_module_boundary()`
returned `None`, the full corpus sweep was in force, and the module reported
`FAILED (failures=4, skipped=1)` — the skip being `SettledSubjectGateTests`, which has no dropped
subject to check when nothing is dropped. Once the round is committed the rule module equals HEAD,
the settled-subject gate drops the subject the rule last swept, and the
`CanonicalProbePayloadEvidenceTests` row leaves the failing set: `FAILED (failures=3)`, no skip. The
three that remain are the chain-head pair and the direct-admission record, all in the same two
committed reports.

### A first gate run was discarded rather than reported

The first full-tier attempt returned `Ran 1418 tests … (4 failed)` plus
`ERROR: no coverage data from tests.test_report_content_contract, tests.test_finding_guard`, so the
five floors were **refused, not measured**. That run is discarded and is not the reading above. Two
causes, both established rather than assumed:

1. Two runner processes were briefly racing after a detached background shell survived a kill; both
   were terminated and every coverage shard deleted before the authoritative run.
2. The host was at load average 875–972 from unrelated local work (Flutter and Xcode builds, 826
   processes). Under that load three tests failed on timing bounds alone and two modules were killed
   at the 1,800 s runner timeout.

Each of those was re-measured serially once the host fell to load 8: `tests.test_finding_guard`
265 tests **OK** (exit 0), `tests.test_scratch_workspace_contract` 54 tests **OK** (exit 0),
`tests.test_probe_runner` 105 tests **OK** (exit 0). All three earlier failures were load artifacts
in modules this round does not touch. Gate 1 above is the clean re-run on the quiet host.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — sentinel and a real plan path rehydrate, nothing else does` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `tests.test_review_cycle_phase_contract.CycleAContinuationTests.test_every_parent_cycle_reader_admits_one_exact_set` | `_exact_parent_cycle` tail → bare `return` (admit everything) | `match` — exactly the 2 predicted tests went red, restored byte-for-byte |
| `edge 2 — a near-sentinel is still refused` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `tests.test_review_cycle_phase_contract.CycleAContinuationTests.test_every_parent_cycle_reader_admits_one_exact_set` | sentinel compare → `value.strip().casefold() == STANDALONE_PARENT_CYCLE.casefold()` | `match` — exactly that 1 test went red, restored byte-for-byte |
| `edge 3 — the two packages' parent_cycle must still be required equal` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `tests.test_review_cycle_phase_contract.CycleAContinuationTests.test_standalone_sentinel_never_weakens_the_package_equality` | delete `or exact_terminal_context.parent_cycle != package_identity.parent_cycle` from the rehydration equality | `match` — the named test went red plus one pre-existing sibling guard on the same term; observed set recorded as a superset of the predicted |
| `edge 4 — a parented package's behaviour is byte-identical` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `tests.test_review_cycle_phase_contract.CycleAContinuationTests.test_standalone_and_parented_packages_rehydrate_alike` | `_canonical_terminal_ledger_stem` always returns the first-guide stem | `match` — 21 tests went red including the predicted one; the predicted set was a strict subset and the width is itself evidence the parented path is densely pinned |
| `unit scenario — the three parent_cycle sites admit the same set` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `tests.test_review_cycle_phase_contract.CycleAContinuationTests` | `ContinuationPackageIdentity.__post_init__` → `_exact_markdown_path(self.parent_cycle, …)`, the exact defect at emission | `match` — exactly the 3 new tests went red, restored byte-for-byte |
| `integration scenario — standalone builds, parented control stays green` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `tests.test_review_cycle_phase_contract.CycleAContinuationTests.test_standalone_parent_cycle_uses_first_guide_for_ledger_stem` | delete `if value == STANDALONE_PARENT_CYCLE: return` from the shared predicate | `match` — exactly the predicted 4 went red and the ~19 parented rehydration tests stayed green, which is the control half observed |
| `edge 1 — both delimiter forms on two lines is still two matches` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests.test_report_content_contract.DeclaredResultCommitGrammarTests.test_a_second_declared_line_is_refused_whichever_forms_are_mixed` | `if len(matches) != 1:` → `< 1` | `match` — exactly that test, all 10 subtests, restored to the delivered digest |
| `edge 2 — a 39- or 41-character hex run is not a match` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests.test_report_content_contract.DeclaredResultCommitGrammarTests.test_neither_form_admits_a_wrong_length_or_uppercase_value` | `[0-9a-f]{40}` → `[0-9a-f]{39,41}` | `match` — exactly that test, subtests thirty-nine/forty-one/non-hex tail, both roles and both forms |
| `edge 3 — an uppercase hex SHA is not admitted` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests.test_report_content_contract.DeclaredResultCommitGrammarTests.test_neither_form_admits_a_wrong_length_or_uppercase_value` | add `re.IGNORECASE` to the compiled pattern | `match` — exactly that test, uppercase subtest only, both roles and both forms |
| `edge 4 — bare SHA + em-dash + subject admitted, trailing prose not captured` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests.test_report_content_contract.DeclaredResultCommitGrammarTests.test_trailing_prose_after_the_value_is_never_captured` | append `\s*$` to the pattern | `match` — the bullet's own assertion went red, plus the corpus test on 16 further reports; observed set larger than predicted and recorded as observed |
| `unit scenario — each admitted and each refused shape has its own case` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests.test_report_content_contract.DeclaredResultCommitGrammarTests` | `` (?P<tick>`?) `` → `` (?P<tick>`) `` (drop the bare alternative) | `match` — the 4 bare-acceptance tests went red plus 2 more; this is also the measurement proving both committed reports were refused before the change |
| `integration scenario — the corpus run loses the bare-commit failures and no others` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests.test_report_content_contract` | `if len(matches) != 1:` → `< 1` | `mismatch` on the corpus half — the run lost **one** bare-commit failure, not the two the card predicted; the mutation half matched exactly. See `## Deviations from plan` |
| `edge 1 — adding two backtick pairs must not cross a byte target` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | `python3 tools/skill_payload_budget.py` | pad `impl-verify/SKILL.md` from 32,972 B to 41,372 B | `match` — budget went from exit 0 to exit 1 naming `target breach: impl-verify measures 41372 B`; delivered bytes are 32,972 B, 28 B under target; restored clean |
| `edge 2 — the backticks must not terminate or corrupt the surrounding fence` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | `report_template_block(IMPL_VERIFY_SKILL, VERIFICATION_TEMPLATE_ANCHOR)` | insert a closing fence immediately before the `- **Commit:**` line | `match` — the parsed template block fell from 243 lines to 8; delivered bytes parse to 243 with the commit line intact; restored clean |
| `edge 3 — a placeholder must still read as a placeholder` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | the card's own `#### Reading at guide time` one-liner | `- **Commit:** `{SHA}` — {message}` → the same line carrying a literal 40-hex SHA | `match` — `impl_verify_commit_backticked` went `true` → `false`; restored clean |
| `unit scenario — remove either backtick pair and the boolean goes false` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | the card's own `#### Reading at guide time` one-liner | (a) drop `impl-verify`'s pair; (b) drop `start-impl`'s pair | `match` on both halves — (a) `impl_verify_commit_backticked` → `false` with the other still `true`; (b) `start_impl_result_commit_backticked` → `false` with the other still `true`; restored clean |
| `integration scenario — payload budget and skill behaviour contract both still pass` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | `tools/skill_payload_budget.py` and `tests.test_skill_behaviour` | none required beyond the above; the round supplied its own falsification | `match` — both exit 0 on the delivered tree. The bullet was genuinely falsified mid-round: the writer's required +2 B left `tests.test_skill_behaviour` at exit 1 with 7 failures until the integrator re-recorded the maximum, and it now runs 224 tests OK |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows, and no claim. No card in this guide names a managed-child specification in its DoD, and
no managed workspace was allocated this round; the reason is recorded in the
`Managed-probe capacity evidence` cell above.

## Architectural changes

`_exact_parent_cycle` in `references/review-cycle-phase-contract.py` is one shared validating
predicate for every reader of `parent_cycle`: the exact Markdown-path rule with the one exact
sentinel exempted. It adds no state and preserves both call sites' error strings byte-for-byte.

## Warnings

Two-occurrence pattern deliberately extracted rather than fixed twice: `parent_cycle` had exactly
two validating copies, which the protocol's fix-level table would ordinarily repair inline. The
defect *is* the drift between those two copies, so an inline repair would have left the drift merely
detectable while one predicate makes it unrepresentable. Recorded here so the verifier can weigh it.

Six further skills publish a bare `{SHA}` declared-commit line — `product-review/SKILL.md:155`,
`review-cycle/SKILL.md:339`, `extended-code-review/SKILL.md:112`, `outcome-review/SKILL.md:288`,
`pragmatic-review/SKILL.md:136`, `redo-code-review/SKILL.md:181`. None is read by the strict
`report_result_commit` grammar, whose `REPORT_COMMIT_LABEL` covers only the `implementation` and
`verification` roles, so none is the same functional defect IMPL-02 and IMPL-03 close. They are the
same textual class and are left uncorrected: they sit outside IMPL-03's guide-declared scope.

## CLAUDE.md Changes Made

None. No section of `CLAUDE.md` was edited this round.

## Deviations from plan

**1. The integrator changed two paths no writer owns, and the receipts do not cover them.**
`tests/test_skill_behaviour.py` and `tests/fixtures/skill-behaviour/context-budget.json` are in the
result commit and are outside every `worker-terminal-receipt-v1` above. The re-run of the collector
quoted under `## Worker terminal receipts` names both and exits 1, which is the positive proof the
receipts do not pretend to cover them.

The cause is IMPL-03's own required edit. `impl-verify` is the `delivery` family's
`measured_max_skill`, so backticking `{SHA}` moved that family's live invocation maximum from
127,589 B to 127,591 B and left seven `ContextCostTests` assertions red against a recorded figure
that was now stale. IMPL-03's DoD requires `tests/test_skill_behaviour.py` to pass "including its
context-budget assertions", and the failing test's own message prescribes the remedy: re-measure with
`invocation_bytes()` and record the new figure with its rationale. The writer correctly refused to
absorb this silently and flagged it for integration.

The repair follows the chain's established convention rather than inventing one: the IV round-2
receipt is now retained history, **pinned** by `retained_context_remeasurement_history_defects`, and
this round records its own successor `v4_contracts_remeasurement` — delivery +2 B with component
`impl-verify/SKILL.md: +2`, and +0 B for the four other families, each measured live. The chain-head
assertion in `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` was
repointed from the retained receipt to the new head, which is what its own comment already required
("the live receipt is the chain's last link … pinning this to an older receipt would rewrite dated
measurement history"). No recorded historical figure was altered.

The new arm was checked for being load-bearing rather than merely present. Six changes each made
`green_control_context_remeasurement_defects` non-empty: zeroing the delivery delta; zeroing its
component; moving `current_measured_max_bytes` off the live byte count; **rewriting the retained IV
round-2 receipt in place**; deleting the successor receipt; and detaching the rationale from its
receipt. The fourth is the one that matters: the retained history is now genuinely immutable.

**2. IMPL-02's integration scenario did not behave as the card predicted.** The card expected the
corpus run to lose "exactly the two bare-commit failures". It lost one. Both committed reports were
in fact refused by the old grammar and both are read correctly now, but the second report's module
failure is owned by the prose-claim rule, which returns before `report_result_commit` is ever
called. This is a defect in the card's premise, not a shortfall in the work, and it is recorded as a
`mismatch` row rather than smoothed over.

**3. IMPL-03's recorded observable is weaker than the property it stands for.** The card's reading
tests `^- \*\*Commit:\*\* `\{SHA\}`, which requires only the **opening** delimiter. Measured against
the real reader: a value carrying only an opening backtick is refused by `report_result_commit`
(`got 0`), yet the card's reading still returns `true` for it. A future regression of the template to
that half-backticked form would therefore be invisible to this card's own observable while producing
reports the reader refuses. The delivered bytes are correct — both delimiters present, verified — so
this is a note for `outcome-review` about the expected effect, not an open defect in the templates.

**4. Writer 1 delivered no card walk for IMPL-03.** Its return recorded DoD bullets and gate exits
but no per-bullet falsification. Rather than record five `skipped` rows, the integrator measured all
five bullets directly; those rows are in `## Card walk` above and each names its own applied change,
its observed result and its verified restore.

**5. Gate 1 is red on four pre-existing failures**, and a first gate run was discarded. Both are set
out in full under `## Gates`.

## Failed / skipped cards

None. All three requested cards are `implemented`.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-impl-report-20260831-1516.md`
  using this exact implementation-report path.
- The pre-existing `tests.test_report_content_contract` failures need their own source finding and
  guide — three at the committed tree, four before this round's own commit, for the settled-subject
  reason given under `## Gates`. They are content defects in a committed implementation report, a
  corpus leak of the same rule, and a record defect in a committed verification report. None can be
  repaired by editing those artifacts.

## Code-owned cost evidence

```json
{"artifact_commit":"7afe77b986125def364632cd52da55ad7536897c","artifact_path":"docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-impl-report-20260831-1516.md","artifact_sha256":"sha256:efff057097608d37dc315ae8c3686f13f23625c03bcf27607713f3f2d144f606","coordination":{"handoffs":3,"launches":3,"provenance":"event-identities","retries":2,"waits":5},"events":[{"id":"v4round1:launch:v4-impl-01-phase-machine","kind":"launch"},{"id":"v4round1:launch:v4-impl-02-reader","kind":"launch"},{"id":"v4round1:launch:v4-impl-03-templates","kind":"launch"},{"id":"v4round1:handoff:v4-impl-01-phase-machine","kind":"handoff"},{"id":"v4round1:handoff:v4-impl-02-reader","kind":"handoff"},{"id":"v4round1:handoff:v4-impl-03-templates","kind":"handoff"},{"id":"v4round1:wait:python-tier-discarded","kind":"wait"},{"id":"v4round1:wait:python-tier-authoritative","kind":"wait"},{"id":"v4round1:wait:serial-module-isolation","kind":"wait"},{"id":"v4round1:wait:node-block","kind":"wait"},{"id":"v4round1:wait:skill-behaviour-remeasure","kind":"wait"},{"id":"v4round1:retry:context-budget-successor-receipt","kind":"retry"},{"id":"v4round1:retry:runner-race-cleanup","kind":"retry"},{"id":"v4round1:close:integrator","kind":"close"}],"local":{"context_bytes":{"provenance":"context_packet.py full-prefix --toolkit-root /Users/botmateusz/workspaces/claude/claude-skills","value":14439},"prompt_bytes":{"provenance":"exact-guide-bytes docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md","value":18151},"wall_clock_seconds":{"provenance":"sum of measured gate runs: concurrent_test_run authoritative 383.3 s, tests.test_skill_behaviour remeasure 368.6 s, serial isolation 2548.7 s, npm run test 147.7 s, npm run test:coverage 79.0 s","value":3527.3}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Handoff

- Source: `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md`
- Scope: `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03`
- State: `implemented`
- Evidence: 7afe77b986125def364632cd52da55ad7536897c; 17 falsifying changes applied, run and restored; 18 gates read directly, 17 at exit 0 and gate 1 red only on pre-existing failures in two committed reports; the post-staging re-run of the seven reader modules caught and closed two defects in this report before it was committed
- Next: `/impl-verify docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-impl-report-20260831-1516.md`
