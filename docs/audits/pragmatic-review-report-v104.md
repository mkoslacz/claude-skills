# Pragmatic Review — v104

## Review moment
- **Date:** 2026-11-22 21:10:54
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** fc4d3dadbfd5cc48230a7197edefd49e5219a842 — chore(context): re-record the delivery figures IMPL-2 moved [16.12.26 integration]
- **Scope:** two failures, taken under the standing G-162 route.
  - **Subject A (consumer).** The operator relayed it on 2026-11-22. The cpto_playbook cycle `docs/plumbrule/impl-guides/review-cycle-capability-20261122-1111-full-budget-formats.md` is on another machine. Its wave 1 had three native Codex writers under reservation `98154f45638201ba5b365a6f841a712a74b327dc`. All three reached `completed`. The close captured only Agent 1, which had 0 child rollouts. Agents 2 and 3 had 3 and 2 children, and both were refused with "native return must identify exactly one terminal writer". The consumer's evidence files are not on this host, so its claims were treated as claims and re-measured on synthetic records.
  - **Subject B (self-found).** On run `c30-v102-w1`, the first `close-round 1 c30-v102-w1 --final` failed at `close:collect`. The cause was that `close`'s `context` step wrote `tests/fixtures/skill-behaviour/context-budget.json` and nothing staged or committed it.
  - **Code read:**
    - `tools/round_evidence.py` `capture`, its native branch;
    - `tools/protected_runtime_record.py` `_NativeRecordAdapter`, `CodexNativeRecordAdapter._writers_for_groups`, `_codex_bound_rollouts`, `_codex_rollout_writers` and `launch_coordinates`;
    - `tools/codex_thread.py` `child_rollouts` and `retain_writer_record`;
    - `tools/wave_driver.py` `close`, its `context` and `commit` steps, and `CLOSE_STEPS`;
    - `tools/context_budget_rerecord.py` `apply` and `apply_with_provenance`;
    - `references/finding_guard.py` `_abandoned_findings`;
    - `impl-verify/SKILL.md` `## FRESH SESSION REQUIREMENT` and `## PRE-ADMISSION BLOCKED FORM`;
    - `references/review-lifecycle.md` "Abandoned planning";
    - `references/prototype-delivery-phase-machine.md` `recover_pre_admission_block`;
    - `references/implementation-report-authorship.md` `capture --unadmitted`;
    - `references/inline-repair.md`.
  - **Records read:** `records.noindex/c30-v102-w1/close-round-1-run-1.json`, the failed first close. It is read only.
  - **Where readings ran:** fresh `git clone --shared` clones under `…/v104/`.
    - `clone` holds `fix.patch`.
    - `ctx` was checked out at `d54e459f` (IMPL-2 integrated, fixture not yet re-recorded), then at `fc4d3dad`.
    - The probe script is `probe/point5.py`. It builds root and child rollouts and their result manifest with the suite's own `ProtectedRuntimeRecordTests` builders.
    - Its fixtures are temporary directories that the script's cleanup removes.
  - **Not repeated:**
    - v102 `CR-01` settled replan-coverage admission.
    - v49 settled the same-attempt successor route.
    - 16.12.0 (G-157, G-159) settled `capture --unadmitted`.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.25

## Summary

The consumer's cause is confirmed exactly. The Codex adapter's `read_writers` returns one row per bound thread: the root plus every subAgent child. That design is deliberate (`a804598a`, 2026-09-05), so that the protected writer union admits each child with its own model/effort pair. Capture was written the same day (`5b4b2ab5`) for single-thread records and counts those rows as sibling writers. No capture test ever fed it a child manifest. The measured writers lists for 0, 3 and 2 children are 1, 4 and 3 rows, and capture admits only the first. The subtraction is to take the children out of capture's count, which is a three-line, one-file change. It fits `references/inline-repair.md`'s bound.

Subject B is a stub that diverged from the real tool. The test stub for `context_budget_rerecord.py` stages what it writes, but the real `apply` does not. The `commit` step then reads the empty index as "the commit is already in the tree", and `collect` refuses the dirty root. Measured: the bytes that the plain `apply` writes equal the coordinator's committed `fc4d3dad` fixture. So the step's design (re-record, then commit, in one close) is right, and only the staging and a message are missing. That fix is outside the inline bound.

The consumer's other two asks need no new route:
- The pre-admission `not checked` row is deliberately the only non-closing abstention.
- `capture --unadmitted` is the legal route for bytes that reached `main`.
- A bare `Agent` launch of `/impl-verify` is blocked on `accepted_model` by design.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_evidence.py` `capture`, native branch: `writers = adapter.read_writers(record)["writers"]` followed by `if len(writers) != 1: raise RoundEvidenceError("native return must identify exactly one terminal writer")`. Test home: `tests/test_round_evidence.py` `RoundEvidenceTests` | **Every completed native Codex writer that spawned a bound subAgent child is uncapturable.** Measured with `probe/point5.py` at `fc4d3dad` (`test.log`). 0 children: `read_writers` returns 1 owner and capture admits it. 3 children: 4 owners, all `complete`, capture refused. 2 children: 3 owners, capture refused. At the consumer this cost 2 of 3 writers, a `pre-admission-blocked-v1` verification recording every card `not checked`, and a gate-bypassing operator close (`38d5df0`). The child rows are needed by the protected union (`protected_runtime_record.py`, the `writer_runtimes` loop), so `read_writers` itself must not change | nothing. The root's row is the only one capture keeps. Its owner is `_codex_session(root)`, which `launch_coordinates(record)["no_history_run_id"]` already returns, the same reader the verifier half uses. The children stay in the retained result manifest and in the protected union. `_validate_groups` still refuses a child that is unbound, unreadable, unpaired or without a terminal event before the filter runs | The one-writer rule is from `5b4b2ab5` (2026-09-05, round evidence, single-thread records). Child writer rows are from `a804598a` (same day, "a child thread's bytes carry a writer row", for the protected union). Searched `tests/test_round_evidence.py`: 0 child manifests (`grep -c -e codex_child_manifest -e spawn_agent`). `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-24` priced the rule only for a killed writer | Take the bound children out of the count: when `runtime == "codex"` and more than one row is read, keep the row whose owner is `launch_coordinates(record)["no_history_run_id"]`. That is +3 lines in one file (`fix.patch`), plus one added test over 0, 3 and 2 children. **Inline fit: yes.** One file, 3 added and 0 removed lines, and a test file that only adds. It is not admissible during `close-round`, and one is running now |
| CR-02 | 2 | ⚠️ med. | `tools/wave_driver.py` `close`: the `context` step (`context_budget_rerecord.py apply`) and the `commit` step's empty-index branch, `"done: nothing is staged, the commit is already in the tree"`. Test home: `tests/test_wave_driver.py` `CloseSinglePassTests`, and the `STUB` line `git("add", "--", rerecorded)` | **A final wave whose cards move a context figure cannot close in one `close-round` run, and the step reports a commit that does not exist.** At `d54e459f` the real plain `apply` prints `context budget: apply OK; 1 files changed` and leaves ` M tests/fixtures/skill-behaviour/context-budget.json` with an empty index. Its bytes equal `fc4d3dad`'s committed fixture (`probe/context-step.txt`). The failed close (`close-round-1-run-1.json`) then read `failed_step: close:collect`, "writer 'orchestrator:integration-w1-d54e459fe999' workspace closeout is not clean". Recovery cost a revert, a two-pass `--advance-provenance`, a `--commit-index` commit and a second close-round with `--integration-path`/`--integration-repair`. The stub's `git add` is why `test_the_inventory_is_the_admitted_diff_the_gate_parser_reads` stayed green | nothing. Deleting the step instead was weighed and refused: the stale fixture would then surface only in the `--final` whole-tree gate (`tests.test_skill_behaviour`), about 30 minutes later, under the host lock | The step is `f0614804` (2026-09-07), and the commit step's "already in the tree" branch is `8e300525` (2026-09-10). Neither records why the re-record is left unstaged. The v102 guide (`## Execution plan`) measured the unstaged write and worked around it by hand | Stage what the re-record changed: the subset of its three outputs that `git diff --name-only` reports. Let the commit step land it through its existing `lifecycle_gate_dispatch.py --commit-index` call, with a generated message when no `--message-file` is given and the index holds only those outputs. Drop the stub's unconditional `git add`, so the suite reads the real tool's behaviour. Net change: `tools/wave_driver.py` +29/−2, plus the stub mode and one test (`fix.patch`). **Inline fit: no.** It is over 3 lines, and the test change edits an existing stub line. It takes the full route, or P1 (`--commit-index --targeted-gate`) as an operator-confirmed `landed` fix |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v104.md#CR-01` | exit status of the capture regression test over a 0-, 3- and 2-child Codex manifest | From the repository root run `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_a_delegating_codex_writer_is_one_terminal_writer_with_child_provenance > /dev/null 2>&1; echo $?` | `1` at `fc4d3dad`. The test does not exist there, and with only `fix.patch`'s test applied it fails on "native return must identify exactly one terminal writer" for 3 and 2 children (`test.log` Run 1). With `fix.patch`: `0` (Run 2) |
| `docs/audits/pragmatic-review-report-v104.md#CR-02` | exit status of the final-close regression test whose stub re-record writes unstaged | From the repository root run `python3 -m unittest tests.test_wave_driver.CloseSinglePassTests.test_a_final_close_commits_the_re_record_the_context_step_wrote > /dev/null 2>&1; echo $?` | `1` at `fc4d3dad`. The test does not exist there, and with only `fix.patch`'s tests applied it fails `'' != 'M CLAUDE.md'` (`test.log` Run 1). With `fix.patch`: `0` (Run 2) |

## Questions answered

1. **Point 5 is confirmed on records shaped as `codex_thread.child_rollouts` returns them** (`test.log`, `probe/point5-head.txt`, `probe/point5-fixed.txt`).
   - **At HEAD.** `read_writers` returns 1, 4 and 3 owners for 0, 3 and 2 children. The owners are the root `01a05555-6666-7777-8888-999999999999` plus `child-1`.., all `complete`. Capture admits the 0-child writer and refuses the other two.
   - **With `fix.patch`.** All three capture as the root owner with `terminal_state: complete`.
   - **Not measured here.** The consumer's first refusal was `DELEGATED_CHILDREN_UNREADABLE` from `codex_thread.py` `child_rollouts`, with no record on this host. Their own rebind read the children, which `child_rollouts` itself validates.
2. **Ask (1), the fix:** CR-01, as the operator stated it. The parent is the one terminal writer, and the children are its provenance in the retained manifest.
3. **Ask (2), a legal closure route: no change; the route exists.**
   - **Why the requested change is refused.** Recording `blocked` instead of `not checked` in the pre-admission form would contradict two contracts.
     - `impl-verify/SKILL.md`: "Ordinary `blocked` remains an IV-required downgrade; the pre-admission `not checked` row is the only non-closing abstention". The form also forbids `IV-nn`.
     - `review-lifecycle.md`: "A card with no recorded outcome, or only `not checked`, is work in flight and keeps the finding open".
     - A `landed` row could then drop planned work that was never measured.
   - **The routes that exist:**
     - After CR-01, re-run the close from the retained records.
     - For bytes on `main` whose record stays refused: an operator act, then `capture --unadmitted <act#row>`, before any verification of the round. `launch-verify`'s refusal names it in `MISSING_CARD_RECEIPT_ROUTES`.
     - After a pre-admission block: the same-guide repair that `recover_pre_admission_block` admits.
   - **The state no route reaches.** It needs a direct commit, then a hand-launched verifier, so after CR-01 it is reachable only by bypassing the route. Open question 2.
4. **Ask (3), `accepted_model`: yes, by design.**
   - **Measured.** `protected_runtime_record.py --preflight` on a bare `Agent(prompt)` call reads `{"missing_admission_coordinate":"accepted_model","schema":"pre-admission-blocked-v1","state":"blocked"}`. A call that carries explicit model and effort but no enumeration evidence reads `CLAUDE_MODEL_EVIDENCE_REQUIRED` (`test.log`).
   - **What the skill already says.** `impl-verify/SKILL.md` requires "explicit model and effort selectors". `CLAUDE.md` records that `agent()` inherits the session when they are omitted.
   - **What it does not say.** It never names `wave_driver.py launch-verify`. Adding that is an addition, so it is dropped below and asked as open question 1.
5. **Subject B: the step's design is to commit in the same close, and only the staging is missing.**
   - **The evidence.** `CLOSE_STEPS` orders `context` before `commit`. The commit step already commits past the admitted head, which `test_the_inventory_is_the_admitted_diff_the_gate_parser_reads` pins. The suite's stub stages the re-record.
   - **What the fix does.** With CR-02, collect reads a clean root, and the fixture commit lands above the integration head exactly like a final-wave commit.
   - **The maximum-moving case.** A wave that moves a family maximum still meets plain `apply`'s IV-02 refusal and fails loudly at `context`, before anything is written. The two-pass `--advance-provenance` route in `start-impl/SKILL.md` stays the answer there.
   - **When plain `apply` is final.** If no maximum moved, its bytes are final: measured equal to the verified two-pass result `fc4d3dad`.
6. **Consumer recovery.** See `recovery.md`. The cycle stays closed by `38d5df0`. One staged-gate check is owed on that machine.

## Open operator questions

1. **Should `impl-verify/SKILL.md` `## FRESH SESSION REQUIREMENT` name `wave_driver.py launch-verify`** and the `accepted_model` consequence of a bare launch?
   - **Cost.** About +130 B on a mandatory-path file, which moves the delivery family's context figures and owes one re-record commit.
   - **Constraint.** The pinned phrases of `test_impl_verify_requires_a_launched_verifier_with_explicit_selectors` must stay.
   - **Route.** This review cannot propose it. An `operator-brief` could.
2. **Should a route exist for "a `pre-admission-blocked-v1` verification already committed, with the cards' bytes on `main` below its round base"?**
   - **Recommendation: no.** After CR-01, that state needs a direct commit plus a hand-launched verifier, both of which bypass the route.
   - **What it would cost.** A route would need a new oracle transition (verify-dirty to verified, without a writer) or a widened `--unadmitted` range.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `CodexNativeRecordAdapter._writers_for_groups` emitting one row per bound child | one row per child, each with its own pair | the protected writer union admits each child at its own model/effort | `a804598a`; `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_codex_root_manifest_binds_two_children_as_three_distinct_writer_pairs` still passes with `fix.patch` (`test.log` Run 2) |
| the pre-admission `not checked` outcome | the finding stays open until a real verification | it is the only non-closing abstention, and a `blocked` row would owe an IV the form forbids | `impl-verify/SKILL.md` `## PRE-ADMISSION BLOCKED FORM`; `review-lifecycle.md` "Abandoned planning is not active planning" |
| `capture --unadmitted` range check against the round base | refuses bytes committed before the latest verification | it keeps a recovery from re-attributing bytes a verifier already judged | G-159 (16.12.0) |
| the `context` step itself | an `apply` of about 4 s per final close (`check` read 4.35 s wall at `d54e459f`) | deleting it moves the stale-fixture failure to the whole-tree gate | `probe/context-step.txt`; CR-02 |

## Additive recommendations found and dropped

- A `launch-verify` pointer in `impl-verify/SKILL.md`. This is an addition, asked as open question 1.
- A retained `delegated_children` list in the capture snapshot. This is an addition, because the result manifest the close retains already names the children.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `fc4d3dadbfd5cc48230a7197edefd49e5219a842`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v104.md`
