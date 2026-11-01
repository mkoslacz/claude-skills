# Pragmatic Review — v40

## Review moment
- **Date:** 2026-11-01 21:39:03
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 127c6a3645a8113c41bcfa8545d339c4f60fa6f1 — tests: re-pin review-cycle's legacy example fingerprint after the divergent-ledger move [IMPL-9]
- **Scope:** `tools/evidence_retention.py` `classify`, `list` and the new `sweep` (16.11.0 `IMPL-3` and `IMPL-5`), plus the `### Work root sweep` step of `session-wrap-up/SKILL.md`. The scope covers two operator questions of 2026-11-01. The first is why one classification takes 20 minutes or more. The second is the complaint "nie dość że zapchałeś dysk to jeszcze to trwa dwie godziny": which retention rule keeps bytes that no decision needs.
- **Lens note:** `CR-01` to `CR-04` delete work that changes no keep or remove decision. `CR-05` adds one keep condition. It is carried as a finding because the operator asked for the minimum rule change, and measurement shows that the existing rule can already free a clone that a kept clone borrows its objects from.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.10.0

## Summary

**Measured time.** On this host, the following runs were measured on 2026-11-01:

| Run | Wall time |
|---|---|
| `list --repo` over the four default roots (20:08 to 20:31) | 23 min |
| dry `sweep` (20:31:11 to 21:23:40) | 52 min 29 s |
| `sweep --apply` (classifies again) | still running at 21:43 |

`/session-wrap-up` runs list, then dry sweep, then apply, so one wrap-up costs about two hours.

**Where the time goes.** A cProfile of unpatched `classify` was run on a fixture: 8 closed runs and 32 checkouts of this repository (about 2,450 files each, the size of a real toolkit clone), with a frozen 61,711-row `lsof` table. It took 1,089.0 s:
- 524.5 s (48.2%) went to 3,080 `git for-each-ref --contains` subprocesses, one for each tag a clone copied from its source;
- 515.7 s (47.4%) went to 493,688 `_under` calls, one per run per open-handle path;
- byte walks took 1.2% and `git status` 1.8%, so the brief's hypothesis that these dominate is refuted.

**The patch.** `CR-01` to `CR-03` were prototyped and `CR-05` added. The same fixture then classifies in 36.6 s (29.7x faster), and a dry sweep takes 39.3 s. What remains costs roughly the same amount per checkout, mostly `git status`, which the dirty-checkout safety rule needs.

**Where the bytes are.** A read-only probe of the 265 checkouts under the roots attributes their 20.7 GB (`du -sk`) as follows:

| Kept by | Bytes |
|---|---|
| Regenerable checkouts in runs whose state file lacks the closed marker | 8.17 GB |
| Dirty checkouts | 4.08 GB |
| Already removable | 3.17 GB |
| Regenerable checkouts in runs with no state file | 1.97 GB |
| Checkouts no ref of their source contains | 1.84 GB |
| Regenerable checkouts cited by their own root path | 1.28 GB |
| Checkouts with no source | 0.18 GB |

- The 8.17 GB under a missing closed marker includes 2.80 GB in the running `c21`.
- No citation rule keeps a regenerable checkout that a decision does not need. A root citation is how the published gate's frozen asystent clone is pinned (see `## Priced and kept`), so the honest rule change frees nothing new.
- The largest further cut is an operator act, not a rule: close the released `c17` and `c19` cycles and `prune` them. That would free 3.31 GB.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | ❌ crit. | `tools/evidence_retention.py` `_under` and its two callers: `classify`'s `any(_under(path, run) for path in handles)` per run, and `sweep`'s per-registered-worktree `any(_under(handle, checkout_path) …)` | **Cost per classification.** `_under` builds two `Path`s per pair and calls `relative_to`, which walks `parents` on Python 3.14. One unheld run against the live 61,711-row table costs 11.35 s (184 µs per handle at load 7). With 44 runs, every classification spends about 8.3 min here.<br><br>**Cost in `sweep`.** `sweep` repeats the scan once per registered worktree of `--repo` (73 today), which is most of the 29 extra minutes the dry sweep took over `list`.<br><br>**Fixture reading.** cProfile shows 493,688 calls for 515.7 s of 1,089.0 s. | Nothing. The rule stays the same lexical test on absolute path components. An unreadable table still keeps every run and every worktree. | The `open-handle` rule itself (`docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02`, E-06: writers held files open in a deleted run). Nothing records why the rule must be evaluated per pair. `git log -S "_under(" -- tools/evidence_retention.py` returns only the commit that introduced it. | Delete `_under`. Parse the table once into the set of every directory-prefix tuple of every absolute handle path (`_held`), and test `run.parts in held` and `checkout_path.parts in held`. |
| CR-02 | 8 | ❌ crit. | `tools/evidence_retention.py` `_checkout_info`, the clone branch's loop: one `for-each-ref --count=1 --contains <oid>` in the source per local ref of the clone | **Real roots.** A `git clone --shared` of this repository copies 126 tags, so every clean toolkit clone costs 128 subprocesses. Across 182 clean clones the code runs about 15,354 containment subprocesses per classification, and only 83 of the local refs differ from a source ref tip (read-only probe of 15,172 refs).<br><br>**Fixture reading.** 3,080 calls took 524.5 s (48.2%) under load. | Nothing. A ref whose object is the tip of a ref in the source is contained by that ref. Only non-tip objects still need the query. The local-only commit, local-only tag and patch-equivalent cases keep their reasons. | The rule text in `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02`: "a commit that no ref of that source contains (its HEAD and, for a clone, its local refs outside `refs/remotes/`)". It records what to decide, not one subprocess per ref. | Read the source's ref tips once with `for-each-ref --format=%(objectname)`. Drop the objects that are tips. Deduplicate the rest, so `HEAD` equal to `main` costs one query. |
| CR-03 | 8 | ⚠️ med. | `tools/evidence_retention.py`: `_checkout_info`'s `regular_bytes(checkout)`, and `classify`'s `regular_bytes(run)`, which walks every checkout a second time | **Unused sizes in `sweep`.** `sweep`'s `kept` rows carry no bytes, and only removed items print a size. Even so, every kept run and checkout is walked file by file, about 2,450 files per toolkit clone. Today the sweep removes 29 of 265 checkouts, so it measures the other 236 checkouts and all 44 runs for nothing.<br><br>**Fixture reading.** After `CR-01` and `CR-02`, the walks are 6.19 s of 36.63 s (16.9%) of `classify`. | Nothing. `list` keeps its sizes because they are its display. `sweep` and `prune` still report each removed item's bytes, measured before removal. | none for walking kept items in `sweep`. `IMPL-5` says "classify runs as `list` does", which concerns the reasons, and keeps them unchanged. | `classify(…, sizes=False)` in `sweep`. Then measure `regular_bytes` only for the removal plan's items. |
| CR-04 | 7 | ⚠️ med. | `session-wrap-up/SKILL.md` `### Work root sweep`, the line `python3 <resolved-toolkit>/tools/evidence_retention.py list --repo <primary checkout>` before the dry and applied sweep | **A third classification.** One wrap-up classifies the roots three times. The `list` pass cost 23 min today, and it costs about 4 to 5 min after `CR-01` and `CR-02` (projected from the fixture).<br><br>**What the wrap-up uses.** Its summary reports only `Work root sweep: [N removed, N kept]`. The dry sweep already prints every removal with its reason and every kept run with its reasons. | Only `tests/test_lightweight_contract.py`'s ordering reader, which indexes `evidence_retention.py list` before the dry sweep (line 1360). That reader drops the `list` index. | none measured. `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md#IMPL-5` "What to do" 2 prescribes `list` first. That is a planning choice, not a recorded failure. | Delete the `list` line, so the wrap-up runs the dry sweep and then `--apply`. `session-wrap-up/SKILL.md` is on the mandatory path, so the commit re-records the context figures, per the `CLAUDE.md` gotcha. |
| CR-05 | 4 | ⚠️ med. | `tools/evidence_retention.py` `classify`: a regenerable, uncited checkout of a closed run is listed under `prunable` even when another checkout names it as its source | **Measured on `list.json` of 2026-11-01.** `booking-record-20261027/verify-r1/target` and `verify-r2/target` (41 MB each) are prunable. Four dirty clones borrow their objects through `.git/objects/info/alternates` and are kept by the dirty rule:<br>- `verify-r1/verifier/rehearsal`;<br>- `diffread-cc8c4f4`;<br>- `diffread-357175d`;<br>- `verify-r2/verifier/rehearsal`.<br><br>Each borrower holds only 1 to 4 own object files. `prune --apply` would therefore leave four kept checkouts unable to read their own HEAD.<br><br>`sweep` from this repository is unaffected today only because `booking-record` is `unattributed`. 12 sources would be exposed under any loosened citation rule.<br><br>**Run by run under this rule.**<br>- `c20` loses 22 checkouts (1.81 GB) and `c18` loses 7 (0.52 GB), the same as today.<br>- `booking-record` loses 4 checkouts (0.58 GB, `prune` only) instead of 6.<br>- `br1-w1`, `br1-w1b`, `br1-w2` and `br2-w1c` lose 0.04 GB each (`prune` only).<br>- Nothing else changes. | Nothing removable that nothing borrows. A run whose borrowers all go stays prunable whole. | the dirty-checkout rule of `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02` ("a tracked change or an untracked, non-ignored file") that these clones are kept by | Add one condition at the end of `classify` (`_keep_borrowed`): a checkout that a surviving checkout names as its `source` is neither free nor part of a whole-run removal. Iterate until nothing changes, so a source whose borrowers are themselves removed still goes. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v40.md#CR-01` | How many times one classification iterates the process table over five runs | `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_the_process_table_is_read_once_not_once_per_run` — run from the repository root. The observable is unittest's own result line, an exact structural reading. In the v40 prototype the unpatched tool fails it with `AssertionError: 5 != 1`. | At `127c6a36`: `FAILED (errors=1)`, because the test is absent. |
| `docs/audits/pragmatic-review-report-v40.md#CR-02` | Containment subprocesses for a clean clone whose 20 tags and `main` its source holds | `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_clone_tag_the_source_holds_costs_no_containment_query` — run from the repository root. The observable is unittest's own result line, an exact structural reading. In the v40 prototype the unpatched tool fails it with `AssertionError: 22 != 0`. | At `127c6a36`: `FAILED (errors=1)`, because the test is absent. |
| `docs/audits/pragmatic-review-report-v40.md#CR-03` | Whether `sweep` walks bytes only for what it removes | `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_sweep_measures_bytes_only_for_what_it_removes` — run from the repository root. The observable is unittest's own result line, an exact structural reading. | At `127c6a36`: `FAILED (errors=1)`, because the test is absent. |
| `docs/audits/pragmatic-review-report-v40.md#CR-04` | Occurrences of `evidence_retention.py list` in `session-wrap-up/SKILL.md` | `python3 -c "import pathlib,sys;print(pathlib.Path(sys.argv[1]).read_text().count('evidence_retention.py list'))" session-wrap-up/SKILL.md` — run from the repository root. proxy: the literal substring `evidence_retention.py list` anywhere in the file; negative control: `impl-guide/SKILL.md` → 0 (executed) | At `127c6a36`: `1` |
| `docs/audits/pragmatic-review-report-v40.md#CR-05` | Whether a clone that a kept dirty clone borrows objects from stays out of `prunable` | `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_clone_another_kept_clone_borrows_from_is_never_free` — run from the repository root. The observable is unittest's own result line, an exact structural reading. | At `127c6a36`: `FAILED (errors=1)`, because the test is absent. |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| A citation of a checkout's own root path (or its `.git`) keeps a regenerable checkout | 17 checkouts, 1.28 GB in the closed runs `c18` and `c20` (`verify-target-*`, `outcome-target-*`, `launch-outcome-*/outcome/rc`, `signer-scratch/result`). Each is cited only as a measurement's cwd or clone. | **Recorded justification.** OP-02 states that "a citation names a checkout when it names the checkout's own path or a path inside it", and "frozen repro clones by … a naming citation".<br><br>**What a relaxation would lose.** The published gate's `ASYSTENT_REPRO_ROOT`, `c17-e2e-20261023/asystent-frozen-9118d6c0`, is regenerable and is pinned only by root citations in committed audits. A relaxation would make it removable as soon as `c17` closes. 11 of the 17 are also the object sources of kept dirty clones (`CR-05`). | `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02`; `git grep -n asystent-frozen-9118d6c0 HEAD` |
| `unregenerable-checkout` as measured | 73 checkouts, 6.10 GB (`du -sk`) across 14 runs. `list.json`'s figure of "14 runs / 16.83 GB" is whole-run bytes, not the checkouts' own. | **Dirty, 46 checkouts (4.08 GB).** Mostly verifier rehearsal clones holding a staged report, and negative-control clones holding a mutation.<br><br>**HEAD unreachable, 19 checkouts (1.84 GB).** Read-only `for-each-ref --contains HEAD` in each source returns no ref, for example the six litro-sym2023 `wave1-20261008-225034/worktrees/*` whose branches were deleted.<br><br>**No resolvable source, 8 checkouts (0.18 GB).**<br><br>The rule measures regenerability correctly, and dirtiness is the brief's own never-remove property. | v40 probe `diagnose.json` |
| `active-state` on released cycles | `c17-e2e-20261023` (16.7.0) holds 3.38 GB of regenerable checkouts and `c19-20261027` (16.9.0) holds 1.77 GB. Their `RESUME-*.md` files never received `Evidence status: closed`. | It is a state fact, not a rule defect. After `evidence_retention.py close`, `prune` would free 2.17 GB plus 1.14 GB. `sweep` from this repository still keeps both whole as `foreign-run`, because `c17` declares asystent-2 and `c19` declares a scratchpad consumer repository that still exists, under `IMPL-5`'s never-touch-another-repository rule. | `_declared_repositories` read-only over each run |
| `git status --porcelain=v1 --untracked-files=all` per checkout | Before the patch: 32 calls, 19.3 s (1.8%) on the fixture. After it: 14.8 to 17.1 s (38 to 47%), now the largest per-checkout cost. | It is the dirty-checkout safety rule, and no cheaper predicate proves "no tracked change and no untracked, non-ignored file". | v40 fixture profiles |
| `_held` built twice per `sweep`, once in `sweep` and once in its `classify` call | 3.6 to 4.1 s per build over 61,711 rows on the fixture | Kept in the prototype for the smallest diff. Passing the set into `classify` saves one build. | v40 `after2-sweep.prof` |

## Additive recommendations found and dropped

- Close `c17` and `c19` with `evidence_retention.py close` and then `prune` them. This is an operator act on two released cycles, not a code change.
- Measure `codex_wave.prune_writers`' share of a real sweep. It was not measured here, because a real-root sweep was running throughout this review.

## Handoff
- Source: `operator request 2026-11-01 ("nie dość że zapchałeś dysk to jeszcze to trwa dwie godziny"); 16.11.0 cycle c21 (toolkit defect found while delivering)`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`, `CR-05`
- State: `reviewed`
- Evidence: `127c6a3645a8113c41bcfa8545d339c4f60fa6f1`
- Next: admit to 16.11.0 through `/add-to-cycle` (G-64). Then `/impl-guide docs/audits/pragmatic-review-report-v40.md`, one card for `CR-01`, `CR-02`, `CR-03` and `CR-05` in `tools/evidence_retention.py`, and one for `CR-04`.
