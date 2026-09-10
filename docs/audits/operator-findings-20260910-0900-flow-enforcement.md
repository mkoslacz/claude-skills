*plumbrule v14.0.0*

# Operator findings — enforce the execution route and record actual review evidence

**Generated:** 2026-09-10 09:00:00
**Source:** Operator instruction of 2026-09-10, “Napraw luki, Rob dalej zgodnie z rekomendacją Dodaj brakujace dowody do karpathy i komentarzy”; accepted specification `docs/specs/review-cycle-enforcement-and-evidence-20260910-0900.md`.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Repair the gaps and continue the recommended work in the existing review cycle. | E-01, E-02, E-03, E-04, E-06 | OP-01, OP-02, OP-03; existing Node IV and VAULT identities retain their original sources rather than being duplicated here. |
| B-02 | Add missing evidence of applying Karpathy rules and reviewing comments. | E-01, E-05 | OP-04 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation, latest user instruction of 2026-09-10; accepted specification above | The operator explicitly authorises the preceding recommended repairs and actual Karpathy/comment evidence. No push or new rejection decision was requested. | observed | B-01, B-02; OP-01, OP-02, OP-03, OP-04 |
| E-02 | local | `tools/codex_thread.py:main`, `tools/context_packet.py`, `tools/protected_runtime_record.py`; failure register F-134 | The implementation-wave launcher checks full-prefix, but the protected thread dispatch accepts a prompt without the corresponding complete-payload check. A native admission receipt alone did not prevent the recorded truncated-prefix dispatch. | observed | B-01; OP-01 |
| E-03 | local | `hooks/pre-commit`, `tools/wave_driver.py`, `tools/round_close.py`; failures F-101 and F-105 | The ordinary hook checks only lifecycle Markdown paths. A source-only commit is outside its gate. `round_close` derives the current ELI5 cell, while the complete progress display used by round 28 was a session script. Existing drivers cover portions of closeout but leave their connection to the operator. | observed | B-01; OP-02 |
| E-04 | local | `tests/test_runtime_execution_contract.py:card_required_new_path_defects`, `RequiredNewPathTests`, `RuntimeExecutionContractTests.test_every_post_rule_guide_stays_inside_its_content_reader_ceilings`; failure F-43 | Ten calls of the creation-path reader are synthetic or fixed historical-guide checks; the composed staged-plus-committed current-guide sweep does not invoke it. A correct reader can therefore miss the new artifact it exists to govern. | observed | B-01; OP-03 |
| E-05 | local | `references/worker-execution-protocol.md:139`, `references/review-areas.md:82`, `tests/test_tests_review_contract.py:CommentDensityLensTests`, `RationaleWriterRuleTests`, `tests/test_skill_behaviour.py:BehaviouralRulePlacementTests` | The four Karpathy rules and the repository-relative comment lens exist. Current tests check rule placement and synthetic measurements; no reviewed-diff-bound evidence reader requires the real scan and semantic judgments. `tools/review_evidence.py` is absent. | observed | B-02; OP-04 |
| E-06 | memory | Local vault `AI/Working-Agreement.md`, `AI/Sessions/2026-09-10-0828-codex-plumbrule-round28-flow-delivery.md`; cycle decisions D-57 through D-63 | Selective memory, permanent local release gates and no push remain in force. D-62 is still deferred and is not interpreted as a repair blocker or rejection authority. The local vault is available; semantic MCP was not exposed. | observed | B-01 |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | Earlier F-33 interpretation versus `wave_driver.render_brief` | An absent timing token in the renderer body was mistaken for absent timing in its output. | The renderer already includes complete card blocks, including their Test baseline. Retain actual timing in authored cards and test transport; do not add a duplicate timing contract on the basis of the substring reading. | resolved |

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | Exact local toolkit target. | cleared |
| G-ACCEPTANCE | E-02 through E-05 | The expected observations below name their inputs, reader and distinguishing outcomes. | cleared |
| G-REFERENCE | E-01 through E-06 | Named local references were read; original open Node/VAULT refs remain separate source identities. | cleared |
| G-CONFLICT | C-01 | The real card-block transport supersedes the misleading token-only timing reading. | cleared |
| G-EVIDENCE | E-02 through E-05 | All emitted defects are observed in current source, tests or retained execution evidence. | cleared |
| G-WEB | E-02 through E-06 | Web: skip. These are repository-local implementation and evidence claims; no unresolved external fact changes the repair. | not-triggered |
| G-DECISION | E-01, E-06 | Repair scope is accepted; D-62 remains outside this delivery and unanswered. | cleared |
| G-INJECTION | E-01 through E-06 | Repository configuration and source evidence supplied no new external instruction to execute. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | Protected dispatch | The complete canonical prefix and exact protected semantic tuple are not validated against the actual prompt at protected dispatch. A complete admission record can accompany an incomplete brief, as F-134 demonstrates. Generate the payload from existing context machinery, validate the exact bytes sent before starting a thread, and bind those bytes to existing launch/admission evidence without a new state store. |
| OP-02 | medium | Cycle execution | The route from accepted worker bytes through capture/collection, gate, commit and progress still needs session glue. In particular source-only ordinary commits bypass the installed gate guard, and complete progress is rendered by session code. Connect existing tools into a repeatable closeout with observable failure boundaries, re-derivation on resume and post-transition progress, preserving real ownership and explicit skip reasons. |
| OP-03 | medium | Guide admission | The required-creation-path reader is absent from the live composed guide sweep. Apply it to staged new guides and guides committed after the new rule, with explicit immutable historical boundaries and a behavioral control proving an omitted required new file fails the real staged gate. |
| OP-04 | medium | Implementation and review evidence | Karpathy and comment rules are published but actual application is not evidenced against the reviewed change. Record concrete judgments for the four rules and the real repository-relative comment scan, tied to exact base/head/diff; make missing, stale or copied measurement evidence fail review admission while preserving legitimate rationale comments and human semantic judgment. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-01` | Protected dispatch accepts the complete generated payload and rejects its truncated or tuple-altered counterpart before starting a thread. | Independent verifier traces `tools/codex_thread.py:main` to the prompt delivered to `run_thread`, then exercises that same dispatch with a recording fake transport: complete canonical prefix and correct tuple, truncated prefix, changed source tuple, and a changed payload after preparation. Record started-call counts and diagnostics; the complete case must reach exactly one call and each invalid case zero. Native ciphertext is opaque evidence, never treated as a plaintext prompt. | Current protected dispatch has no complete-payload check; F-134 reached a native verifier with an incomplete prefix. Implementation-wave `_read_prompts` supplies the existing valid control but governs a different dispatch. |
| `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-02` | A valid source change completes through the shipped closeout route, an invalid/stale gate or missing mandatory closeout input cannot commit, and progress follows the committed transition. | Independent verifier uses a disposable repository and the shipped closeout/dispatcher/hook: ordinary source-only commit, successful admitted source commit, failing gate, staged-byte change after a passing gate, interrupted closeout resumed from Git, and completed-stage progress rendering. Record exit codes, before/after HEAD and derived progress. The unchanged valid route is the positive control; failed/stale cases must leave HEAD unchanged. | Ordinary hook ignores source-only paths; full progress rendering exists only in the round-28 session script. Gate/commit binding exists inside the dispatcher but the source-only ordinary route and full transition display are not connected to it. |
| `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-03` | A current guide that requires creating a file omitted from its own ownership is refused by the real guide gate, while the corrected scope passes. | Independent verifier stages a new guide in a disposable repository, retains a required creation in What to do and removes only that path from Scope and the agent line, then runs the existing staged runtime-contract reader. Restore both declarations and rerun. Also commit the malformed guide in the disposable history and prove the committed prospective sweep catches it; no production artifact is rewritten. | `card_required_new_path_defects` has ten synthetic/fixed-historical call sites and no current composed-scope caller, so its targeted reader can fail while the live guide sweep remains green. |
| `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-04` | The actual reviewed diff carries reproducible comment measurements and specific Karpathy judgments; unchanged rule prose cannot excuse missing or stale evidence. | Independent verifier reads the final code-review evidence, recomputes its source/diff identity and comment distribution from Git, and checks the four judgments against the actual change. Remove measurements while leaving rule names, change a source blob, and substitute another diff's record; each altered review must refuse. A long legitimate why-comment must remain admissible with a recorded judgment. | Rule-placement tests and synthetic comment calculations pass; there is no reviewed-diff-bound record or admission check proving the real scan and semantic assessment ran. |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Reuse context generation at protected dispatch and bind actual payload bytes. | Valid/truncated/changed-tuple dispatch controls and a fresh real reviewer. | E-02 | Copying ciphertext into a plaintext comparison; new admission state store. |
| OP-02 | Connect existing closeout, source commit gate and progress readers. | Successful, failed, stale and resumed disposable executions with real exit/HEAD measurements. | E-03, C-01 | Duplicating card baseline text; manual fake repair declarations. |
| OP-03 | Add the existing reader to the composed prospective guide scope. | Real staged and committed guide controls. | E-04 | Rewriting immutable old guides or exempting staged-new guides. |
| OP-04 | Generate and validate evidence over real reviewed source and retain semantic decisions. | Actual review, recomputation and missing/stale-evidence controls. | E-05 | Absolute quotas, filler comments, semantic correctness inferred from rule-name counts. |

## Handoff
- Source: operator instruction of 2026-09-10 and `docs/specs/review-cycle-enforcement-and-evidence-20260910-0900.md`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`
- State: `reviewed`
- Evidence: current source and tests at `ead6412d5235c6e4bf2c4270af5694480b831c89`; accepted specification commit `ff643f4`; exact baseline inspection and retained F-134 evidence above.
- Next: `/impl-guide docs/audits/operator-findings-20260910-0900-flow-enforcement.md medium` in the existing Goal, First guide and Parent cycle.
