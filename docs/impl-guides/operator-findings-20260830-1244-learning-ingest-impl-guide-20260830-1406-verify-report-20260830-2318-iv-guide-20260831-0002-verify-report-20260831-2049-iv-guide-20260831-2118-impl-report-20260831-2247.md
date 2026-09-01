# Implementation Report — operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118

**Delivery round:** 4 of 4
**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md`
- **Source report:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md`
- **Goal doc:** docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md
- **First guide:** docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md
- **Parent cycle:** none — standalone goal
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full — this guide has never been implemented before. It is itself an IV guide, but this report is the first implementation attempt against it, so nothing here is a repair of an earlier attempt at the same guide.
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-03`
- **Worker terminal receipts:** two, both `worker-terminal-receipt-v1`, emitted by `python tools/worker_terminal_record.py --manifest … --terminal-records … --changed-inventory - --expected-base 314f6a262b8b26cd21a7b3cb349a4e200ed5e97e --workspace-mode shared --shared-serial`, exit 0. Reproduced verbatim under `## Worker terminal receipts`. `--shared-serial` is truthful: the two writers ran serialized in one shared checkout, never concurrently.
- **Ownership result:** admitted. The global changed-path set from `git status --porcelain=v1 -z` was exactly `{tests/test_probe_runner.py, tests/test_report_content_contract.py, tools/probe_runner.py}`, equal to the union of the two validated worker sets with nothing global-only and nothing worker-only, and no path claimed by two workers. The integrator changed no file any writer owned, and added only this report.
- **Result commit:** `2d789f7aea5ca3d5dc1837a4f810316790b74afa`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** shared working directory, two writers serialized, then one integrator. Claude Code on claude-opus-5. Python 3.14.5 from the pinned venv at `/tmp/claude-skills-learning-ingest-venv.bv9PHg`, Node v22.22.3 from `/usr/local/opt/node@22`, `CHROME_PATH` the pinned Chrome for Testing 151.0.7922.47. No sub-agent launch call was made by the integrator; the two writers were dispatched by the orchestrating session before this report existed.
- **Reasoning tier applied:** the guide plans all three cards `high` on the `default` start profile, two workstreams. The integrator resolved to model `claude-opus-5`. **The effort half is unresolved and is recorded as unresolved rather than assumed** — this session exposed no effort coordinate the integrator could read back, and per CLAUDE.md a session-mode name is not a point on the effort scale and must never be folded into the model half to make the row look resolved. Per-writer model and effort were likewise not exposed to the integrator and are not reconstructed here; the writers' own returns record no resolved effort value either.
- **Agent bases:** both writers reported `final_head` `314f6a262b8b26cd21a7b3cb349a4e200ed5e97e`, equal to the expected base, and the integrator confirmed `git rev-parse HEAD` was the same value with the tree dirty only in the three owned paths. No writer committed. The clean-ancestor recovery was never entered and no fast-forward was performed, because HEAD already equalled the expected base. No mismatch arose.
- **Routing receipt:** source `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md`; target subset IV-01, IV-02, IV-03, IV-04; open set at entry three cards, all attempted; route two serialized writers in the shared target checkout plus one integrator; authority the integrator for integration and gates, with the independent verdict reserved to a fresh `/impl-verify`; capability full-route worker protocol transport, digest `sha256:8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c` recomputed from `/Users/botmateusz/workspaces/claude/claude-skills/references/worker-execution-protocol.md` and matched before work; expected base `314f6a262b8b26cd21a7b3cb349a4e200ed5e97e`; started HEAD the same; workspace shared; execution owners `worker:r4-contract` and `worker:r4-probe-runner`; integration owner the author of this report; verdict owner the fresh `/impl-verify` that follows; no fallback, no escalation, no retry.
- **Cost vector:** tokens `unavailable` — the runtime exposed no native token count to this integrator; money `unavailable` for the same reason. Wall clock, measured locally by the integrator: `tools/concurrent_test_run.py` 295.5 s before the commit and 310.9 s after it; the five coverage floors, lossless guard, payload budget, Ruff format, Ruff check, mypy and shellcheck together under 60 s; Node block `npm ci` plus audit policy plus `npm run test` (103.6 s of test duration) plus `npm run test:coverage`, `npm run format:check` and `npm run lint`; card readings re-measured by the integrator 3.2 s, 68.6 s, under 1 s and three managed-workspace admission attempts of ~3 s each. Coordination: 0 launches by the integrator, 2 writer handoffs consumed, 0 waits on live peers (the writers were serialized and both terminal before integration), 0 retries. Prompt/context bytes: this round changes no mandatory invocation-path file — its three code paths are `tests/` and `tools/` modules that no skill's invocation set contains, and its one added path is a report under `docs/impl-guides/` — so no mandatory family's budget moves.
- **Baseline tests:** Python 1,860 tests across 46 modules; Node 371 tests.
- **Final tests:** Python 1,889 tests across 46 modules (+29 new); Node 371 tests, 366 pass, 0 fail, 5 skipped (+0 new). The +29 is derived, not asserted: `git show <base>:<path> | grep -cE '^    def test_'` against the same command at HEAD gives `tests/test_report_content_contract.py` 177 → 192 (+15) and `tests/test_probe_runner.py` 108 → 122 (+14).
- **Branch coverage (changed files):** `tools/probe_runner.py` 88% (1099 statements, 119 missed, 376 branches, 51 partial). The two changed test modules are not in any floor's include set. All five published floors were measured whole from the post-commit combined dataset and are green: `references/finding_guard.py` 92% (floor 91), `tools/*` 85% (floor 83), `references/scratch_workspace.py` 83% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85), `references/learning_report_guard.py` 98% (floor 95). Node coverage receipt `design-prototype/node-coverage-receipt/v1`, status `passed`, 371 tests, evidence digest `sha256:b8874df34b3aceb6e0d28aa494740a04abe09666ff9d51e1da9f5c708f3f3339`, 101,252 evidence bytes.
- **Mutation score (changed files):** not measured as a score, and no percentage is claimed. Seven falsifying mutations for `IMPL-01` and `IMPL-02` are **permanent and self-executing** — they live inside the committed test module, apply the change in-process, run the rule they target, assert it fails, and restore in a `finally` — so they executed inside the integrator's own full-tier run rather than being taken on report. Each is named in `## Card walk`.
- **Managed-probe capacity evidence:** three admission attempts, all **refused before allocation**, so no managed workspace was created and no capacity was consumed. Limits on every attempt: `max_live_owners` 1, `max_managed_bytes` 2000000000, `min_free_bytes` 5000000000. Estimate: `null` — admission refused at the semantics stage, before any estimate was computed, with `refusal_reason` prefixed `estimate-unavailable:`. Observed bytes: `managed_allocated_bytes_before` 0 and `managed_allocated_bytes_after` 0 on all three. Live-owner concurrency: `live_owners_before` and `live_owners_after` both empty on all three; the integrator ran them serially after both writers were terminal. `allocation_attempted: false` and `allocation_created: false` on all three.
- **Managed-probe owner closeout:** `verifier:eff-node`, `verifier:eff-node-t1` and `verifier:eff-node-t2`, each returning `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** measured in the target checkout immediately before staging this report, each with its command — worktrees beyond the primary checkout 5 (`git worktree list --porcelain | grep -c '^worktree '` = 6, including this checkout); `impl-save/*` tag count 0 (`git tag --list 'impl-save/*' | wc -l`); `worktree-wf_*` branch count 0 (`git for-each-ref --format='%(refname)' 'refs/heads/worktree-wf_*' | wc -l`); tracked-list bytes 88,488 (`git ls-files | wc -c`); untracked-list bytes 0 (`git ls-files --others --exclude-standard | wc -c`); index-list bytes 145,388 (`git ls-files --stage | wc -c`); refs 82 (`git for-each-ref | wc -l`); stashes 0 (`git stash list | wc -l`). No local or shared Git configuration, ref, or Git-administration file was modified by this round, and no foreign worktree was touched. `git status --porcelain` was empty after the commit and after each card reading that wrote a scratch input.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo . --assert-clean --json`, exit 0, returning `"managed_path_count": 0`, `"managed_registered_count": 0`, `"allocated_bytes": 0`, `"logical_bytes": 0`, `"rows": []`, `"violations": []`, `"duplicate_owners": []`, `"registry_path_divergence": []`, `"private_object_stores": []`. Run once, after both writers were terminal.
- **Total cards:** 3 | ✅ 2 | ❌ 1 | ⏸️ 0
- **Cards merged (shared root cause):** none — `IMPL-01` and `IMPL-02` share a file but not a root cause, and the guide plans them as one workstream rather than one card.

## Worker terminal receipts

Canonical output of `tools/worker_terminal_record.py`, exit 0, reproduced verbatim:

```json
[{"actual_changed_paths":["tests/test_report_content_contract.py"],"cards":["IMPL-01","IMPL-02"],"collector_status":"normal","final_head":"314f6a262b8b26cd21a7b3cb349a4e200ed5e97e","owner":"worker:r4-contract","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_probe_runner.py","tools/probe_runner.py"],"cards":["IMPL-03"],"collector_status":"normal","final_head":"314f6a262b8b26cd21a7b3cb349a4e200ed5e97e","owner":"worker:r4-probe-runner","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]
```

## Target findings and severity

| ID | Severity | State |
|---|---|---|
| `IV-01` | critical | implemented, re-measured by the integrator at the result commit, awaiting independent verification |
| `IV-02` | critical | implemented, re-measured by the integrator at the result commit, awaiting independent verification |
| `IV-04` | medium | implemented, re-measured by the integrator at the result commit, awaiting independent verification |
| `IV-03` | medium | partially implemented — the enumerator lands and is tested, but the card's first DoD bullet is measurably not satisfied; see `## Failed / skipped cards` |

## Card readings at the result commit

Each card's `#### Reading at guide time` block was re-run by the **integrator** against
`2d789f7aea5ca3d5dc1837a4f810316790b74afa` on a clean tree. A writer self-check is not independent
evidence, so the writers' values were not relied on; where the integrator's reading differs from a
writer's, the integrator's is reported and the difference is explained.

| Card | Finding | Value at emission | Value at the result commit | Command |
|---|---|---|---|---|
| IMPL-01 | `IV-01` | 2 failures, `status=1` | `Ran 9 tests`, `OK`, `status=0`, 0 failures | `python3 -m unittest tests.test_report_content_contract.ChainHeadInImplementationReportsTests` |
| IMPL-01 | `IV-02` | 1 failure, `status=1` | `Ran 18 tests in 68.648s`, `OK`, `status=0`, 0 failures | `python3 -m unittest tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests` |
| IMPL-02 | `IV-04` | `clean 0 probed 21` | `clean 0 probed 0` | the finding's own `Read how` one-liner, verbatim |
| IMPL-03 | `IV-03` | `status=1`, admission refused `predicted-test-unknown`, nothing allocated | **still `status=1`**, admission still refused `predicted-test-unknown`, `allocation_attempted: false`, nothing allocated | the finding's own `Read how`, verbatim |

`IMPL-03`'s reading is the one that did not move, and the integrator measured **two independent
causes** rather than accepting one:

1. **The identity the guide's spec predicts exists nowhere.** `the outer bound stops a run that
   outlives its budget and names the budget` is declared in neither language. Refusing it is the
   card's own second DoD bullet working correctly, so DoD bullets 1 and 2 are in direct conflict for
   this particular spec.
2. **A real Node identity is refused on that route too, from outside the card's scope.** The
   integrator re-ran the same spec with the real title
   `the outer Node test bound fails by name and escalates to a process-group SIGKILL`, taken from
   `design-prototype/tools/test/quality/executable-quality.test.js`, through the target checkout's
   own `references/scratch_workspace.py`. It is still refused `predicted-test-unknown`, with
   `allocation_attempted: false`. The cause is `references/scratch_workspace.py`'s pre-allocation
   virtual tree, which the integrator read directly: it collects `path.parts[0] == "tests" and
   path.suffix == ".py"`, so no Node source ever reaches the inventory the pre-allocation check
   consumes. That file is outside `IMPL-03`'s declared `Files` scope and is owned by no writer this
   round, so neither writer could touch it under the shared-directory rule.

On the route the card **does** own, the gap is closed, measured by the integrator in-process:
`node_test_inventory` enumerates 364 Node titles, `python_test_inventory` 1,881, the union 2,245;
the real title above is a member and the guide's invented one is not.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-01` | implemented | `2d789f7aea5ca3d5dc1837a4f810316790b74afa`; `python3 -m unittest tests.test_report_content_contract.ChainHeadInImplementationReportsTests tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests` → `OK`, exit 0, where both were red at emission |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-02` | implemented | `2d789f7aea5ca3d5dc1837a4f810316790b74afa`; the finding's own one-liner reads `clean 0 probed 0` where it read `clean 0 probed 21`, and `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_a_prose_mention_of_the_marker_stays_on_the_direct_branch` is green |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-03` | blocked | `2d789f7aea5ca3d5dc1837a4f810316790b74afa` carries the enumerator and 14 new tests, and `tests.test_probe_runner` is green at 119 tests with `tools/probe_runner.py` at 88%; but DoD bullet 1 is measurably not satisfied and the residual blocker is `references/scratch_workspace.py`, outside this card's `Files` scope |

Fix level: `IMPL-01` inline (2 occurrences of the discharge shape, both new); `IMPL-02` shared
mechanism (3 occurrences of the substring test, one predicate extracted and all three call sites
migrated); `IMPL-03` inline (1 occurrence).

## Gates

Every gate below was run by the integrator on the integrated tree, and every exit code is a real
captured status, not a transcript reading.

| Gate | Command | Exit |
|---|---|---|
| Ownership receipts | `python tools/worker_terminal_record.py --manifest … --terminal-records … --changed-inventory - --expected-base 314f6a26… --workspace-mode shared --shared-serial` | 0 |
| Python suite, **before** the commit | `python3 tools/concurrent_test_run.py` | **1** |
| Python suite, **after** the commit | `python3 tools/concurrent_test_run.py` | **0** |
| Coverage floor | `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` | 0 |
| Coverage floor | `python3 -m coverage report --include='tools/*' --fail-under=83` | 0 |
| Coverage floor | `python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83` | 0 |
| Coverage floor | `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` | 0 |
| Coverage floor | `python3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95` | 0 |
| Lossless guard | `python3 references/finding_guard.py check --root . --base HEAD` | 0 |
| Payload budget | `python3 tools/skill_payload_budget.py` | 0 |
| Ruff format | `python3 -m ruff format --check .` | 0 |
| Ruff check | `python3 -m ruff check .` | 0 |
| mypy | `python3 -m mypy` | 0 |
| shellcheck | `git ls-files -z -- '*.sh' \| xargs -0 shellcheck --severity=error` | 0 |
| Node install | `npm ci` | 0 |
| Node audit policy | `node quality/check-npm-audit.js …` | 0 |
| Node suite | `npm run test` | 0 |
| Node coverage | `npm run test:coverage` | 0 |
| Node format | `npm run format:check` | 0 |
| Node lint | `npm run lint` | 0 |
| Global managed audit | `python3 …/references/scratch_workspace.py audit --repo . --assert-clean --json` | 0 |

`python3 tools/concurrent_test_run.py` printed
`Ran 1889 tests in 310.9s across 46 modules (0 failed)` after the commit. **That is this round's
whole point:** the runner had exited 1 for the entire session on three failures in
`tests.test_report_content_contract`, and `IMPL-01` and `IMPL-02` discharge all three.

### The pre-commit exit 1, attributed by measurement

The identical command exited 1 before the commit, on **one** failure, and that failure is neither of
the three the round set out to discharge. It was
`CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`
on `…-iv-guide-20260831-0002-impl-report-20260831-1016.md`, asserting
`['report claims probe evidence but its Probe results table has no row'] != []`.

The integrator did not take the writer's account of this and instead measured the mechanism:

- `rule_module_boundary()` returns `None` whenever any `RULE_MODULE_PATHS` file differs from HEAD,
  which the module documents as failing **open into the full sweep**. Measured on the dirty tree:
  `rule_module_boundary()` → `None`, `settled_report_paths()` → `None`, so every subject is asserted.
- On a clean tree the boundary is `7afe77b986125def364632cd52da55ad7536897c`. The failing subject's
  adding commit is `a9527a2be51e0c517a60711323003c3198f4e0d6`, and
  `git merge-base --is-ancestor a9527a2 7afe77b` exits 0, so the subject is settled and narrowed out.
- `paths_added_before("HEAD")` was evaluated directly before committing and **contains** the failing
  subject, so once the commit made the rule module clean again the boundary advanced to the new
  commit — a descendant of every one of those — and the subject stayed settled.
- The post-commit run confirmed it empirically rather than by inference: exit 0, 0 failed.

So the pre-commit exit 1 is a property of the uncommitted rule module, not of any card, and it was
resolved by the commit rather than papered over. **It is nevertheless a real latent defect and is
recorded below as follow-up owed to a future round**, because the next round that touches a rule
module will surface it again against a committed, immutable report.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — a post-cutoff report violating the chain-head rule fails exactly as before` | `…-iv-guide-20260831-2118.md#IMPL-01` | `tests.test_report_content_contract.ChainHeadInImplementationReportsTests.test_a_synthesised_post_rule_violator_is_still_caught` | constructed a 2099-dated report whose chain head names a verification report of a foreign guide, and asserted it is absent from `CHAIN_HEAD_EXCEPTIONS` before asserting it is caught | `match` — the constructed violator is rejected and the test states why it is caught; green in the integrator's own full-tier run |
| `edge 2 — a post-cutoff verification report with a malformed admission record fails exactly as before` | `…-iv-guide-20260831-2118.md#IMPL-01` | `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_staged_corpus_assertion_rejects_a_missing_direct_record` | constructed a 2099-dated verification report with no valid direct record, asserting absence from `DIRECT_ADMISSION_EXCEPTIONS` first | `match` — rejected; green in the integrator's own full-tier run |
| `edge 3 — the discharge list is exact: an artifact not on it gets no exemption, whatever its date` | `…-iv-guide-20260831-2118.md#IMPL-01` | `tests.test_report_content_contract.DischargeEnumerationTests.test_widening_the_discharge_to_that_violator_is_what_would_pass_it` | in-process: widened the discharge to cover the synthesised violator, ran the violator test, restored in `finally` | `match` — with the entry widened the violator test stopped failing, proving the exact-path key and not a date is what withholds the exemption; ran inside the integrator's full-tier run |
| `edge 4 — removing any entry reddens the corresponding rule again` | `…-iv-guide-20260831-2118.md#IMPL-01` | `tests.test_report_content_contract.DischargeEnumerationTests.test_emptying_the_discharge_reddens_both_rules_it_carries` | in-process: `CHAIN_HEAD_EXCEPTIONS.clear()`, ran both consumer rules as subtests, restored in `finally` | `match` — both `test_no_post_rule_report_violates_the_chain_head_rule` and `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` went red with the map emptied; ran inside the integrator's full-tier run |
| `scenario 1 — unit: each discharged artifact is named and each rule passes over the current corpus; mutation deletes an entry` | `…-iv-guide-20260831-2118.md#IMPL-01` | `tests.test_report_content_contract.DischargeEnumerationTests.test_emptying_the_admission_discharge_reddens_the_rule_it_carries` | in-process: emptied `DIRECT_ADMISSION_EXCEPTIONS`, ran the corpus rule, restored in `finally` | `match` — `test_every_post_rule_verification_report_has_one_valid_direct_record` went red with the map emptied; ran inside the integrator's full-tier run |
| `scenario 2 — integration: a synthesised post-cutoff report violating each rule still fails; mutation widens the discharge` | `…-iv-guide-20260831-2118.md#IMPL-01` | `tests.test_report_content_contract.DischargeEnumerationTests.test_widening_the_discharge_to_that_report_is_what_would_pass_it` | in-process: added the synthesised report's path to `DIRECT_ADMISSION_EXCEPTIONS`, ran the synthesised-report test, restored in `finally` | `match` — the synthesised-report test stopped failing only once widened; ran inside the integrator's full-tier run |
| `edge 1 — the marker inside a fenced block or a quoted line does not select the branch` | `…-iv-guide-20260831-2118.md#IMPL-02` | `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_only_the_verification_moment_field_line_selects_the_blocked_branch` | fed the marker as fenced content, as a quoted line, and as a field line outside `## Verification moment` | `match` — all three select `False` and only the exact in-section field line selects `True`; green in the integrator's own full-tier run |
| `edge 2 — the marker as an exact field line in the admission section does select it` | `…-iv-guide-20260831-2118.md#IMPL-02` | `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_canonical_pre_admission_block_passes_and_normal_reports_stay_direct` | none — the pre-existing canonical case was left untouched to prove the narrowing removed no recognition | `cited, not covered` — held by an untouched pre-existing test plus the new `test_a_duplicated_or_miscased_marker_field_still_selects_and_still_fails`; no mutation of the integrator's own was applied to this bullet |
| `edge 3 — a report with both a valid direct record and a canonical blocked field set is still an error` | `…-iv-guide-20260831-2118.md#IMPL-02` | `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_a_canonical_blocked_field_beside_a_direct_record_stays_an_error` | constructed a report carrying both forms at once | `match` — the two forms remain exclusive and the constructed report is an error; green in the integrator's own full-tier run |
| `scenario 1 — unit: prose mention vs canonical field line select different branches; mutation reverts to whole-text matching` | `…-iv-guide-20260831-2118.md#IMPL-02` | `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_reverting_to_whole_text_matching_reddens_the_prose_test` | in-process: rebound `selects_pre_admission_blocked_form` to `lambda text: PRE_ADMISSION_BLOCKED_MARKER in text`, ran the prose test, restored in `finally` | `match` — the prose case went red under whole-text matching and is green under the structural predicate; ran inside the integrator's full-tier run |
| `scenario 2 — integration: the committed report that emitted the finding reads under the direct-record branch` | `…-iv-guide-20260831-2118.md#IMPL-02` | `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_the_report_that_emitted_the_finding_reads_under_the_direct_branch` | none — the committed report is read as-is, and separately the finding's own one-liner was re-run by the integrator | `match` — the integrator's own re-run of the finding's `Read how` prints `clean 0 probed 0` against `clean 0 probed 21` at emission |
| `edge 1 — a Node identity that exists is admitted; one that does not is refused with the same error` | `…-iv-guide-20260831-2118.md#IMPL-03` | `tests.test_probe_runner.NodeTestInventoryTests.test_a_real_node_identity_is_enumerable_and_a_fabricated_one_is_not` | the integrator additionally called `node_test_inventory`, `python_test_inventory` and `test_inventory` in-process against the real tree | `match` on the filesystem inventory route — 364 Node titles, the real title a member, the fabricated one not. **Not satisfied on the `run-probes` route**: the integrator ran a spec naming the real title through the target's own `scratch_workspace.py` and it was still refused `predicted-test-unknown` |
| `edge 2 — enumeration does not execute the Node suite, so it costs no Node runtime` | `…-iv-guide-20260831-2118.md#IMPL-03` | `tests.test_probe_runner.NodeTestInventoryTests.test_every_enumerated_title_occurs_verbatim_in_its_own_source` | none — enumeration is static parsing; the integrator confirmed the in-process inventory calls returned with no Node process spawned | `cited, not covered` — held by static parsing plus `test_discovery_follows_the_runner_patterns_and_prunes_vendored_trees`; no falsifying mutation of the integrator's own was applied |
| `edge 3 — a repository with no Node tests at all still enumerates its Python tests and refuses unknown names` | `…-iv-guide-20260831-2118.md#IMPL-03` | `tests.test_probe_runner.NodeTestInventoryTests.test_a_repository_with_no_node_tests_still_refuses_an_unknown_name` | constructed a fixture repository containing Python tests and no Node sources | `match` — Python enumeration is unaffected and an unknown name is still refused; green in the integrator's own full-tier run |
| `scenario 1 — unit: a real Node identity is enumerable, a fabricated one is not; mutation drops the Node arm` | `…-iv-guide-20260831-2118.md#IMPL-03` | `tests.test_probe_runner.NodeTestInventoryTests.test_the_node_arm_is_what_admits_a_node_identity` | in-process: dropped the Node arm from the union and re-asked for the real identity | `match` — the real-identity assertion went red with the arm dropped, so the arm and not a widened predicate is carrying it; ran inside the integrator's full-tier run |
| `scenario 2 — integration: the round-3 refused spec is admitted and its probe runs` | `…-iv-guide-20260831-2118.md#IMPL-03` | `tests.test_probe_runner.NodeTestInventoryTests.test_the_round_three_spec_is_refused_only_for_the_name_it_invented` | the integrator re-ran the guide's exact `Read how`, and then the same spec with the real Node title substituted | `refused` — **not satisfied.** Both runs were refused `predicted-test-unknown` with `allocation_attempted: false`. Two independent causes, both measured, in `## Failed / skipped cards` |

Every `…-iv-guide-20260831-2118.md#IMPL-nn` above abbreviates the full guide path recorded in
`## Card results`; the guide is the single one named in `**Source guide:**`.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows, and this report makes no claim of managed-workspace evidence anywhere. Three admission
attempts were made while re-measuring `IMPL-03`'s card reading; all three were refused at the
semantics stage before allocation, so no managed workspace was ever created, no baseline was
collected, and there is no set difference to report. Those three attempts are recorded as capacity
evidence and owner closeouts in `## Summary`, and as a card reading above — never as evidence of a
falsifying mutation. Every mutation this round measured was applied in-process by a committed test
and restored in a `finally`, and each is a `## Card walk` row.

## Architectural changes

1. **Enumerated, path-exact discharge for committed non-conformant lifecycle artifacts.** Two new
   maps in `tests/test_report_content_contract.py`, `CHAIN_HEAD_EXCEPTIONS` and
   `DIRECT_ADMISSION_EXCEPTIONS`, each keyed by an exact repository-relative report path with no
   date, age or glob anywhere in the key. This follows the module's three existing precedents
   (`TIER_ROW_EXCEPTIONS`, `TIER_FIELD_EXCEPTIONS`, `COST_VECTOR_EXCEPTIONS`) rather than inventing
   a mechanism, which is what `IV-01` itself recommended. Both maps are guarded in both directions:
   emptying one turns its rule red, and widening one turns the synthesised-violator test green, so
   neither can silently become a blanket exemption.
2. **`selects_pre_admission_blocked_form()`** in the same module, extracted because the substring
   test appeared three times. It asks whether the marker is a **field value inside the report's own
   `## Verification moment` section**, by membership rather than list equality — which is what keeps
   a duplicated or miscased marker field on the blocked branch, failing there on the exact-line
   check exactly as before, instead of escaping into the direct branch.
3. **`node_test_inventory()` beside `python_test_inventory()`** in `tools/probe_runner.py`, with
   `test_inventory()` now their union. Node titles are parsed statically from the sources
   `node --test` collects; no Node process is spawned. The Python arm was relocated verbatim and its
   result is set-identical to the pre-change algorithm.

## Warnings

- **The emptiness guard on the test inventory is global (the union), not per-language, and that is
  deliberate.** A language-scoped guard would have let `IMPL-03`'s reading print admission, but only
  by reading "no Node corpus visible" as permission to admit any prose-shaped prediction — which on
  the starved pre-allocation route means it stops refusing typos rather than starts admitting real
  names. Whoever revisits `IMPL-03` should not "fix" it that way.
- **The admission discharge is whole-subject, not error-list-anchored.** `direct_admission_discharged`
  skips the entire report, so a future parser change that adds a *new* error to that one committed
  report is absorbed silently until the bijection test retires the entry. Report-content anchoring
  was chosen to match all three existing precedents, and because `IMPL-02` itself changes that
  report's error list from 20 to 3 in the same round, which would have invalidated an error-list
  anchor written for `IMPL-01`.
- **Two occurrences, not refactored:** `chain_head_discharged` and `direct_admission_discharged` are
  parallel two-line lookups with different field semantics. At two occurrences the protocol calls
  for an inline fix plus this warning, not an extraction.

## CLAUDE.md Changes Made

None. This round changes no published gate command, no architectural boundary and no convention
that CLAUDE.md records. The three failures it discharges were never recorded in CLAUDE.md as
current state, and the one latent defect it surfaced is recorded in `## Follow-up` rather than in
CLAUDE.md, because it is open work for a future round rather than a settled fact.

## Deviations from plan

1. **`IMPL-03`'s first DoD bullet is not satisfied, and no attempt was made to satisfy it by
   weakening the refusal.** The guide asks that the exact round-3 spec be admitted. Doing so would
   require admitting a predicted test identity that is declared nowhere in this repository in either
   language, which the card's own second DoD bullet forbids. The two bullets are in direct conflict
   for that spec, and the writer chose the bullet that preserves the guard. The integrator confirmed
   the conflict independently by substituting a real Node title and re-running.
2. **`references/scratch_workspace.py` was not modified, though one line in it is the residual
   blocker.** It is outside `IMPL-03`'s declared `Files` scope and owned by no writer this round.
   The protocol's shared-directory rule forbids a writer touching a file it does not own, and its
   Step 7 requires asking before widening scope. Neither writer nor integrator widened it.
3. **`IMPL-01` and `IMPL-02` were measured with in-source apply/run/restore rather than through the
   managed CLI.** Neither card's DoD names a mutation probe, so protocol Step 4 item 10 does not
   apply. The spec would additionally have had to live outside the writer's owned paths, and would
   have predicted tests that exist only in an overlay. The mutations were instead made **permanent
   and self-executing** inside the committed test module, which is strictly stronger than a
   one-time measurement: they re-run on every future gate. This is flagged for the verifier as a
   route choice rather than presented as managed-workspace evidence.
4. **The integrator re-measured all four card readings rather than accepting the writers' values.**
   Three matched the writers' reports. `IMPL-03`'s refusal message differs from the writer's quoted
   text depending on which checkout's `scratch_workspace.py` is invoked: the guide's `Read how`
   names an absolute path into the canonical toolkit, whose `tools/probe_runner.py` does **not**
   carry this round's change, so that command exercises the unpatched enumerator. The integrator ran
   it both ways and reports both; the conclusion (`status=1`, refused, nothing allocated) is the same
   either way, but only the target-checkout run is evidence about this round's code.
5. **A pre-commit gate exit of 1 is reported rather than suppressed.** See
   `### The pre-commit exit 1, attributed by measurement`. The commit was made after that exit was
   read from a real status and after the narrowing mechanism was measured directly, and the
   post-commit re-run is the authoritative reading.

## Failed / skipped cards

**`IMPL-03` — blocked, not failed and not skipped.** Its enumerator landed, is covered at 88%, and
carries 14 new tests; four of its five DoD bullets are satisfied and measured. The first is not, for
two causes the integrator measured independently:

- **Cause A, in the guide:** the spec's predicted identity
  `the outer bound stops a run that outlives its budget and names the budget` is declared nowhere in
  this repository. `grep -rn "outlives its budget" .` returns only the lifecycle documents that
  quote the spec itself. Admitting it would mean admitting a name for a test that does not exist,
  which DoD bullet 2 explicitly forbids.
- **Cause B, outside the card's scope:** even with a real Node title substituted, the same spec is
  refused `predicted-test-unknown` on the `run-probes` route. `references/scratch_workspace.py`
  builds its pre-allocation virtual tree from `path.parts[0] == "tests" and path.suffix == ".py"`
  only, so no Node source is present when the pre-allocation check enumerates. The fix is a
  one-line predicate widening in a file this card does not own.

A third gap sits behind both and is worth naming before someone declares `IMPL-03` closable: even an
admitted Node spec would not score. `reported_test_count`, `failing_test_identities` and
`uncollected_reason` in `tools/probe_runner.py` parse `unittest`'s `Ran N tests` and failure
grammars, which `node --test` does not print — so an admitted Node run would be recorded
`refused / baseline-uncollected` rather than a match or a mismatch. Teaching the runner a second
output grammar changes the verdict machinery, not the enumerator, and belongs in its own card.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-impl-report-20260831-2247.md`
  using this exact implementation-report path; never discover or substitute it.
- **Open work this round measured but is not authorized to close.** Three items, none of which any
  card here owns, and each of which needs a finding of its own before a discharge entry could name
  it — `references/committed-artifact-repair.md` step 3 forbids inventing one:
  1. `report_payload_violations` reads a claim of managed-workspace evidence out of **whole-document
     prose**, so a committed report whose mandatory `## Card walk` table legitimately uses the
     vocabulary is reclassified as claiming evidence it never claimed. This is a **third instance of
     the same defect class as `IV-04`**, on a rule none of `IV-01`, `IV-02` or `IV-04` names. It is
     currently invisible because the rule-module boundary narrows it away, and it resurfaces on every
     round that touches a rule module.
  2. `references/scratch_workspace.py`'s pre-allocation virtual tree excludes every non-Python
     source, which is Cause B above.
  3. `tools/probe_runner.py`'s output readers understand only `unittest` grammars, so a Node run
     cannot be scored even once admitted.
- Run `/redo-code-review` after a major wave.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md`
- Scope: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md#IMPL-03`
- State: `partial`
- Evidence: `2d789f7aea5ca3d5dc1837a4f810316790b74afa`; `python3 tools/concurrent_test_run.py` → `Ran 1889 tests in 310.9s across 46 modules (0 failed)`, exit 0
- Next: `/impl-verify docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-impl-report-20260831-2247.md`
