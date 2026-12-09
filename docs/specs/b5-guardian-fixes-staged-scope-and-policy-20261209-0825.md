# Specification — Package B-5: staged-gate guide-reader restoration, modification-reader fix, Guardian R1/R2/R4 repairs, and Guardian triage policy

**Toolkit version:** 16.12.79 (branched from Package B-4 `1f28aa78`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-b5`, branch `claude/b5-guardian-fixes-staged-scope-and-policy-20261209` (`tools/`, `references/`, `toolkit-repair/`, `tests/`)
**Input:** Operator request (2026-12-09) after independent review of Package B-4, the `ab-test-diagnosis` (`feat/call-transcripts`) cycle, and Guardian's held `v168`/`v169`/`T1`/`T2` work: consolidate every recommended Guardian repair (`R1`/`v168 CR-01`, `R2`/`v168 CR-02`, `R4`/`v169 CR-01`), the B-3 staged-gate regression hotfix (`T1`) and modification-reader false-positive fix (`T2`), and the Guardian non-blocking `low` triage policy into one unified `operator-findings` package on top of Package B-4 and deliver it via an autonomous Claude `/review-cycle`.
**Status:** agreed — promoted to `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md`

## Asked for

1. **Fix B-3 staged-scope regression (`T1`) and guide modification-reader parenthetical-citation false positive (`T2`):**
   - In `tests/test_runtime_execution_contract.py`, restore all six guide-content reader tests that B-3 (`73c4269b`) moved to `WHOLE_TREE_SCOPE` back to `CORPUS_SWEEP_SCOPE` so staged guides are validated before commit (while keeping all synthetic/self-audit tests in `WHOLE_TREE_SCOPE`):
     1. `RuntimeExecutionContractTests.test_the_newest_guide_satisfies_the_header_contract`
     2. `RuntimeExecutionContractTests.test_the_newest_guide_declares_no_inverted_wave_dependency`
     3. `RuntimeExecutionContractTests.test_the_newest_guides_readings_name_an_owned_path`
     4. `ExecutionPlanTierTests.test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template`
     5. `RequiredRemovalPathTests.test_the_newest_guide_satisfies_both_removal_readers`
     6. `RequiredModificationPathTests.test_the_newest_guide_satisfies_the_modification_reader`
   - In `tests/gate_scope.py`, state beside the `WHOLE_TREE_SCOPE` definition that moving a test out of staged scope requires checking it over a **defective** subject of its role, not only skip behaviour on clean subjects (B-3 Entry 4).
   - In `tests/test_runtime_execution_contract.py` (`MODIFICATION_TARGET` / `card_required_modification_path_defects`), stop treating a parenthetical `path:line` citation after a verb (e.g. ``through the read `round_close.integrate` already makes (`git_changed_paths(root)`, `tools/round_close.py:653`)``) as a required modification target, while keeping genuine modification instructions (`Update \`tools/round_close.py\``) refused; add positive and negative regression tests.
   - **Acceptance:** All six guide-content tests declare `CORPUS_SWEEP_SCOPE`; `card_required_modification_path_defects` returns `[]` on the parenthetical citation case and non-empty on an unscoped real update; `test_runtime_execution_contract` and `test_gate_reader_scope_contract` pass.

2. **Fix protected-role `preflight` skipping hidden/missing admission (`v169 CR-01` / `R4`):**
   - In `tools/report_preflight.py`, add `require_admission: bool = False` to `draft_errors`, and change the admission guard (`if ADMISSION_HEADING in headings:`) to `if ADMISSION_HEADING in headings or (require_admission and role in {"verification", "outcome"} and not pre_admission):` so a hidden or missing `## Protected independent admission` section is refused with `expected exactly one reader-visible '## Protected independent admission' section, found 0`.
   - In `tools/round_close.py`, pass `require_admission=True` from the `preflight` subcommand (leaving `round_close.py draft` / `render_draft` unchanged so Antigravity draft assembly continues to work).
   - Add script-mode CLI tests in `tests/test_report_preflight.py` covering hidden and missing admission sections for both `verification` and `outcome`, plus admitted, Antigravity `{}` draft, and pre-admission-blocked controls; update the two existing exact-list unadmitted-verification fixture assertions (`tests/test_report_preflight.py`, `tests/test_round_close.py`).
   - **Acceptance:** `round_close.py preflight` returns `mechanically_valid: false` with the `reader-visible` admission error for both `verification` and `outcome` drafts whose admission section is hidden by an indented fence; `test_report_preflight`, `test_round_close`, and `test_agy_delivery_e2e` pass.

3. **Fix `report-kit` pre-filled unverified defaults (`v168 CR-01` / `R1`, porting Guardian's `09307d6b`):**
   - In `tools/report_kit.py` (`_facts_template`), replace the three unverified hard-coded literals (`Previous verification-chain head` `` `none` ``, `sources[1]` `"none"`, and `Card results` `implemented`) with explicit `<...>` placeholders so the signer must supply real values from attempt evidence and `round_close.py draft` refuses unfilled placeholders; port and verify the updated `tests/test_report_kit.py` tests from `09307d6b`.
   - **Acceptance:** `report_kit._facts_template` produces none of the three hard-coded values (`False False False`), and `test_report_kit` passes.

4. **Fix `close-round` up-front integration-input validation (`v168 CR-02` / `R2`, porting Guardian's `7d4d8b57` onto B-4):**
   - In `tools/wave_driver.py`, extract `launch_verify`'s integration-pair validation into one shared up-front helper called by `launch_verify`, `close`, and `close_round` BEFORE any side effect (`git add` / commit), refusing unpaired `--integration-path` / `--integration-repair` or uncommitted declared integration paths lacking `--message-file` in the caller's own voice and naming the complete `close-round` route (`--integration-path P --integration-repair 'P=<reason>' --message-file <msg>`). Port/adapt the tests from `7d4d8b57` (`tests/test_wave_driver_2.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`, preserving B-4's `verify.workflow.js` / `outcome.workflow.js` changes and `test_refusal_route_census`).
   - **Acceptance:** `CloseRoundTests.close_round("--final", "--integration-path", "CLAUDE.md")` on an uncommitted edit refuses up front with zero staged changes and names both `--integration-repair` and `--message-file`; `test_wave_driver`, `test_wave_driver_2`, `test_with_run_chain_e2e`, `test_consumer_chain_e2e`, and `test_refusal_route_census` pass.

5. **Guardian triage policy: queue non-blocking `low` friction as `backlog-intake` instead of launching an autonomous overnight `toolkit-repair` cycle:**
   - In `references/guardian-mode.md` (`### 8. Reports and the fix route`) and `toolkit-repair/SKILL.md`: explicitly distinguish blocking defects and hard-invariant violations (consumer blocked, crash, refusal blocking a lawful step, violation of one of the five hard invariants in `tools/refusal_route.py`, or a staged-gate regression) from non-blocking `low` friction where the consumer already has a working workaround.
   - For non-blocking `low` friction, require the guardian to record a `backlog-intake` entry, reply to the reporter with the intake reference, and stop without starting an autonomous `toolkit-repair` delivery cycle; autonomous overnight delivery cycles start only for blocking defects, hard-invariant violations, or explicit operator direction.
   - Add contract tests pinning `backlog-intake` in both files while preserving all existing guardian/toolkit-repair tests and keeping every `SKILL.md <= 48,000 B` with zero headroom warnings.
   - **Acceptance:** Both `references/guardian-mode.md` and `toolkit-repair/SKILL.md` carry `backlog-intake` and the non-blocking triage rule, verified by contract tests and `skill_payload_budget.py`.

6. **Release, budget, and scope boundaries:**
   - Stay strictly on branch `claude/b5-guardian-fixes-staged-scope-and-policy-20261209` in `/Users/botmateusz/workspaces/claude/claude-skills-b5` (branched from Package B-4 `1f28aa78`): no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no `git push`.
   - Do not modify `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet`, `/Users/botmateusz/workspaces/claude/ab-test-diagnosis*`, Guardian's parked worktrees under `.plumbrule/tmp.noindex/worktrees/`, `P2` (`measurement_repair` / `supplement`), or Claude Code routing (`tools/claude_models.py`, Claude table of `references/runtime-execution.md`).
   - Do not raise `ORCHESTRATION_CODE_CAP_BYTES` (`4,324,000 B`, ~53.7 KB headroom after B-4) or `TARGET_BYTES` (`48,000 B`). Keep every `SKILL.md <= 48,000 B` with zero `skill_payload_budget.py` headroom warnings and zero deleted tests.

## Proposed (not asked for)

None — every item and boundary matches the operator's 2026-12-09 instruction.

## Open questions

None — all scope, base-branch (`1f28aa78` on top of B-4), porting references (`09307d6b`, `7d4d8b57`, `c341ef19`), and autonomous execution rules are finalized.

## Out of scope

- **Merging Guardian's held `v168`/`v169` lifecycle reports directly into this branch's `docs/audits/`:** we port the proven code fixes cleanly through this one B-5 `operator-findings` source so the branch carries one clean, conflict-free lifecycle chain on top of B-4 without colliding with `v168`'s defective committed guide.
- **Release acts:** merging B-4 + B-5 into `main`, bumping `version.txt`, updating `CHANGELOG.md`, running `./install.sh`, and pushing remain operator acts after B-5 reaches `cycle_complete`.
