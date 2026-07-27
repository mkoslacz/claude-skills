# Scoped code review — review-lineage pipeline

- **Scope:** the lineage graph's admission surface (`lineage/`) and the pipeline
  skills that write to it (`impl-guide`, `start-impl`, `impl-verify`,
  `references/lineage-v4.md`). Deliberately narrow: this is the area the
  outstanding guide touches, not a full 24-area audit.
- **Reviewed head:** `repo_claude_skills`/`toolkit` @ `sha256:55c312bb14ebf150303b7efa38e303707ce1402a606ae39883a9e3fccbd891df`
- **Date:** 2026-07-27
- **Toolkit version:** 1.16.0
- **Reviewer:** Claude, scoped review commissioned by the `impl-guide` routing
  preflight (`references/lineage-v4.md` > *Partial start from what the invocation
  has*, last row: run a review scoped to the area that guide touches).

## Why this review exists

Two sets of demonstrated defects had no case on the graph and no route to one.

`PROC-1…15` were written into `artifact_v3_impl_report_20260727_r2` at ref
`sha256:0178023d…`. `ingest-findings` refuses them — `STALE_CODE_HEAD:artifact.ref_set`
— because that report's own ref set is no longer `current_refs`. `GUIDE-1…8` were
demonstrated by a planning run, and a `guide` cannot open a case at all
(`ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide`).

Both are correct refusals of the wrong shape: the observations are real and the
artifacts carrying them cannot admit them. A review can. Every finding below was
re-verified against the reviewed head named above — by executing the code where
the claim is behavioural, and by reading the current file where the claim is
about instructions. Nothing is carried forward on the strength of an earlier
report.

## Method

- Behavioural claims were executed: the `ingest-findings` refusal, the
  `heads_carried_into` traversal, the `--expect` flag, the exclusion matcher.
- Instruction claims were read at this head, after commit `d792d48` moved six
  of the files involved. Line numbers below are this head's.
- `PROC-5` is recorded as **half fixed** rather than repeated verbatim: its
  `DEFAULT_EXCLUSIONS` half landed, its skill-cleanup half did not. Nothing else
  changed state.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Design defect | critical | `lineage/ingress.py:323`; `lineage/model.py:1124` | `ingest-findings` admits a registered report's findings only while that report's own ref set still equals `current_refs`, so a mechanism whose stated purpose is that a registered report can open cases at any frontier works at exactly one frontier, and every pipeline step moves the head. Demonstrated: fifteen rows from `artifact_v3_impl_report_20260727_r2` refused `STALE_CODE_HEAD:artifact.ref_set` while `heads_carried_into` returns True for that same ref against the current head. The gate sits at two layers, the ingress check and `_apply_observation`, reached from `_apply_case_operations` at `model.py:841`. | Share the carry-forward rule the ledger already holds: admit when the artifact's ref set is carried into `current_refs`, keep refusing one that is not. `revert`, `rollback` and `override` already stop the walk. Relaxing is replay-safe, since every ledger that loads today still loads. |
| 2 | Contract gap | critical | `lineage/model.py` `CASE_OPENING_ARTIFACT_TYPES`; `impl-guide/SKILL.md` | A planning run observes real defects by executing the pipeline, but `impl-guide` emits only a `guide`, which cannot open cases, so nothing it discovers has any route onto the graph. `start-impl` has `implementation_report` and `impl-verify` has `verification_report`; `impl-guide` has nothing, which is why this review had to be commissioned to carry its output. | Either give the planning run an observing artifact type distinct from the plan, or state in the skill that its process findings must be reproduced verbatim by a named observing run, in the findings-table structure the ingress reads. |
| 3 | Process defect | medium | `start-impl/SKILL.md`; `impl-verify/SKILL.md`; `references/lineage-v4.md` | Carrying a finding forward is satisfiable by prose, while `ingest-findings` can only read a findings table with the four normalized columns. The v3 verification carried `PROC-1…15` in its `Next step` paragraph and not in its findings table; by the time anyone noticed, the ref gate had closed the window permanently. | State that carrying a finding forward means reproducing it as a row in the receiving artifact's findings table, and pin the column set in the contract beside the producer-key scheme. |
| 4 | Process defect | medium | `impl-guide/SKILL.md` step 6.2 | The guide filename rule composes badly on a chained source: planning off a verification report of a guide produced a 130-character name containing `impl-guide` twice and two full artifact IDs. | Name the guide from its artifact ID plus a short slug; the ID is the authority and the source is already stated in the Lineage block. |
| 5 | Contract gap | medium | `impl-guide/SKILL.md` NEXT STEP | The skill instructs the operator to invoke `/start-impl` with the guide's content digest, a value the guide cannot contain because it is the digest of its own bytes. It exists only in the `artifact_registered` event and nothing tells anyone to read it from there. | Say the digest comes from the registration event, and have the skill print it after registering. |
| 6 | Contract gap | medium | `start-impl/SKILL.md:852,869,876`; `references/lineage-v4.md` | `evidence_digest`, `hypothesis_digest` and `root_cause_digest` are required immutable fields whose digested bytes are defined nowhere; the contract describes how they are compared but never what they cover. Two consecutive sessions invented two different conventions, so the digests the anti-loop guard compares are not comparable across them. | Define the digest input in the contract, ideally as a named artifact type so it is verifiable rather than asserted. |
| 7 | Process defect | low | `impl-guide/SKILL.md` step 6 | The skill finalizes and registers the guide with no step that collects what the planning run itself discovered, so a defect found during step 1 can reach the operator only in chat, while the artifact is immutable the moment it is bound. | Add a collect-process-findings step before finalization. |
| 8 | Naming inconsistency | low | `lineage/cli.py` | The CAS precondition flag is `--expect` on `append`, `register-artifact` and `record-integration`, while every contract sentence, request field and error string calls it `expected_graph_heads`. | Accept `--expected-heads` as an alias, or rename and retain the old spelling. |
| 9 | Process defect | critical | `start-impl/SKILL.md:62,550` | The skill names a single `attempt_id` throughout and its report template carries one `{attempt_id}` and one base/expected/result triple, but `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares hypothesis and root-cause digests across attempts sharing any case. One attempt over several cards therefore lets one failing card burn the hypothesis for every card that worked and blocks their retry. | State the unit of an attempt as one coherent repair strategy, loop the preflight and append over it, and make the report's Lineage block a list. |
| 10 | Contract contradiction | critical | `impl-guide/SKILL.md:219`; `start-impl/SKILL.md` | `impl-guide` emits a hypothesis ID and digest per card, pinned in the guide's immutable bytes, while `start-impl` opens attempts per repair strategy. The units do not match, so a guide's per-card hypothesis digests go unused and the executing run writes its own. | Pick one unit and make both skills use it. |
| 11 | Contract contradiction | critical | `start-impl/SKILL.md`; `lineage/model.py` `allowed_transitions` | Exclusive per-workstream file ownership, mandatory round-level integration, and an empty `allowed_transitions` for `implemented` combine so that once an attempt is integrated its leftover cross-file DoD can never be recorded against it. The skill names no deferral attempt, so a run that hits this must invent one. | Name the deferral attempt as a normal round shape, or stop integrating an attempt until every DoD item it raised is applied. |
| 12 | Process defect | critical | `start-impl/SKILL.md:478,490` | The integration snapshot is taken inside the per-round merge protocol while `Update CLAUDE.md (mandatory)`, the version bump and `CHANGELOG.md` all come afterwards in `AFTER ALL CARDS`, and all three are inside the audited tree. Followed literally, the run leaves a recorded head describing a tree that no longer exists and the next skill opens on `STALE_CODE_HEAD`. | State that the last snapshot of a run must follow every in-scope file write, and list which files those are. |
| 13 | Process defect | medium | `start-impl/SKILL.md` | Worktree isolation materializes full repository copies under `.claude/worktrees/agent-*`. The `DEFAULT_EXCLUSIONS` half of this is now fixed, so the snapshot no longer ingests them, but the skill still never instructs removing the worktrees after a round, so they accumulate. Recorded as half fixed rather than as the original defect. | Have the skill remove worktrees after each round. |
| 14 | Process defect | medium | `start-impl/SKILL.md:40` | The merge protocol assumes `git cherry-pick` runs, but it refuses outright when the working tree is dirty on the paths a pick touches, and `BEFORE YOU START` states no committed-tree precondition. The offered file-copy fallback has no three-way merge and silently overwrites. | Put the precondition in `BEFORE YOU START` and mark the file-copy fallback lossy-by-construction. |
| 15 | Process defect | medium | `start-impl/SKILL.md:142` | Agent worktrees can be created from a commit older than current `main` and nothing checks it. The only `git merge-base` use in the skill is the stale-tag sweep; the recovery priority addresses a missing commit and never a wrong-base one, so an unchecking agent produces a commit that cherry-picks cleanly onto contradictory code. | State the expected base commit in every agent prompt and run `git merge-base --is-ancestor` before each cherry-pick. |
| 16 | Stale instruction | medium | `start-impl/SKILL.md:146` | Step 8 of `BEFORE YOU START` instructs reading the content-addressed event files under `.review-lineage/v4/events` to collect prior attempt history, which is exactly what the read-only `project-cases` command returns. The substitution was already made in `impl-verify` and `goal-loop.md`; this site was missed. | Replace the hand-parsing instruction with `project-cases --root . --case-id {case_id}`. |
| 17 | Contract gap | medium | `start-impl/SKILL.md`; `references/lineage-v4.md` | `_apply_integration` requires an integration's `case_ids` to equal exactly the union of the attached attempts' case scopes, and neither the skill nor the contract states it anywhere. A run that authors its receipt before computing the union writes a claim its own event contradicts, permanently. | State the rule in the integration step and order it: compute the union first, then write the receipt. |
| 18 | Process defect | medium | `start-impl/SKILL.md:548-556` | The implementation report template's Lineage block holds one attempt, one base/expected/result ref triple and one integration proof, so a multi-round run with several attempts, heads and integrations has no expressible structure and must improvise one. | Make the block repeatable per attempt and per integration, and give the movement record a named slot. |
| 19 | Process defect | low | `start-impl/SKILL.md` | Agent prompts inherit an instruction to confirm the lineage `lint` returns `complete`, but inside a worktree the ledger is absent or a stale copy, so agents report `complete` against a ledger unrelated to the one in the main checkout. | Tell agents the ledger is not theirs; `lint` is an orchestrator check. |
| 20 | Process defect | low | `start-impl/SKILL.md`; `references/quality-feedback-loop.md` | The quality feedback loop step mandates a coverage run, a latency target and profiling, and nothing detects the available tier once, so an orchestrator on a repository with no quality tooling must hand-write a do-not-invent-one paragraph into every agent prompt. | Detect the tier once in `BEFORE YOU START`, state it, and carry it into the agent prompt template. |
| 21 | Process defect | low | `start-impl/SKILL.md:95` | `attempt_started` requires `expected_head_set` to equal `current_refs` and round integration advances `current_refs`, so a later round's attempts must be opened after the previous round's integration. `attempt_started` appears only in the preflight; the round procedure never says when attempts come into existence. | Put the attempt open, progress and integrate cycle into the round procedure explicitly. |
| 22 | Process defect | low | `start-impl/SKILL.md` | The implementation report is registered from finalized bytes and is immutable the moment it is bound, so any process observation arriving afterwards requires a superseding artifact, and the skill's ordering gives no cue to gather those observations first. | Add a collect-process-findings step before finalization, listing what to capture. |

## What this review did not cover

The 24-area checklist, everything outside `lineage/` and the four pipeline
skills, and every part of the toolkit no pipeline run has exercised. Debt in
those areas has no case from this review and needs a full audit.

## Suggested CLAUDE.md Updates

### Known Issues Updates

**ADD** all 22 findings above as cases, replacing the report-local `PROC-` and
`GUIDE-` keys with the case IDs this review's ingest returns.
**RECLASSIFY:** the `append_event` boundary bullet under *Not graph cases* is
already `case_8b8803ac6f63ef2cfee25bde` and should move up.
**AMEND:** the worktree-snapshot bullet — its `DEFAULT_EXCLUSIONS` half is fixed
and its skill-cleanup half is finding 13.
