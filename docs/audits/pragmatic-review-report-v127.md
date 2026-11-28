# Pragmatic Review — v127

## Review moment
- **Date:** 2026-11-28 20:47:36
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 99345bea936023ddee982b97c8547f59be78d7d8 — release: 16.12.37 — a replan source IV decided after a stall keeps the stop; the Workflow-only launch route is stated
- **Scope:** why the public terminal of a stopped multi-round cycle refuses before launch with "round close blocked: admitted tree changed paths differ from terminal writer union", which collections it needs, and whether it should derive them.
  - **Subject.** The consumer's design-token cycle has 5 delivery rounds and stalled at O(7) (`0b94fd9c`). The operator rejected IV-03 after the stop (`62160107`, D-21). On 16.12.37, `resume` from a linked worktree detached at `62160107` exits 0 with `blocked`/`stall`. `round_close.py terminal --context <ctx> --timeout 60`, rooted there with `expected_base` `62160107` and `collected` set to the eight wave-driver `collect.json` files (tm-w1..w4, tm2-w3, tm3-w1, tm4-w1, tm5-w1), refuses before launch. The coordinator's report and path-union relay were treated as data.
  - **Consumer metadata read** (the brief's exception: `git log`, `git show --stat`, `git diff --name-only`, `git merge-base` only; no file content):
    - First-parent commits between consecutive collection bases (`test.log` §1). In round 1, the integration commits `a50bba48` (16:59, D-09) and `c3f1a47b` (18:57, D-07) sit between the wave 1/2 and wave 3/4 bases. Neither `3abe7c0d` nor `6d052866` is an ancestor of `a50bba48`. `3abe7c0d` is an ancestor of `c3f1a47b`, and `6d052866` is not.
    - Each later round's integration commit (`03e4dd7c`, `a190f9bd`, `575610f6`) sits inside its own wave, before that round's report commits.
    - The four inferred inter-round ranges, from each round's implementation report commit to the next round's first wave base, hold only lifecycle paths: 3, 3 and 6 path entries. The one exception is round 2→3, which holds 9 lifecycle entries plus `docs/conventions.md`, from `98632896`, which D-16 recorded as landed.
    - The worktree's branch `claude/nop-figma-parity-20261102` is now at `8083b317`. That commit carries another cycle's wave writers on top of `62160107`.
  - **Toolkit text read:**
    - `tools/terminal_owner.py`: `launch` (the collection block) and `collect` (the gap binding). `tools/round_close.py`: the `terminal` parser, `main` and the outcome `next_action`.
    - `tools/round_evidence.py`: `admitted_probe`, `collection_reaches`, `merge_collections`, `gap_collection` and the `gap` CLI.
    - `tools/worker_terminal_record.py`: `_writer_provenance`, `collect_receipts`, `lifecycle_record` and `lifecycle_apart`.
    - `tools/wave_driver.py`: `launch_verify` (`integration_base`, `collect-final`, `merged-collection`, the merge step), `_collect_between_collections`, `_outcome_collections_with_gaps`, `_collection_reached_head` and `_integration_receipt_heads`.
    - `tools/terminal_recovery.py`.
    - `references/prototype-delivery-phase-machine.md` `### Public terminal-owner driver`, `references/runtime-execution.md` (wave close and cross-wave collection), and `review-cycle/SKILL.md`.
  - **History read:**
    - `git log -S'orchestrator:terminal-gap'` gives `c22609f6` (v22 CR-06, IMPL-6: "fill the leading and lifecycle-only trailing collection gaps").
    - `-S'def _outcome_collections_with_gaps'` gives `c765c208` (v30 CR-01, IMPL-15: "derive the lifecycle gaps between rounds … in launch-outcome").
    - `-S'admitted tree changed paths differ from terminal writer union'` gives `3bb6811b` (2026-09-04). Its message records no reason for naming no path.
    - v49–v126 were searched for `terminal writer union`, `terminal-gap`, `gap collection already exists`, `gap_collection`, `_outcome_collections_with_gaps`, `collection-between-collections`, `terminal --context`, `multi-round` and `every round's launch-verify`. The hits are v57, v67, v82, v83 and v89, plus v22, v30, v37 and v38 below v49 (`test.log` §9).
      - v22 CR-06 gave the terminal a trailing gap only. It measured "terminal tails [that] held only lifecycle files".
      - v30 CR-01 gave launch-outcome the between-rounds derivation. v37 CR-02 extended it to inline-repair commits.
      - None measured a terminal over more than one round. v122, v123 and v126 concern the post-stop replay, and v122/v123 priced the worktree route (Q4).
      - So this is not a duplicate.
  - **Where readings ran.**
    - Four `git clone --shared` checkouts under `…/c30-next-20261116/v127/`, each detached at the reviewed commit:
      - `clone-f0` stays pristine (P0);
      - `clone` carries `fix-CR-01.patch` (P1);
      - `clone-p2` carries `fix-CR-02.patch` (P2);
      - `clone-both` carries both patches, for lint and the cross-patch runs.
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set `PLUMBRULE_HOST_GATE_LOCK` to the private lock, and had a fresh `TMPDIR` under the session scratchpad (`run.sh`).
    - The fixture is the shipped `tests.test_terminal_owner.TerminalOwnerTests` repository with a synthetic two-round history on top (`probes/probe_v127.py`). It is a temporary Git repository, and no test reads another repository.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.37

## Summary

**The terminal checks that one writer union reproduces every byte changed since the cycle's first wave base. Its collections come from a hand-written list, and it derives only the tail after the newest integration head.**
- `collection_reaches` → `validate_writer_provenance(admitted_head=HEAD)` takes the oldest common receipt base (round 1 wave 1, `80b286aa`). It requires `diff(base, HEAD)` to equal the union of `actual_changed_paths`, blob for blob.
- `launch` adds one gap, `orchestrator:terminal-gap`, and only from the newest integration head to HEAD, and only when that range is lifecycle-only.
- Every range between two collections must therefore already be in the list:
  - a round's inter-wave integration commits;
  - each round's launch-verify `collect-final.json`;
  - each round's verification report, O(n) rows, decisions and replan guide.
- No reference, skill or `--help` names that set. The only example is `"collected": ["/absolute/current-writer-collection.json"]`.
- launch-outcome already derives exactly these ranges with `_outcome_collections_with_gaps` (v30 CR-01). The terminal keeps a second, narrower copy.

**Two findings, two root causes.**
- **CR-01 (⚠️ med.).** It deletes the terminal's private trailing-gap block and calls launch-outcome's deriver. The deriver runs only when the given set does not already reach HEAD.
  - A lifecycle-only range between rounds is then derived, and a product range is refused with its paths named.
  - The rerun trap goes with it: today a refused launch leaves `<ctx>.gap-collection.json` behind, and every rerun of the same context refuses.
  - Size: `tools/terminal_owner.py` +38/−35.
- **CR-02 (💡 low).** The union refusal names its paths on both sides, capped at 10, as its siblings already do. Size: `tools/worker_terminal_record.py` +20/−4.
- Neither fits the inline bound. Both take P1 under a G-64 admission, or the full route.

**The consumer can attest the stall on 16.12.37 with no fabricated capture** (Q5). It needs a fresh context path and the five launch-verify finals. It also needs round 1's own inter-wave gap collections and one `round_evidence.py gap` per inter-round range. No operator act such as `capture --unadmitted` is needed. Passing only the five finals does **not** make the union whole.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/terminal_owner.py` `launch`: the collection block from `collected_head = wave_driver._collection_reached_head(…)` to `round_evidence.admitted_probe(root, collected, head)`, which derives one `orchestrator:terminal-gap` from the newest integration head to HEAD and nothing between collections; and `collect`'s singular `gap_collection` binding. Test home: `tests/test_terminal_owner_2.py` | **Paid now by the consumer, and by every multi-round terminal.** On the synthetic two-round fixture (P0, `test.log` §2), round 1 is wave writer → launch-verify final over the report commit → verification report. Round 2 starts at an orchestrator integration commit. Three readings: (1) waves only, (2) waves plus both finals, and (3) the lifecycle-only variant, where round 2 starts at the verification report itself. All three refuse with the bare "round close blocked: admitted tree changed paths differ from terminal writer union". Only a hand `round_evidence.py gap` over the range between rounds admits the set. **Every rerun of the same context then refuses** with "terminal owner: gap collection already exists: …/context.gap-collection.json", because the refused launch wrote that file before `admitted_probe` refused (§2, `rerun`). A writer-only collection (a cross-wave repair's `collect`) ahead of the newest integration head refuses with "WAVE_DRIVER_VERIFY: --collection writer head <W1> does not descend from <R2>" (§4, F2). launch-outcome closed the same class for the closing outcome on 2026-10-28 (`c765c208`); the terminal kept its own trailing-only copy | **Nothing a reader relies on.** The given set is probed first and is admitted unchanged when it reaches HEAD, so complete hand lists, the abort-recovery replacement and every shipped terminal fixture keep working (§5: `test_terminal_owner` 47, `test_terminal_owner_2` 9, `test_terminal_owner_3` 43, `test_terminal_abort_recovery` 13, `test_terminal_effect_gate` 14, `test_terminal_effect_branch` 9, `test_round_close_outcome_recovery_2` 3, all OK). Only on that refusal does launch-outcome's deriver run, over the collections that carry an integration receipt. It admits a lifecycle-only or landed/inline-repair range, and refuses any other range by its paths ("WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: …"); a product tail is refused by name where 16.12.37 said only "differ". Unbound gaps beside the context are deleted before deriving, because they are residue of a launch refused before its context was written. A 16.12.37 context's singular `gap_collection` is still checked at `collect`. **Narrowed:** a set that fails the first probe and is not one ancestry line (sibling runs with equal bases) now gets launch-outcome's ordering refusal, as its closing outcome already does | **For the trailing gap, kept and reused:** v22 CR-06 (`c22609f6`). **For a between-rounds derivation, kept and reused:** v30 CR-01 (`c765c208`) and v37 CR-02 (inline-repair commits). **For the terminal having no between-collections derivation: none.** v22 measured only tails; `git log -S'orchestrator:terminal-gap'` returns only `c22609f6` | **Survivor: `_outcome_collections_with_gaps`.** In `launch`, delete the trailing-gap block (`collected_head`, `lifecycle_apart`, the one `gap_collection` call and the singular binding). Probe the given set; on refusal, derive with `wave_driver._outcome_collections_with_gaps(root, <collections with an integration receipt>, head, guide, 0, <ctx>.gap-collections)` and bind each gap as `gap_collections` `{path, sha256}`. Before deriving, remove unbound residue in that directory. `collect` checks every bound gap, both keys. `fix-CR-01.patch` numstat: `38 35` `tools/terminal_owner.py`; `12 5` `tests/test_terminal_owner.py` (the three existing gap pins read the list key and the named product-tail refusal); `208 1` `tests/test_terminal_owner_2.py` (new `MultiRoundTerminalCollectionTests`, five tests). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file", and for the code file alone "… by more than 3 added or removed lines". Route: P1 (`--commit-index --targeted-gate`) under a G-64 admission (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`), or the full route |
| CR-02 | 6 | 💡 low | `tools/worker_terminal_record.py` `_writer_provenance`: `raise WorkerReceiptError(["admitted tree changed paths differ from terminal writer union"])`. Test home: `tests/test_worker_terminal_record.py` | **Paid on every refusal, by every caller** (`collect`, `admitted-state`, launch-verify, launch-outcome, the terminal and recovery). The comparison holds both sets and prints neither. The consumer needed a coordinator to open eight collections and diff 263 paths by hand to find the 7 the union lacked. Its siblings name both sides: `collect_receipts`' "global changed-path set differs …: global-only=[…], worker-only=[…]" and the integration declaration's "paths without reasons: […]; reasons without --integration-path: […]". v125 CR-03 repaired the same shape in `package_surfaces`. On P2 the synthetic refusals read, for example, "… union: only in the admitted tree (2): app/r1_integration.txt, docs/impl-guides/r1-verify-note.md; only in the writer union (0): none" (§3) | **Nothing.** The same comparison, the same refusal and the same prefix. Regex and `assertIn` pins pass unchanged (`RoundEvidenceTests` ×3, `IntegrationCaptureFreshnessContractTests`, `test_terminal_owner`). Seven exact-equality pins move to the new text: `NetZeroWriterUnionTests` ×5, `CommittedReportAdmissionTests.test_every_other_defect_survives_the_committed_context` and `TerminalAbortRecoveryTests.test_documentation_head_advance_requires_and_accepts_fresh_integration`. Each now names its own paths, for example "only in the writer union (1): extra.txt" | **For naming nothing: none.** `3bb6811b`'s message is silent. **For naming both sides:** the two siblings above and v125 CR-03 | **Survivor: the comparison.** Compute `tree_only = sorted(changed - union)` and `union_only` (union paths whose admitted blob no writer produced). Name both, each as `(count): first 10, +N more` (`REFUSED_PATH_SAMPLE`, `_path_sample`). `fix-CR-02.patch` numstat: `20 4` `tools/worker_terminal_record.py`; `57 5` `tests/test_worker_terminal_record.py` (new `UnionRefusalNamesBothSidesTests` plus five pins); `5 1` `tests/test_protected_runtime_record.py`; `3 1` `tests/test_terminal_abort_recovery.py`. **Inline fit: no** (same two `inline_repair_bound` refusals). Route: P1 under G-64, or the full route; it can ride with CR-01 |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v127.md#CR-01` | whether a two-round terminal, given each round's wave collection and launch-verify final, derives the lifecycle-only range between rounds; refuses a product range by its paths; admits that range once captured; counts a writer-only collection; and leaves no residue a rerun trips on | From the repository root run `python3 -m unittest tests.test_terminal_owner_2.MultiRoundTerminalCollectionTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on the refusal or sentinel text and the derived gap names | `FAILED (errors=1)` at `99345bea`, where the class is absent (F0). With the test hunks alone it is `FAILED (failures=5)` (F2): the lifecycle-only and writer-only variants refuse, the product variant gets the bare union line, and the rerun gets "gap collection already exists". With `fix-CR-01.patch` it is `OK` (F1) |
| `docs/audits/pragmatic-review-report-v127.md#CR-02` | whether the union refusal names the admitted-tree-only paths with their count, capped at ten with the remainder counted, and the writer-union-only side | From the repository root run `python3 -m unittest tests.test_worker_terminal_record.UnionRefusalNamesBothSidesTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on the whole exception text | `FAILED (errors=1)` at `99345bea`, where the class is absent (F0). With the test hunk alone it is `FAILED (failures=1)`, because the message is the bare line (F2). With `fix-CR-02.patch` it is `OK` (F1) |

## Questions answered

1. **(a) Where the check lives, and what it expects.**
   - **The check.**
     - `round_close.py terminal` → `terminal_owner.launch`.
     - After `_subject` (the resume) and the output check, `launch` loads `spec["collected"]`, adds the trailing gap, and calls `round_evidence.admitted_probe(root, collected, head)`.
     - That calls `collection_reaches(merge_collections(collected), head)` → `worker_terminal_record.validate_writer_provenance(…, admitted_head=head)`.
     - The refusal is `_writer_provenance`'s `changed - union or any(after.get(path) not in produced[path] …)`. `main` prefixes it with "round close blocked: ".
     - `collect` re-reads the same union (`collection_reaches`) to build the owner's admitted state. The recovery path re-probes the replacement's list (`terminal_recovery.py`).
   - **What it expects for a multi-round, multi-wave cycle.**
     - The base is the oldest receipt base, here round 1 wave 1, `80b286aa`.
     - Every path in `diff(base, HEAD)` must be in some receipt's `actual_changed_paths`, with the HEAD blob among the produced blobs.
     - With launch-verify's `integration_base` equal to the last collection's head, that means:
       - every wave's `collect.json` (writers plus the wave integration capture);
       - every **inter-wave range** that no wave covers, which in round 1 held `a50bba48` and `c3f1a47b`. launch-verify's merge step captures it as `<out>/integration-collections/collection-between-collections-<k>.json`, owner `orchestrator:launch-verify-gap-<k>`. `collect-final.json` does not hold it.
       - every round's `collect-final.json`, the integration-final capture from the last collection's head to the verify head. It carries the implementation report commit.
       - every **inter-round range**, from a round's verify head to the next round's first wave base. It holds the verification report, the O(n) row and snapshot, decision reports, any replan guide and the reservation. **No tool writes a collection for it.**
       - the tail after the newest integration head. Only this range is derived, and only when it is lifecycle-only.
     - A launch-verify `merged-collection.json` already unions one round's waves, inter-wave gaps and final. It may stand for that round's files, but never beside them, because `merge_collections` refuses a repeated owner.
   - **What documents it: nothing names the set.**
     - `references/prototype-delivery-phase-machine.md` says only "Obtain writer collections through the existing runtime procedures". Its context example is `"collected": ["/absolute/current-writer-collection.json"]` (the `### Public terminal-owner driver` block).
     - `review-cycle/SKILL.md` points there twice ("The protected terminal is an optional attestation …"; "An attestation, when requested, follows …").
     - `terminal --help` lists `--context` with no help text.
     - `references/runtime-execution.md` describes merging every wave's collection for one verifier, never for a terminal across rounds.
     - The only multi-collection instruction is resume's outcome `next_action`, "`--collection <each close-round collect.json of --guide's own waves> --collection <launch-verify collect-final.json>`". That covers one guide's waves, and it goes to launch-outcome, which derives the rest.
   - **The relay, read against this.**
     - `integration_declaration` is the `--integration-path` list an integration capture declares. The union reads only `actual_changed_paths`, so "U = actual ∪ integration_declaration" is not a reading the toolkit makes. The 7 paths stay uncovered until a capture spans `a50bba48` and `c3f1a47b`.
     - The relay compared only non-lifecycle paths. The inter-round ranges also leave lifecycle paths uncovered: the verification reports of rounds 1–4, O(1)–O(6) snapshots, and the D-15/D-16 reports and the replan guide (`test.log` §1, 21 lifecycle path entries over the four ranges).
     - **So passing the five `collect-final.json` files does not make the union whole.** They add each round's report commit. The round-1 inter-wave integration ranges still need round 1's `collection-between-collections-*.json`, or a capture of their own. The four inter-round ranges need one `gap` each.
2. **(b) Synthetic reproduction** (`probes/probe_v127.py`; `test.log` §2–§4).
   - **History** on the shipped fixture's HEAD `H0`: `W1` writer `app/r1_writer.txt` → `R1` report `docs/impl-guides/r1-impl-note.md` → `V1` verification `…/r1-verify-note.md` → `I1` orchestrator integration `app/r1_integration.txt` → `W2` writer `app/r2_writer.txt` → `R2` report → `STOP` post-stop lifecycle note = HEAD.
   - **Collections.** C1 is a wave (writer `H0→W1` plus an integration no-op at W1), F1 a launch-verify final (`W1→R1`), C2 a wave (writer `I1→W2` plus a no-op at W2), and F2 a final (`W2→R2`). G is `round_evidence.gap_collection(R1→I1)`. A sentinel replaces `admit_capability`, the step after the collection admission.
   - **P0 (16.12.37):**
     - waves only → `exit 1`, "round close blocked: admitted tree changed paths differ from terminal writer union";
     - waves + finals → the same line;
     - **full set (+G) → passes to the sentinel** (the passing control);
     - lifecycle-only between rounds (no I1; waves + finals) → the same bare line.
     - Every **rerun** of the same context → "round close blocked: terminal owner: gap collection already exists: <tmp>/context.gap-collection.json".
   - **The refusal names no path.** On P2 (CR-02 alone) the same four reads give:
     - "… only in the admitted tree (3): app/r1_integration.txt, docs/impl-guides/r1-impl-note.md, docs/impl-guides/r1-verify-note.md; only in the writer union (0): none";
     - "(2): app/r1_integration.txt, docs/impl-guides/r1-verify-note.md";
     - the sentinel;
     - "(1): docs/impl-guides/r1-verify-note.md".
   - **P1 (CR-01):**
     - waves only and waves + finals → "round close blocked: WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: app/r1_integration.txt";
     - full set → the sentinel;
     - lifecycle-only → **the sentinel**, with gaps `collection-outcome-gap-2.json` (R1→V1) and `-5.json` (R2→STOP) derived;
     - every rerun → the same result as its first run.
3. **(c) The smallest central repair: CR-01 plus CR-02, and derivation over documentation.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. Every multi-round terminal needs a hand list, plus one hand `gap` per inter-round range, found by reading collection files; a refused first launch poisons its context | keeps every refusal | refused |
   | D1: document the set (a paragraph under `### Public terminal-owner driver` naming the five kinds and the `gap` command) | an estimated 12 lines of prose, and the operator still computes 4 + k ranges per cycle by hand | changes no behaviour; the rerun trap and the bare refusal stay | rejected: an addition that keeps the hand work |
   | **D2 = CR-01**: reuse launch-outcome's deriver after a failed probe | `38 35` in `tools/terminal_owner.py`, 0 contract lines, 0 state | lifecycle-only and landed ranges derived; a product range named; complete lists unchanged | proposed |
   | D3: derive the set from the ledger and run records (find every `collect.json`, `collect-final.json` and `integration-collections/` under the records root) | a new discovery reader over the run-records layout, plus a records-root input to the context | turns the list into discovery, which `CLAUDE.md` refuses ("Discovery may suggest candidates but does not manufacture identity") | rejected |
   | **D4 = CR-02**: name both sides of the union refusal, capped | `20 4` in `tools/worker_terminal_record.py`; seven exact pins re-read their own paths | the same comparison and prefix | proposed |

   With D2 the terminal still needs each round's waves and final (and a round's inter-wave gaps where a product commit sits between waves), but never a hand `gap` for a lifecycle-only range. Every refusal it still gives names the paths that are missing.
4. **(d) Stopped cycle at a moved HEAD: keep binding HEAD.**

   | Option | Price | Verdict |
   |---|---|---|
   | E0: keep binding HEAD; attest in a worktree detached at the stop's lifecycle-only tip (here `62160107`), then cherry-pick the ledger commit onto the branch | 1 `git worktree add --detach`, 0 cherry-picks in when the tip is already the stop's (as here), 1 cherry-pick out of a one-file `docs/impl-guides/` commit. With CR-01 no hand gap is needed for the post-stop decision commits. The terminal's `ledger_commit` names the detached commit, which is byte-identical to the picked one | proposed (no change) |
   | E1: bind the stop's tree (the stopping row's commit plus lifecycle-only later commits) in place of HEAD | Where another cycle's commits interleave (`8083b317` here), that tree is not any commit. A new admission head ≠ checkout: `admitted_probe` refuses "admitted head … is not the checkout's HEAD" by design. `collection_reaches`, the owner's source tuple (it reads the checkout) and the frozen v1 terminal attestation would each need a second head. By estimate that is over 100 lines across those 4 readers plus a frozen-contract change, the kind of change v122 refused for its B2 | rejected |

   The cost E0 adds is three Git commands. It exists only when another cycle moves the branch, and v122 and v123 recorded it as the Asystent route. E1 would make the protected owner attest a tree it cannot read.
5. **(e) The consumer's route on 16.12.37** (no fabricated capture; every collection is a real capture of committed bytes). All commands run from the linked worktree detached at `62160107`, with `<tk>` the resolved toolkit and every output outside the worktree.
   1. **Use a new context path.** The refused run very likely left `<ctx-stem>.gap-collection.json` and `capture-<ctx-stem>.gap-collection.json` beside the old context. Any rerun of it refuses with "gap collection already exists".
   2. **`collected` =**
      - the 8 wave `collect.json`;
      - the 5 launch-verify `collect-final.json` (tm-w4, tm2-w3, tm3-w1, tm4-w1, tm5-w1);
      - round 1's `<tm-w4 run>/launch-verify/integration-collections/collection-between-collections-*.json`. These hold `a50bba48` and `c3f1a47b`, and they bound round 1's own protected verification.
      - A round's `merged-collection.json` may replace that round's files, never sit beside them.
   3. **One gap per inter-round range**, from round N's `collect-final.json` integration receipt `final_head` (inferred: `80f2ffba`, `48cf868a`, `a6c6ca26`, `88e3159f`, the implementation-report commits) to round N+1's first wave base (`4f54525d`, `8a6aa86c`, `1a551905`, `8da73bbe`):

      ```text
      python3 <tk>/tools/round_evidence.py gap --root . \
        --guide docs/impl-guides/operator-findings-20261127-1332-design-token-migration-impl-guide-20261127-1640.md \
        --wave 0 --base <round N final_head> --head <round N+1 first base> \
        --owner orchestrator:terminal-hand-gap-<N>-<head12> --output <outside>/gaps/collection-terminal-hand-gap-<N>.json
      ```

      - Use the **first** guide. The replan guide does not exist at heads before `76b66b80`, and `gap_collection` reads the guide at `--head`.
      - The round 2→3 range carries `docs/conventions.md` (`98632896`, landed by D-16). `gap` captures it; it does not judge it.
   4. **If round 1's `integration-collections/` files are absent**, make the same `gap` over each round-1 inter-wave range that holds `a50bba48` (tm-w1's reached head → `312460ba`) and `c3f1a47b` (tm-w3's reached head → `6d052866`). These are orchestrator integration commits (D-09, D-07), so a gap collection is the evidence launch-verify itself makes for them. **No operator act is needed**, such as `capture --unadmitted`. That route recovers a card whose writer launch was not admitted, under a committed operator act (`references/implementation-report-authorship.md`). These are integration commits with no card of their own.
   5. **The tail after round 5's final** (`6b70cc27..62160107`, 5 lifecycle paths) is derived by the shipped terminal itself.
   6. **Launch:** `python3 <tk>/tools/round_close.py terminal --context <new ctx> --timeout 60`, then `--collect`.
   7. **Bring the ledger onto `claude/nop-figma-parity-20261102`** (now `8083b317`) with one cherry-pick of the terminal's ledger commit. It is a new `docs/impl-guides/…-ledger-20261128-2006.md`.

   - **Not measured on the consumer.** Each `final_head` and reached head above is inferred from commit subjects. The coordinator should read them from the collections before running `gap`.
   - **If a refusal persists**, P2's message would name the remaining paths. On 16.12.37 the coordinator can name them the same way the relay did: diff each range's `git diff --name-only` against the union.
   - **With CR-01 shipped**, steps 3 and 5 disappear. Step 4 stays only when round 1's own `integration-collections/` are not passed.
6. **(f) The pins.**
   - **CR-01**, `tests.test_terminal_owner_2.MultiRoundTerminalCollectionTests` (all new):
     - `test_the_lifecycle_range_between_rounds_is_derived` (sentinel; gaps `collection-outcome-gap-2.json`, `-5.json`);
     - `test_a_product_range_between_rounds_is_refused_by_its_paths` (the exact WAVE_DRIVER_OUTCOME line, no gap file);
     - `test_a_capture_of_that_range_admits_the_cycle` (sentinel; only the trailing gap `-6`);
     - `test_a_collection_without_an_integration_receipt_still_counts` (sentinel; gaps `-1`, `-4`);
     - `test_a_refused_launch_leaves_no_residue_a_rerun_trips_on` (three launches, each the sentinel).
   - **Changed in `tests.test_terminal_owner.TerminalOwnerTests`:**
     - `test_terminal_launch_collects_a_lifecycle_only_tail` (the `gap_collections` list);
     - `test_terminal_launch_still_refuses_a_product_tail` (the exact named refusal, no gap file);
     - `test_terminal_collect_refuses_a_gap_collection_changed_after_launch` (the list key).
   - **CR-02**, `tests.test_worker_terminal_record.UnionRefusalNamesBothSidesTests.test_paths_only_in_the_admitted_tree_are_named_and_capped` (new). It gives 12 tree-only paths: the first 10, then ", +2 more", then "(0): none".
   - **Changed to the exact new text:**
     - `NetZeroWriterUnionTests`: `test_dropping_the_repair_receipt_refuses_the_same_net_zero_history`, `test_unattributed_commit_refuses_with_the_union_message`, `test_unread_recorded_writers_do_not_excuse_net_zero_paths`, `test_dropped_union_path_without_a_restoring_writer_refuses` and `test_restoring_writer_with_a_third_value_does_not_excuse_the_path`;
     - `tests.test_protected_runtime_record.CommittedReportAdmissionTests.test_every_other_defect_survives_the_committed_context`;
     - `tests.test_terminal_abort_recovery.TerminalAbortRecoveryTests.test_documentation_head_advance_requires_and_accepts_fresh_integration`.
   - **Mutations** (`test.log` §6, each alone on P1, then restored):
     - M2 drops the residue removal, and the rerun pin reddens.
     - M3 hands every collection to the deriver, and the writer-only pin reddens with "has no readable base or head".
     - M4 derives before probing, and the abort-recovery replacement errors on its writer-only collection.
     - Reverting the code (F2) reddens all five.

## Readings

- **Probes** (`test.log` §2–§4): P0 `probes/out/p0.masked.txt`, P1 `probes/out/p1.txt`, P2 `probes/out/p2.txt`.
- **F0/F2/F1** (§4): see `## Expected effects`.
- **Targeted tests** (§5; one process and a fresh `TMPDIR` per module).
  - **P1:** `tests.test_terminal_owner` 47, `tests.test_terminal_owner_2` 8, `tests.test_terminal_owner_3` 43, `tests.test_terminal_abort_recovery` 13, `tests.test_terminal_effect_gate` 14, `tests.test_terminal_effect_branch` 9 and `tests.test_round_close_outcome_recovery_2` 3. All OK.
  - Those runs preceded a format-only change to one statement in `collect` and the fifth (test-only) pin. The final patch was rerun on `tests.test_terminal_owner_2` (9, OK) and under both patches.
  - **P2:** `tests.test_worker_terminal_record` 75 and `tests.test_protected_runtime_record.CommittedReportAdmissionTests` (79 together). Then the three regex-pinned `RoundEvidenceTests` tests, `tests.test_runtime_execution_contract.IntegrationCaptureFreshnessContractTests` and `tests.test_terminal_abort_recovery` (17 together). All OK.
  - **Both patches:** `tests.test_worker_terminal_record` 75, `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10, `tests.test_terminal_owner_2` 9, `tests.test_terminal_abort_recovery` 13 and `tests.test_terminal_owner` 47. All OK.
  - **Not run:** the whole-tree runner (brief) and `tests.test_terminal_bootstrap_sandbox`, which starts the real `claude` CLI.
- **Lint** (both patches, §7): `ruff format --check .` ("330 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 54 source files"). All exit 0.
- **Bound** (`probes/bound.py`, §8): see each row's inline fit.
- **Patches** (§8): each passes `git apply --check` alone and together in `clone-f0` at the reviewed commit.
- **Gate** (§10): CR-01 was reverted from `clone` before the gate, so the clone holds only this report, staged by exact path.

## What was not done

- **No consumer content was read, and no consumer command beyond the four metadata forms was run.**
  - Reached heads and `final_head`s in Q5 are inferred from commit subjects.
  - Whether round 1's `integration-collections/` and `merged-collection.json` exist was not read.
  - The relay's 7-path figure compares paths, not blobs.
- **The terminal past the collection admission.** A sentinel replaced `admit_capability`, so no owner was launched (no sessions). The shipped terminal modules cover the launch and collect paths under P1.
- **`tests.test_terminal_bootstrap_sandbox`** (a real CLI start) and **the whole-tree runner** were not run.

## Open operator questions

1. **Should CR-01 and CR-02 ship together as a 16.12.38 hotfix through P1 under a G-64 admission, or through the full route?** Neither fits the inline bound.
2. **Should the consumer run Q5 now on 16.12.37, or wait for CR-01?** Q5 needs 4 to 6 hand `gap` calls. CR-01 removes the 4 lifecycle-only ones.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The whole-cycle union check from the first wave base | one tree diff per admission | it is what caught the uncaptured round-1 integration commits. A narrower base would let them enter the attestation unowned | v9 (`115918`), v10, v15 |
| Binding the terminal to the checkout HEAD | the E0 worktree route when another cycle moves the branch | the owner reads the checkout it attests | Q4 |
| launch-outcome's refusal of an unadmitted product range | one message | CR-01 reuses it; it names the paths | v37 CR-02 |
| The hand-written `collected` list | operator assembly | discovery over run records is refused by `CLAUDE.md`; CR-01 removes only the derivable ranges | Q3 D3 |

## Additive recommendations found and dropped

- **D1, a documentation paragraph naming the collection kinds.** It is an addition, and CR-01 makes most of it unnecessary.
- **D3, discovering collections from the run records.** That would be a new reader, and `CLAUDE.md` refuses discovery as identity.
- **Head-qualifying `orchestrator:launch-verify-gap-<k>` owners.** They collide only if two rounds' inter-wave gap files are passed together. Not measured here.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `99345bea936023ddee982b97c8547f59be78d7d8`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v127.md`
