# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `art_lineage_self_movement_plan_20260801` / `attempt_lineage_self_movement_20260801`, `attempt_lineage_self_movement_recovery_20260801` / `case_46af27ef65ad6c5af15469be`; outstanding from the guide: none beyond the covered case
- **Verification run / artifact:** `run_lineage_self_movement_verify_20260801` / `art_lineage_self_movement_verify_20260801`
- **Verified ref set:** `repo_claude_skills` / `toolkit` → `git:75a74f23562fb9d1d18d84708800c7101c6358d4` / `git-tree:cf1440b2527741a4c706641628090abc00b06a77` / `sha256:c53cbe614f272a6eb06492c81d0f2109096635e7bc40a3cf05e4111f613f2638`
- **Graph frontier:** taken at the batch append; the closing frontier is in the batch receipt
- **Authority:** only a passed `verification_recorded` event may set the case to `verified_resolved`; this report records a **failed** verification — the case stays open on its recorded evidence.

## Semantic retrieval
- **Semantic summary:** Independent verification of the Git-sidecar storage cutover (case_46af27ef, two attempts) at `75a74f2`: the core design is sound — content-addressed transaction refs verified 111/111 events cryptographically, CAS with byte-exact collision checks, single-plane reads, `pipeline_settlement` correctly in the carry-forward set — but the DoD is not met end to end: the graph is machine-local with zero sidecar refs on the remote and no push transport (a fresh clone is hard-blocked `cutover-broken`), a reachable subdirectory-root route silently opens a second legacy ledger reproducing the eliminated defect class, 8 of 15 registered artifacts are mis-bound at commits where their documents do not exist while the contract claims a linter resolution that does not exist, and reads cost ~20× more than the policy docstring still assumes; verification outcome failed, case open.
- **Delivery state:** blocked — the sidecar works locally, but this report's checks did not pass end to end; nothing here is merge, push, release, or live proof.
- **Provenance:** guide `docs/impl-guides/lineage-self-movement-art_lineage_self_movement_plan_20260801.md`; implementation report `docs/impl-guides/lineage-self-movement-implementation-art_lineage_self_movement_impl_20260801.md`; evidence supplement `docs/impl-guides/self-movement-art_lineage_self_movement_evidence_20260801.md`; independent audit `docs/impl-guides/self-movement-art_lineage_self_movement_audit_20260801.md` (verdict Partial, closure correctly withheld); verification: full 31-transaction cryptographic sweep (111/111 events recompute), live plane-oracle reproduction, remote refspec measurement, 952 tests green, coverage 78.1%.
- **Live/deployment boundary:** no deployment made; the remote measurement (`git ls-remote origin 'refs/review-lineage/*'` → 0 refs) is a read-only observation.
- **Retrieval terms:** git sidecar storage cutover; transaction refs content-addressed; machine-local ledger no push; cutover-broken fresh clone; second authority plane subdirectory root; pipeline_settlement carry-forward; document_ref_set linter gap; sidecar read cost

## Verification moment
- **Date:** 2026-08-01 (session continuation)
- **Branch:** main
- **Commit:** 75a74f23562fb9d1d18d84708800c7101c6358d4 — docs(lineage): record pointer hygiene implementation
- **Impl guide:** docs/impl-guides/lineage-self-movement-art_lineage_self_movement_plan_20260801.md
- **Source reports:** the guide's source case originates from the Step 5 measurement round (`case_46af27ef65ad6c5af15469be`)
- **Reviewer:** Claude (impl-verify skill; one dedicated deep-read verification agent plus live measurements)
- **Toolkit version:** 4.1.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 (IMPL-1, XL) |
| ✅ Implemented | 0 |
| ⚠️ Partial | 1 |
| ❌ Not implemented | 0 |
| DoD items | 8 — 3 met, 4 partial, 1 not met |
| Tests passing | 952 / 952 (29 new sidecar/settlement tests) |
| Branch coverage (global, gate 73) | 78.1% |
| New findings (holistic audit) | 13 |

## Completion score: 50%

---

## Per-card verification

### IMPL-1: Move graph persistence to a Git sidecar — ⚠️ Partial

**What is verifiably right (and unusually good):**
- Content-addressed transaction refs (`refs/review-lineage/v4/transactions/<sha256-of-canonical-events>`), root commits with no parents; full sweep of all 31 transactions: every ref name equals its `transaction_digest`, every event filename equals its `event_digest`, every digest recomputes from canonical bytes — 111/111.
- Append atomicity: `flock` in the git common dir across load→CAS→publish, plus create-only `git update-ref` with byte-exact re-read on collision (`SIDECAR_TRANSACTION_COLLISION`); concurrent-writer loser gets `STALE_GRAPH_HEAD` (tested with real repos).
- Single-plane reads with a hard cutover seal (`SIDECAR_CUTOVER_LEGACY_MISMATCH`) instead of a history-rewriting union; eol-immune bytes.
- `pipeline_settlement` correctly added to `CARRY_FORWARD_OPERATIONS` — verified on the live graph that all settlement edges carry, so pre-settlement artifacts stay plannable and verifiable; containment enforced (generic writers refuse it); the direct-child rule makes pipeline-owned movement a provable claim.
- Empirical DoD 1: appends no longer dirty the tree or advance HEAD — this whole verification session appended transactions with `git status --porcelain` empty throughout.

**DoD checklist (8 items):** 1 met · 2 met · 3 **(record-required)** partial — the fenced blocks in the implementation report and evidence supplement are transcribed conclusions, not captured output (the underlying behaviour is real and test-asserted) · 4 **(record-required)** partial — same · 5 met for this repository, but the `sidecar-migrate --write-cutover-marker` CLI that performed the irreversible cutover has zero tests and the test helper re-implements the marker writer byte-for-byte · 6 partial — CAS/concurrency/crash-recovery tested behaviourally, but 37 of 43 `SIDECAR_*` error codes are unasserted, no mutation probes, and the recovery fix's actual repair path (a valid bootstrap journal replaying on a Git root) is untested · 7 **not met** — `git ls-remote origin 'refs/review-lineage/*'` returns zero refs, there is no push command or refspec, and a fresh clone gets the tracked cutover marker plus 71 legacy files with no refs → `cutover-broken`, hard-blocked, with a documented recovery (`sidecar-fetch`) that fetches nothing; the clone test passes only because it pushes its own ref first · 8 partial — the audit itself records the coverage command exiting nonzero on an unrelated assertion.

**The two attempts:** the first added an unconditional `LEDGER_INITIALIZATION_RECOVERY_REQUIRED` refusal that made an interrupted legacy genesis permanently unrecoverable; the recovery attempt correctly routes the bootstrap journal to the legacy replay while keeping the verification-batch journal fatal. The independent audit (verdict Partial) correctly withheld closure and its two blockers reproduce; it missed the systemic breadth recorded below.

## Holistic audit

- **Regressions:** ✅ 952 tests green; tree clean after every read. ⚠️ read cost: one `load_graph` now spawns 434 git subprocesses and takes 3.74 s on 111 events (~20× the pre-cutover cost the linter's no-opt-out policy docstring still cites); the cutover's 71-event legacy re-verification runs twice per read.
- **Missed aspects:** ⚠️ the durability model inverted silently — the old ledger's tree-dirtying cost was also its backup mechanism (push/clone/PR-diff); the sidecar removed both, and no push half exists.
- **Isolation model:** ⚠️ linked worktrees share the ref namespace, so worker worktrees went from structurally unable to touch the ledger to structurally able; the prose barrier's stated justification is factually wrong, and a worktree settlement advances `current_refs` to a commit the main checkout is not on.
- **Cleanliness:** ✅ commit series labelled; contract docs comprehensively rewritten (one false claim, finding 3).

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | defect | ❌ crit. | lineage/storage.py:854, references/lineage-v4.md:97 | The sidecar has a fetch half and no push half: zero `refs/review-lineage/*` on the remote, no push command, no configured refspec, docs name an undefined "approved sidecar transport" — the authoritative graph exists only in one machine's `.git`, and a fresh clone receives the tracked cutover marker plus legacy files with no refs, reporting `cutover-broken` with a recovery route that fetches nothing. | Ship `sidecar-push` (or a documented `remote.<name>.push`/fetch refspec pair), push the existing 31 refs, and add a clone-then-fetch integration test that does not seed the remote from the test itself. |
| 2 | defect | ⚠️ med. | lineage/model.py:1344 | `_sidecar_is_active` probes `root/.git` by filesystem existence instead of git discovery, so a `--root` at a subdirectory of the same repository reports `GENESIS` and a writer there silently opens a second legacy ledger in the worktree — reproduced live (`sidecar_status` says `sidecar`, `graph_heads` says `GENESIS`) — recreating the eliminated defect class one oracle away from the code that forbids it. | Resolve the plane through `git rev-parse --git-common-dir` (the same discovery `sidecar_status` uses) and refuse a root whose discovered repository already carries sidecar state. |
| 3 | defect | ⚠️ med. | references/lineage-v4.md:147, lineage/linter.py:215 | The contract states post-cutover `document_ref` is resolved against the bound `document_ref_set`; the linter hashes the working-tree path and ignores the locator revision entirely — a live documentation-integrity violation asserting a check that does not exist. | Implement the revision-resolved verification in the linter (preferred — it also surfaces finding 4), or correct the contract sentence. |
| 4 | defect | ⚠️ med. | eight `artifact_registered` events (pre-finalizer) | 8 of 15 registered artifacts name a `document_ref` revision where the document does not exist (every pre-`114ff18` registration, including this pipeline's own guide and verification artifacts); `lint` reports all 15 `verified` because of finding 3, so the mis-bindings are invisible to every reader. | Decide the repair once: a dated supersession/annotation record for the eight receipts, plus the finding-3 linter fix so the class cannot regrow. |
| 5 | defect | ⚠️ med. | lineage/storage.py:713, lineage/linter.py:113 | Reads spawn ~4 git subprocesses per event with the 71-file legacy re-verification running twice per read: 3.74 s / 434 processes at 111 events, unbounded growth (~35 s at 1000), while the linter's no-opt-out policy docstring still derives its argument from the pre-cutover 173 ms measurement. | Batch event reads through one `git cat-file --batch` child, cache the cutover verification per process, and re-derive the policy docstring from the measured cost. |
| 6 | defect | ⚠️ med. | references/start-impl-dispatch.md:341, tests/test_lineage_v4_sidecar_integration.py:353 | Linked worktrees share the sidecar ref namespace, so worker worktrees can now read and write the orchestrator's real ledger; the prose that forbids it justifies the rule with a factually wrong claim ("without holding the orchestrator's transaction set"), and a worktree settlement advances `current_refs` past the main checkout's HEAD — the stale-head class displaced, asserted as correct by the round's own test. | Fix the prose justification, and either gate sidecar writes on the primary worktree or record the displaced stale-head consequence as an explicit contract rule with its recovery. |
| 7 | defect | 💡 low | lineage/storage.py:605 | The cutover seal freezes the 71 legacy files byte-forever and any stray `.json` in the sealed directory bricks every read — and `SIDECAR_CUTOVER_LEGACY_MISMATCH`, the central seal invariant, has zero tests. | Add seal tests (deleted file, added file, mutated byte, stray non-event JSON) and document the freeze in the recovery companion. |
| 8 | defect | 💡 low | lineage/cli.py:506 | `gc` neither lists nor prunes sidecar transaction refs and no command can delete one, so a bad or orphaned transaction poisons every read permanently with no toolkit-supported remedy; settlement intents/receipts under `.git/review-lineage/v4/pipeline-settlement/` accumulate unboundedly. | Extend `gc` with sidecar awareness: validate-and-report orphans, collect stale intents/receipts, and document the (operator-confirmed) bad-ref removal route. |
| 9 | defect | 💡 low | lineage/storage.py:859 | The fetch refspec is forced (`+…*:…*`) on a content-addressed immutable namespace, letting a remote clobber a good local ref; corruption is detected on read but the local binding is already destroyed. | Drop the `+`; a create-only fetch is the correct semantics for immutable refs. |
| 10 | defect | 💡 low | lineage/model.py:2938, tests/test_lineage_v4_sidecar_storage.py:788 | The recovery attempt's actual repair path is untested: the test writes `{}` as the bootstrap journal, proving only that it is parsed rather than short-circuited; no test replays a valid bootstrap journal on a Git root. | Add the positive replay test with a real journaled genesis. |
| 11 | process | 💡 low | tests/ (sidecar surface) | Test depth does not match blast radius: 6 new CLI subcommands have zero behavioural tests, the marker writer that performed the irreversible live cutover is untested and re-implemented byte-for-byte in the test helper, 37 of 43 `SIDECAR_*` codes are unasserted, and the new modules carry no mutation probes. | An inventory test over the `SIDECAR_*` surface (three-part shape), CLI-level tests for the six subcommands driving the real writers, and deletion of the duplicated marker builder in favour of the production one. |
| 12 | defect | 💡 low | lineage/schema.py:95, references/lineage-v4-artifacts.md:21 | `pipeline_settlement` joined `CARRY_FORWARD_OPERATIONS` with no rationale comment in the one constant whose convention justifies every member, is absent from the named-operations list itself (mentioned only in an adjacent sentence), no test pins the carry, and `docs/pipeline-notes.md` gained no sidecar entry. | Add the rationale comment, list membership, a carry-forward pin test, and a pipeline-notes entry. |
| 13 | process | 💡 low | docs/impl-guides/lineage-self-movement-implementation-art_lineage_self_movement_impl_20260801.md:78, docs/impl-guides/self-movement-art_lineage_self_movement_evidence_20260801.md:24 | Both `(record-required)` DoD items are ticked on fenced blocks that transcribe conclusions rather than capture output — the exact shape the same-day residual round mechanized against, and the independent audit accepted both; the round ran outside the start-impl gate that now enforces it. | Re-run the two reproductions and paste the captured output into the next registered artifact; route future out-of-band rounds through the handoff gate. |

## Continuation facts

- ❌ **Requires significant work** — 1 card partial with 1 DoD item not met; 13 findings (1 ❌, 5 ⚠️, 7 💡). The core sidecar design is sound and should be completed, not reverted; the missing transport half (finding 1) loses durability every hour it stays unshipped.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| case_46af27ef65ad6c5af15469be | 2 | persists | failed | open | The canonical-root mechanism is fixed (appends verifiably clean), but the defect class is live at the verified ref via the subdirectory-root plane oracle (finding 2, reproduced), the worktree settlement displaces the stale-head shape (finding 6), and DoD item 7 is unmet with the graph machine-local (finding 1); the implementing round and the independent audit both withheld closure and this verification confirms that judgement. |

Aggregate outcome: **failed** — the covered case is unresolved. At 2 attempts with distinct hypotheses this is not yet the ≥3 scoping line; the recorded evidence points at completion work (transport half, plane oracle, linter binding), not at a reframing.

## Continuation facts

- **Exact verification receipt:** `run_lineage_self_movement_verify_20260801` / `art_lineage_self_movement_verify_20260801` covering `case_46af27ef65ad6c5af15469be` at `git:75a74f23562fb9d1d18d84708800c7101c6358d4`; transaction and closing frontier in the batch receipt.
- **Finding state:** significant work required — 13 findings, one critical.
- **Boundary:** verification failed on the recorded evidence; the sidecar remains the live storage plane and nothing here reverts it; not pushed, released, or deployed; the machine-local durability exposure is active until finding 1 ships.
