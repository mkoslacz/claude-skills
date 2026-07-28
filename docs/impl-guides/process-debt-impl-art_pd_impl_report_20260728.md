# Implementation Report — the 2026-07-28 process-debt round

## Semantic retrieval
- **Semantic summary:** Implemented all 20 cards of four guides in three rounds of 14 worktree agents, closing the process debt both 2026-07-28 implementation rounds and both verifications had observed but nobody had planned; two cards shipped against a premise their own card got wrong, one shipped its card's explicitly rejected route after the suite refused the preferred one, and the run's own execution produced more findings than the cards did.
- **Delivery state:** implemented. Twenty cases are `implemented` / `unverified` on the graph; none is verified, merged upstream or deployed.
- **Provenance:** guides `artifact_v5_process_plan_20260728`, `artifact_pc_process_plan_20260728`, `artifact_v5_verify_plan_20260728`, `artifact_pc_verify_plan_20260728`; changes in commits `b0d1309..17eb61a` on `main`; verification by `python3 -m unittest discover -s tests -t .` (590 OK), `ruff` clean, `mypy` clean, branch coverage 77.5% against `fail_under=73`, `./install.sh` OK, and `lint --root .` complete with 65 of 65 registered documents byte-verified.
- **Live/deployment boundary:** committed to local `main`, not pushed, not merged to any upstream, not deployed.
- **Retrieval terms:** cross-guide round scheduling; agent liveness misjudged; two-commit refactor halved by a single-commit pick; card premise false at base; silent request-default inventory; snapshot exclusion set recorded; artifact byte-integrity in lint

## Summary
- **Source guides:** `docs/impl-guides/v5-process-debt-artifact_v5_process_plan_20260728.md`, `docs/impl-guides/pc-process-debt-artifact_pc_process_plan_20260728.md`, `docs/impl-guides/v5-verify-findings-artifact_v5_verify_plan_20260728.md`, `docs/impl-guides/pc-verify-findings-artifact_pc_verify_plan_20260728.md`
- **Source reports:** the two implementation reports and the two verification reports of 2026-07-28
- **Toolkit version:** 1.24.0
- **Baseline tests:** 445
- **Final tests:** 590 (+145 new)
- **Branch coverage (changed files):** 77.5% total, up from 76.7%; `lineage/cli.py` 92.0%, `lineage/linter.py` 95.7%, `lineage/snapshot.py` 83.7%, `lineage/projection.py` 87.3%
- **Mutation score:** N/A — this project is quality tier 2 and has no mutation tooling. **63 hand-run mutation probes** were performed instead; every one was restored and re-verified.
- **Total cards:** 20 | ✅ 20 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. The four guides' own workstream grouping held; the run's re-planning was of *scheduling*, not of card grouping.

## Execution shape — and why it is not four sequential runs

Every guide says to run the four rounds sequentially, which reads as four
separate `/start-impl` invocations. `_apply_integration` in
`lineage/projection_handlers.py` binds attempts by `attempt_ids` and **never
checks that they share a guide**, so one integration can bind attempts from four
guides. The constraint the guides were really expressing is that no two
*concurrently running* agents may share a file.

A conflict graph over all 14 workstreams' file ownership colours in three rounds:

| Round | Workstreams | Cards | Base | Result head |
|---|---|---|---|---|
| 1 | v5p-A, v5p-B, v5p-C, v5p-D, v5p-E, v5v-A, v5v-B | 13 | `b0d1309` | `sha256:94b249cf…` |
| 2 | pcp-A, pcp-B, pcp-C, pcp-D, pcp-E | 5 | `bc0d7cf` | `sha256:1ea82fe4…` |
| 3 | v5p-F, pcv-A | 2 | `d693049` | `sha256:b68e01fb…` |

Every stated ordering dependency is preserved: the cache redirection lands before
the type-check scope caveat on the same paragraph, the whitelist mechanism lands
before the inventory that reuses it, and Workstream F follows the workstream that
frees `references/lineage-v4.md`.

## Results

| IMPL | Guide | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|-------|--------|------------|-----------|---------------|-----------|-------|
| 1 | v5-process | Persist the snapshot manifest beside its run | ✅ | A ref set is a digest and nothing else; the manifest that says what it covered was never required to survive | inline | `references/lineage-v4.md` | 11 | Bound flows derived, not enumerated |
| 2 | v5-process | Record the exclusion set as a project convention | ✅ | The set was a per-skill decision with no recorded referent | shared mechanism | `lineage/snapshot.py`, `.review-lineage/snapshot-exclusions.json` (new) | 15 | Deviated from the card's repository-event route — see Deviations |
| 3 | v5-process | Keep machine-local agent state out of the audited tree | ✅ | `.claude/settings.local.json` is harness-written and inside the tree | inline | `.review-lineage/snapshot-exclusions.json` | 5 | Tree went from 242 to 157 entries |
| 4 | v5-process | Publish the gate commands with their cache redirection | ✅ | Redirection was applied to CI only | inline+warning | `CLAUDE.md`, `references/quality-feedback-loop.md` | 0 | Found a second bare-command site the card never named |
| 5 | v5-process | Mark DoD items only the orchestrator can run | ✅ | Neither skill had a vocabulary for "reads state the worktree lacks" | shared mechanism | `impl-guide/SKILL.md`, `start-impl/SKILL.md` | 15 | Marker written by one skill, read by the other, pinned both ways |
| 6 | v5-process | Ownership rule for a breaking API removal | ✅ | "Report, do not edit" assumes the reporting workstream can stay green | inline | `start-impl/SKILL.md` | 10 | Used for real by IMPL-2 in the same round |
| 7 | v5-process | Record the stale-base rate as a characteristic | ✅ | None live — the text already held | guard only | `tests/test_lineage_v4_routing_contract.py` | 3 | **No production change required**; guard is shape-based so a fourth rate is welcome |
| 8 | v5-process | Capture full baseline output | ✅ | "Record the count" is a summary line and names no test | inline+warning | `start-impl/SKILL.md` | 7 | Bound is retention, not bytes; found a second site (`### Final check`) |
| 9 | v5-process | Temp-then-rename the `.fig` export | ✅ | The card that fixed the frame dump named one site and there were two | inline | `design-prototype/tools/generate-fig.js` | 0 | Regression contrast against pre-fix code |
| 10 | v5-process | Carry the ingress `recorded_at` escape | ✅ | Repaired as a by-product of another card; no attempt covered it | guard only | `tests/test_lineage_v4_hardening.py` | 3 | **No production change required**; the thin spot was coverage, not code |
| 11 | v5-process | Carry the defect-encoding fixture | ✅ | Same — rewritten incidentally, no attempt | guard only | (verified only) | 0 | **No production change required**; ~70 `document_ref` constructions scanned |
| 12 | v5-process | Give `project-cases` the subject text | ✅ | The contract's enumeration omits `title`; the code always returned it | inline | `lineage/projection.py`, `references/lineage-v4.md` | 12 | Card premise false at base — see Deviations |
| 1 | pc-process | Extend the request-key whitelist to `run_ingest_review` | ✅ | The earlier fix had no shape a second caller could adopt | shared mechanism | `lineage/cli.py` | 10 | Two commits; generalization asserted by test |
| 2 | pc-process | Make `lint` detect a mutated registered artifact | ✅ | Every byte check took the local file as an invocation input; nothing joined the graph's digest to the graph's path | inline | `lineage/linter.py` | 8 | 1.8 ms over 63 artifacts, 0.09% of a graph load |
| 3 | pc-process | Bind an attempt across a carried-forward head | ✅ | One predicate serving two independent rules | contract | `references/lineage-v4.md`, `lineage/projection_handlers.py` (comment only) | 9 | **Shipped the card's rejected route** — see Deviations |
| 4 | pc-process | Put the undocumented capabilities in their descriptions | ✅ | A capability reached the body and never the frontmatter | inline | `impl-verify/SKILL.md` | 7 | Half the card's premise false at base — see Deviations |
| 5 | pc-process | Publish the type-check command with its scope caveat | ✅ | A positional path overrides the configured file set | inline | `CLAUDE.md`, `references/quality-feedback-loop.md` | 0 | `ruff` unaffected, `coverage` affected in the opposite direction |
| 1 | v5-verify | Account for the fifth function over the threshold | ✅ | The length rule was bound to the four functions measured at the time | shared mechanism | `lineage/ingress.py`, `lineage/cli.py`, `tests/test_lineage_v4_function_length.py` (new) | 6 | Two commits; check derives its expected set by AST |
| 2 | v5-verify | State the byte-budget carve-out by criterion | ✅ | The exception inlined the measurement that justified it | inline | `references/skill-byte-budget.md` | 0 | Its own replacement figure went stale inside this round |
| 1 | pc-verify | Finish the silent-default inventory and guard it | ✅ | The inventory bullet was the part that would have found the siblings, and the part that got skipped | shared mechanism (reused) | `lineage/cli.py`, `tests/test_lineage_v4_validation.py` | 24 | Two of three sites exploitable; absence test keyed on `(function, key)` |

Fix level: inline (1 occ.) | inline+warning (2 occ.) | shared mechanism (3+ occ.) | guard only (defect already absent; attempt carries and guards it) | contract (the fix is a stated rule, not code)

## Architectural changes

**A recorded per-project snapshot exclusion set** (`.review-lineage/snapshot-exclusions.json`).
Three additive layers — `DEFAULT_EXCLUSIONS` ∪ recorded ∪ what the call adds —
none able to narrow another. `verify_snapshot` deliberately ignores the recorded
layer, which is what makes recording an entry incapable of reaching backwards
into a ref set already on the graph. Each entry carries a reason and the reader
refuses one without. Measured motivation: the same tree at the same instant
digests to `sha256:0df4e773…` under the defaults and `sha256:13b011ec…` with the
two `docs/` directories excluded, and a `stale` result could not distinguish
"the code moved" from "the lens moved".

**`lint` as a byte-integrity check.** `check_registered_documents` walks every
registered artifact, resolves `document_ref` through the canonical parser, and
compares against the bound digest, reporting `ARTIFACT_BYTES_MUTATED` as a
warning and carrying a `document_integrity` census on every result. An absent or
archived document is `unavailable` and warns about nothing — a ledger only grows,
so warning there would train readers to skim past the one warning that means
something.

**A parameterized request-key whitelist**, extracted from the one handler whose
defect was observed and adopted by three more. `unread_request_key_reasons` and
`emit_unread_request_key_refusal` carry no handler name, no whitelist name and no
reason prefix — asserted by test, not claimed — so each remaining handler cost
three constants and one call.

**Orchestrator-owned DoD items**, marked by `impl-guide` on the DoD line and
collected by `start-impl` at a named merge step. The criterion is *missing
state*, never difficulty, and a graphless root run marks such an item `not
applicable` — neither met nor unmet.

## Warnings

- **`start-impl/SKILL.md` is at 86,090 of its 88,000-byte cap — 97.8%.** The byte-budget document's own escalation criterion has fired: at under about 5% head room the next round adding a procedure step should expect to argue a split by execution phase rather than absorb it. This round added to that file three times.
- **`CLAUDE.md` finished at 39,867 of 40,000 — 133 bytes.** Two entries were overflowed to `docs/pipeline-notes.md` to get there. This is the fourth round in a row to finish within 60 bytes of that cap.
- **Two silent-default sites remain unguarded outside `lineage/cli.py`**, in the legacy-bootstrap family, whose CLI handlers forward the whole request dict downward without a whitelist. Measured, not inferred; out of scope for every card in this round.

## CLAUDE.md Changes Made

- Known Issues re-derived from the graph: 97 cases, 73 `verified_resolved`, 24 `open`, of which 20 carry exactly one attempt. The section now says `/impl-verify` is the next step for all 20 — the first time in this project's history that it is, because previously no open case had an attempt.
- The Known Issues preamble states how to match a described subject to a case, and what `TITLE_TRUNCATED` means for that match.
- Branch coverage 76.7% → 77.5%.
- Current State: `lint`'s byte-integrity check and its census.
- Gotchas: the `DEFAULT_EXCLUSIONS` entry gains the recorded-set route; the cache entry states the fix is at the source rather than in cleanup.
- Writing Skills: a new rule that a finding's claim about a file is not evidence until someone re-opens the file.
- Four entries overflowed to `docs/pipeline-notes.md`: a marker phrase satisfied by prose that quotes it, a gate carrying a second rule documented in another skill, a defect surviving a large suite on a boundary no test crosses, and a two-commit refactor halved by a single-commit pick.

## Deviations from plan

**IMPL-2 (v5-process) took the ledger-directory route, not the repository event.**
The card recommended recording the exclusion set on the repository event. That
needs `schema.py`, `projection_handlers.py`, `model.py` and `cli.py` — four files
outside a workstream whose ownership map assigns three — and `_apply_repository`
stores only `repo_key`/`initial_ref_set`, so an extra payload key would sit on
disk unreadable through any sanctioned path. The card's "New files: none" and its
own ownership map were **jointly unsatisfiable**; one new 17-line JSON file was
the cheaper constraint to give up.

**IMPL-3 (pc-process) shipped the card's explicitly rejected route.** Route 1 was
implemented, run, and refused by the suite. The equality it would have relaxed is
also the middle of the three rules `start-impl/SKILL.md` composes into "open a
round's attempts after the previous round's integration, never before" — which
that file calls an ordering rule and not a preference — and `merge` is itself a
carry-forward operation, so relaxing it repeals that ordering silently. Route 2
shipped; the rejection is recorded in the contract, a code comment and the commit.

**IMPL-4 (pc-process) edited one description, not two.** `legal-review`'s has
carried the self-delta sentence, byte-identical to its two siblings', since its
creation commit. Guarded with a regression test rather than "fixed".

**IMPL-12 (v5-process) restated the check instead of returning text that does not
exist.** No ledger event carries `problem` or `location` — established across all
335 events — and `title` was always returned. The card's claim that the
`findings_observed` payload holds an untruncated copy is false: it holds the
byte-identical string, and only when `match == "new"`.

**IMPL-1 (pc-process) and IMPL-1 (v5-verify) each produced two commits.** Both
followed the project's rule for an extracted mechanism — behaviour-preserving
refactor, then the fix.

## Failed / skipped cards

None. All 20 cards were implemented.

Three cards — IMPL-7, IMPL-10 and IMPL-11 of the v5-process guide — required **no
production change** and were carried and guarded, which their own cards sanction
explicitly. That is a completed card, not a skipped one: the case had never had
an attempt, and an attempt is what the contract needs.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Process defect | ⚠️ medium | `start-impl/SKILL.md` `### Worktree merge protocol`, "Timeout / error recovery" | The skill says how to *recover* a lost agent's work but never how to tell a slow agent from a dead one, and every signal it names — tag, commit hash, branch — is git-shaped, so a card whose DoD demands a multi-step non-git proof produces none of them for its whole duration. This run declared a live agent dead on that basis and committed its uncommitted work; the agent returned 2h28m later, having been mid-proof the whole time. Its own framing: a liveness heuristic keyed on commit activity misjudges exactly the cards whose DoD demands a slow, non-git-visible proof. The worktree lock was the one available liveness signal and it was read backwards — the harness holds it *for a running agent*. | State a liveness rule beside the recovery rule: the worktree lock and the transcript's growth are the signals, a tag's absence is not, and no card's expected duration is knowable from git. Require the orchestrator to attempt contact before declaring loss. |
| 2 | Process defect | ⚠️ medium | `start-impl/SKILL.md` `### Worktree merge protocol` primary path, and `### Step 4: Implement` step 2 | The skill instructs an agent to split a shared-mechanism change into a behaviour-preserving refactor commit and then the fix, and to tag the last one; the merge protocol's primary path is `git cherry-pick impl-save/{letter}`, which takes exactly one commit. The two instructions are in the same file and contradict each other. Measured this run: the round-1 pick took the docstring and the new test and silently left the split behind, and only the card's own derived AST check caught it. Two of fourteen workstreams produced two commits. | Make the pick count-aware: `git rev-list --count {base}..impl-save/{letter}` before every pick, range form whenever it exceeds 1. State it beside the two-commit instruction, not only in the merge section. |
| 3 | Process defect | ⚠️ medium | `references/lineage-v4.md` `### Partial-bootstrap ingress`; `impl-guide/SKILL.md` | A finding's claim about a file becomes a case and then a card without anyone re-opening the file. Two of twenty cards this round were planned against premises false at the base. One propagated through three artifacts — a round-3 integration receipt, an implementation report's finding 4, then the card — and none re-checked it. The contract guards a *fix* that names too few sites; nothing guards a *finding* that names a site which does not exist. Implementing agents caught both only because "card conflicts with the code → trust the code" sent them to the file. | Require a finding that asserts the state of a named file to carry the check that established it — a command and its output — the way a DoD requires a reproduction. A claim with no recorded check is admitted as a question, not as a fact. |
| 4 | Process defect | ⚠️ medium | `docs/impl-guides/v5-process-debt-artifact_v5_process_plan_20260728.md` `### File ownership map` | The guide's ownership map assigns four test files to round-1 workstreams and none to Workstream F, whose card nevertheless requires test scenarios and whose DoD is unsatisfiable without one. The workstream wrote 12 tests, ran them, mutation-probed six pins, then reverted them to respect exclusive ownership and handed over a patch. Had the orchestrator dropped that hand-off the fix would have shipped unguarded. | Have `/impl-guide` check that every workstream whose cards require tests owns a test file, and fail the guide if one does not. A workstream that cannot satisfy its own DoD inside its ownership is a planning defect, not an execution problem. |
| 5 | Code defect | ⚠️ medium | `lineage/cli.py` legacy-bootstrap subcommand handlers | The legacy-bootstrap family's CLI handlers forward the whole request dict downward without a request-key whitelist, so an unknown key is still read past after this round closed the four ingress handlers. Measured by two independent workstreams. A related earlier report of `request.get("source_available")` being fail-open needs one correction: that call takes **no default at all** and the fail-open comes from the guard being `is False`; two of its three sites are now closed at the CLI boundary anyway, and the legacy-bootstrap forwarding is the real residual. | Extend the same parameterized whitelist to the legacy-bootstrap handlers, and extend the absence test's file scope to cover them so a seventh handler cannot be added unguarded. |
| 6 | Test-coverage defect | ⚠️ medium | `tests/`, CLI entry points of `lineage/cli.py` | Before this round no test invoked `ingest-findings` or `ingest-merged-review` through `cli_main`. The library functions below them were well covered; the CLI layer where the defect actually lived was not covered at all, which is why a 554-test suite never saw it. A coverage percentage cannot show this — the uncovered thing was a call path, not a line. | Add a test that asserts every registered subcommand in `SUBCOMMAND_HANDLERS` is driven through `cli_main` by at least one test, by containment over the handler registry rather than against a count. |
| 7 | Process defect | ⚠️ medium | `references/lineage-v4.md` `### Artifact finalization order`; agent briefings | A purity probe needs its own vacuity check and nothing says so. Two independent workstreams this round produced a first baseline that short-circuited before the projection was read — `STALE_GRAPH_HEAD` in one case, `MISSING_REF:source_artifact_id` in the other. Both sides would have matched and proved nothing. A third hit the same shape from the other direction: a byte appended to a file under `docs/impl-guides/` produced no warning because **not every file in that directory is a registered artifact** — wrong target, not a failed check. | State the rule where the probe is prescribed: a probe is valid only if both sides first return something substantive, and the report must carry the output size so a reader can see it is non-vacuous. |
| 8 | Code defect | 💡 low | `lineage/linter.py` `lint` | `if len(graph.heads) != 1:` can never execute: `load_graph` appends `PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION` to `graph.errors` for any multi-head graph, so the `if graph.errors:` return always wins. Pre-existing, one of two uncovered lines in the module at the base commit and still uncovered. | Remove the branch, or make the multi-head case reachable if the distinct message is wanted. Either way the two uncovered lines should go to zero. |
| 9 | Code defect | 💡 low | `lineage/ingress.py` `ingest_findings` | The command cannot distinguish "you sent no findings" from "everything you sent was already on the graph": both return `complete` with `FINDINGS_ALREADY_ADMITTED` and `appended: false`. After this round's whitelist the misnamed-key route is closed, so the residual is a misleading warning rather than a silent loss. | Distinguish the two in the warning. The fix must not make an empty findings list illegal — an empty retained set is the truthful answer on re-admission, and the documented common case is a report gaining rows. |
| 10 | Process defect | 💡 low | `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md` finding 8; its card IMPL-9 | The source finding described the defect as "no temp-and-rename **and** no timeout wrapper"; the card's What-to-do and DoD bind only the first half. The agent implemented what the DoD binds and flagged the gap rather than silently doing or skipping it. The timeout half now travels unplanned. This is the recorded "v4 finding 11" shape recurring — a finding naming several things where the DoD binds one, so the unbound half closes by omission. | Have `/impl-guide` state, per card, which of a multi-part finding's parts the DoD binds and which are deliberately out of scope, so the unbound part is visible rather than absent. |
| 11 | Process defect | 💡 low | `docs/impl-guides/v5-process-debt-artifact_v5_process_plan_20260728.md` IMPL-11 DoD | The card's own DoD checklist does not require a mutation probe, while the workstream-level conventions state both its cards' DoDs require one. The agent followed the more specific instruction and probed anyway. No rule states which mutation such a probe should perform, either — it derived one from the card's edge-case language. | Reconcile the two, so a future card read literally does not skip the probe; and where a probe is required, say what it must break. |
| 12 | Process defect | 💡 low | `CLAUDE.md`; `references/skill-byte-budget.md` `## Named exception: start-impl` | Two byte caps are effectively exhausted. `CLAUDE.md` finished at 39,867 of 40,000 — 133 bytes, the fourth consecutive round to finish within 60 bytes of the cap even after overflowing four entries. `start-impl/SKILL.md` is at 86,090 of 88,000 — 97.8%, which trips the escalation criterion the budget document states. | Treat both as due rather than close: raise `CLAUDE.md`'s cap with a measured per-round allowance or make the spill the default, and argue `start-impl`'s split by execution phase on its own measurements. |
| 13 | Process defect | 💡 low | agent briefings; `references/lineage-v4.md` editing conventions | Three markdown-structure traps cost time this round and none is stated anywhere: a `###` subsection inserted mid-`##`-section silently reparents every following paragraph until the next heading of its level; `raw.index("## Heading")` without surrounding newlines matches an inline citation (one matched 985 lines earlier); and `git checkout -- <file>` is the wrong undo for a mutation probe when the file also holds uncommitted work, because it restores HEAD and discards that work with the mutation. | State all three where contract edits are prescribed. The safe undo for a probe is reversing the exact mutated string. |
| 14 | Process defect | 💡 low | `docs/impl-guides/process-debt-round1-art_pd_r1_integration_20260728.md`, `…round2…md` | Two registered receipts of this run describe `outstanding_case_ids` loosely — as "cases this attempt does not cover" — when the resolver returns every case the guide planned that is not yet **resolved**, including cases already attempted and integrated. Round 1's receipt additionally states that an agent stalled without committing, which finding 1 establishes was false when written. Both artifacts' bytes are bound and were deliberately not edited: mutating a registered artifact is the exact defect this round added a detector for. | Nothing to repair in the artifacts. Where a later artifact corrects an earlier one, the correction belongs in a findings table so it becomes a case, which is what this row is. |

## Suggested Memory Updates

**feedback — verify a liveness signal's direction before acting on it.** This run
read a worktree lock as evidence an agent had died when the harness holds it for
a *running* agent, and acted on that reading. The user's standing preference to
read the named artifact before reasoning about it extends to runtime signals:
when a signal is about to justify an irreversible action, establish what it means
rather than what it seems to mean.

**Why:** the cost was a false claim written into an append-only receipt whose
bytes are now bound, in a run whose whole subject was the difference between a
claim and evidence.

**How to apply:** before declaring any resource lost, dead or stale, state which
signal says so and what that signal means when the opposite is true. If that
sentence cannot be written, the signal is not evidence yet.

## Follow-up

- Run `/impl-verify` in a **new session** with the four guide artifacts, the 14 attempt IDs, the 20 case IDs, verified ref set `sha256:b68e01fb82d5d5c0424551bda5ad9a3d9b06e99d6e90a9b3d7faa917884a954e`, and graph frontier `evt_pd_r3_integration`. It is the only skill that can turn these attempts into `verified_resolved`, and every one of the 20 cases is now attempted for the first time.
- Then `/impl-guide` over this report's `## Findings` table. Fourteen rows, of which seven are process defects in the pipeline's own skills.
- The one-source-per-guide constraint that forced this round into four guides is already recorded in `artifact_v5_process_plan_20260728`'s handoff table and belongs to a scoped review of the planning surface. It is deliberately not repeated here — a reworded row would open a second case beside it.

# Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guides:**
  - `artifact_v5_process_plan_20260728` at `sha256:65391bcc…`; guide cases 12; outstanding 12 (attempted, none resolved)
  - `artifact_pc_process_plan_20260728` at `sha256:323f4222…`; guide cases 5; outstanding 5
  - `artifact_v5_verify_plan_20260728` at `sha256:5ea1a790…`; guide cases 2; outstanding 2
  - `artifact_pc_verify_plan_20260728` at `sha256:4c63e377…`; guide cases 1; outstanding 1
- **Graph frontier:** `evt_pd_r3_integration`
- **Attempts:** fourteen, in the order opened:
  - `attempt_v5p_a_snapshot_provenance`; cases `case_dd27ddd2237154c4ffb3957f`, `case_c468e83cbcdf5e4271c73a7d`, `case_3efc617e93080ef61837317f`; hypothesis `hyp_8285e3c4a3184d06`; **implemented**, cherry-picked
  - `attempt_v5p_b_gate_commands`; case `case_2800e438b1e2ebe4e3a46cd6`; hypothesis `hyp_17e1a80ce28ded95`; **implemented**, cherry-picked
  - `attempt_v5p_c_orchestration_rules`; cases `case_878d272fd27199966986ebf6`, `case_a8a75c45f063d8980ad93b19`, `case_6936be2c308236532164d862`, `case_ef96cbdf569e0ba83acc4f46`; hypothesis `hyp_f8a24e2ad6d09078`; **implemented**, cherry-picked
  - `attempt_v5p_d_fig_export`; case `case_d3e3a72af947628cfdd210f2`; hypothesis `hyp_56f93bccc5ac0ea5`; **implemented**, cherry-picked
  - `attempt_v5p_e_carry_incidental`; cases `case_9bc8342adf64a2385d92377a`, `case_c6a0a430477788f097f59d8c`; hypothesis `hyp_f0f72af343194ef8`; **implemented**, cherry-picked
  - `attempt_v5v_a_function_length`; case `case_1eda1e9a0463317ed38d741c`; hypothesis `hyp_ee9c5a6b522f5a99`; **implemented**, cherry-picked
  - `attempt_v5v_b_budget_exception`; case `case_967e49ac035d1c25ab02ef0e`; hypothesis `hyp_90021f3d96f0ac68`; **implemented**, cherry-picked
  - `attempt_pcp_a_ingress_keys`; case `case_81ea1b57ec63ff54ac0b1381`; hypothesis `hyp_a94871da725899cd`; **implemented**, cherry-picked
  - `attempt_pcp_b_artifact_integrity`; case `case_bdd3428725abb0ddeef96fbc`; hypothesis `hyp_b5ded8609055b7f7`; **implemented**, cherry-picked
  - `attempt_pcp_c_integration_window`; case `case_4e0c85827db37be81461a3b9`; hypothesis `hyp_abb5ec59081005a9`; **implemented**, cherry-picked
  - `attempt_pcp_d_skill_descriptions`; case `case_f1ef2bc72386ee83175e9953`; hypothesis `hyp_48a708a781d49e69`; **implemented**, cherry-picked
  - `attempt_pcp_e_mypy_scope`; case `case_580f9e58bb86c1503f644878`; hypothesis `hyp_763a84d4125c6c64`; **implemented**, cherry-picked
  - `attempt_v5p_f_projection_text`; case `case_5e5bea8df21e72c8da1663da`; hypothesis `hyp_3220a1c9aca2272a`; **implemented**, cherry-picked
  - `attempt_pcv_a_request_defaults`; case `case_afa70a753ea3422cdc8a4763`; hypothesis `hyp_1d1c4892ce48568b`; **implemented**, cherry-picked

  All fourteen carry the hypothesis and root-cause digests their guide published, opened at their round's base head and recorded `result_ref_set` equal to their round's result head. Read each attempt's exact triple from the graph rather than from this list.
- **Integrations:** three, in the order appended:
  - `evt_pd_r1_integration`; operation `cherry_pick`; heads `sha256:761c0328…` → `sha256:94b249cf…`; attempts 7; cases 13; proof `run_pd_r1_integration_20260728` / `art_pd_r1_integration_20260728` at `sha256:60d96fc2db65a2a2ef1c9b22da6d83495b5ac5c19d97da6432d1a4eb2078c721`
  - `evt_pd_r2_integration`; operation `cherry_pick`; heads `sha256:94b249cf…` → `sha256:1ea82fe4…`; attempts 5; cases 5; proof `run_pd_r2_integration_20260728` / `art_pd_r2_integration_20260728`
  - `evt_pd_r3_integration`; operation `cherry_pick`; heads `sha256:1ea82fe4…` → `sha256:b68e01fb…`; attempts 2; cases 2; proof `run_pd_r3_integration_20260728` / `art_pd_r3_integration_20260728`
- **Movement records:** one attemptless `manual_hotfix` this run appended:
  - `evt_gate_cache_movement`; heads `sha256:d81aba83…` → `sha256:761c0328…`; `attempt_ids` and `case_ids` both empty; reason: 24 generated linter and type-checker cache files deleted from the audited tree before this run's snapshot, as the documented pre-snapshot rule requires; receipt `art_gate_cache_move_20260728` at `sha256:7e1531ed7ff05a6f245c9f04d5fe4deb7a389a627bd39b3c4d62e42481b87c21`
- **Evidence/release boundary:** unverified; committed to local `main`, not pushed, not merged to any upstream, not deployed. Never infer live state from a passing suite or a commit.
