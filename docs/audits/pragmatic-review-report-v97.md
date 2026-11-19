# Pragmatic Review — v97

## Review moment
- **Date:** 2026-11-19 21:59:36
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** c8c7f025e9b828183847a5825058e1863e4f7261 — release: 16.12.22 — resume names a committed closing outcome instead of asking to launch it
- **Scope:** nine subjects, taken under the standing G-162 route. Eight are non-blocking gaps the Spa.cz session reported after MR3 (`!1968`) reached `cycle_complete` on 16.12.22 in 2 of 5 rounds. The ninth is the coordinator's own `evidence_retention.py sweep --repo . --apply` crash on this host (exit 1, `EVIDENCE_RETENTION: [Errno 2] No such file or directory: '…/spacz_web_corp-mr4-review3-20261119/round-2/prepared/wave1-20261119-154739/close-round/final-clone/www/penzioncz/vendor/rs-plugin/images/gradient'`).
  - **Code read:** `tools/evidence_retention.py` (`regular_bytes`, `checkouts`, `classify`, `_repository_citations`, `_declared_repositories`, `_removal_plan`, `_apply_removal_plan`, `sweep`, `close`, `_mark_closed`, `main`). `tools/wave_driver.py` (`close_round`'s `clone` step, `launch_verify`'s envelope `publication` and `workspace_mode`, `launch_outcome`'s envelope, `validate_gate_overlays`). `tools/report_kit.py` (`_brief`, `_workflow_script`, `generate`). `tools/protected_workspace.py` (`_dependency_overlays`, `PROMPT_BRIDGE`). `tools/probe_runner.py` `_checkout_script_refusal`. `references/scratch_workspace.py` `run-probes --overlay`. `tools/host_gate_lock.py` module docstring and `DEFAULT_WAIT_SECONDS`. `references/implementation-report-authorship.md`, `references/managed-probe-worktrees.md`, `references/inline-repair.md`, `start-impl/SKILL.md` (repair flags). Reports v76, v94, v95, v96, `operator-findings-20261023-1908-evidence-retention-cleanup.md` (OP-02, C-01, C-03), `CHANGELOG.md`.
  - **Consumer, read only:** read-only `git` on `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp` (branches, worktree list, `git grep` of committed citations). The `spacz_web_corp-mr3-review2-20261119` and `spacz_web_corp-mr4-review3-20261119` evidence runs (`orchestrator-evidence.md`, report-kit outputs, `launch-input.json`, the verifier's `probes/run-probes.json`, close-round step files) and the legacy root's `removal-*.json` records. Clean-status reads of the three MR3 target clones used `git --no-optional-locks`. No `evidence_retention.py` call touched a real root: the consumer reading (§5) calls only `_repository_citations` against the consumer repository.
  - **Where readings ran:** one `git clone --shared` of the toolkit at `c8c7f025` under the run directory (`clone`), with the test hunk alone (§1) and with `fix.patch` (§2 to §5); a second clone (`gate`) for the staged draft. Fixtures were temporary directories. Nothing was written to the toolkit checkout, the consumer repository or any evidence directory.
  - **Not repeated** from v49 to v96: v94's subjects 2, 3 and 9 are refined below (6, 7 and 2), not re-derived; v76 settled host-owned verifier publication.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.22

## Summary

Two of the nine subjects are evidence-retention defects with field readings, and one of them destroys evidence.
`_repository_citations` reads committed citations only from `--repo`'s own `HEAD`. A consumer that runs one linked
worktree per merge request keeps each cycle's reports on that worktree's branch. A sweep from any one checkout therefore
reads every other cycle's closed run as uncited, and removes it whole. That already happened once: the 06:46Z removal on
2026-11-19 deleted `spacz_web_corp-mr1-review2-20261118` (2,088,891,085 B), which 8 committed files on
`spa-mobile-api-mr1-review2` cite. At HEAD, a sweep from the primary checkout would also treat four more closed Spa.cz
runs as uncited, MR3 among them (§5). CR-02 reads every worktree's `HEAD` in the same `git grep`. That is +2/−1, inside
the inline bound. The coordinator's sweep crash (CR-01) is a walker that treats a path that vanished mid-walk as fatal.
The cause is `close-round` re-cloning its `final-clone` while the sweep walked it. Nothing was deleted before that crash:
removal runs only after classification.

CR-03 is low: `report-kit` narrows the signer's card list only from an attempt context, so an ordinary `--cards` repair
brief lists every card. The other six subjects have no toolkit defect behind them. Four are by design (1, 6, 7, 8), one
is consumer shell usage (5), and one is a route that is already documented (4). Subject 2 is a launch-cwd mismatch with
no measured failure.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 2 | ⚠️ med. | `tools/evidence_retention.py` `checkouts` and `_declared_repositories`. Each has an `os.walk(run, followlinks=False, onerror=fail)` whose local `fail` is `raise error`. Test home: `tests/test_evidence_retention.py` `EvidenceRetentionTests` | **A whole sweep, and every later step of `/session-wrap-up`, ends because one directory of a live run disappeared.** Measured on this host on 2026-11-19 (`c30-next-20261116/sweep4-apply.err`, 20:04). The path belongs to MR4's `close-round` run 3, whose `clone` step began at 20:04 with `shutil.rmtree(clone)` of the previous `final-clone` and re-cloned it (`07-clone.err` 20:05; the directory exists again now, dated 20:04). `rmtree` may unlink `final-clone/.git` before `www/`. Once it has, both walkers stop treating the directory as a checkout, descend into it, and the next `scandir` of a vanished child goes to `onerror`, which raises. Reproduced exactly: a fixture deletes a listed directory before the walk descends, and stock reads `(['FileNotFoundError', 'FileNotFoundError'], 1, 'EVIDENCE_RETENTION: [Errno 2] No such file or directory: …/final-clone/www/gradient')` (`test.log` §1). **Nothing was deleted before the crash.** Both walkers run inside classification (`classify` → `checkouts`, then `sweep`'s `_declared_repositories` loop). Every removal (`_apply_removal_plan`, `_worktree_prune_step`, `prune_writers`) and every `removal-*.json` record comes after. The legacy root's newest record is `removal-20261119T064628141500Z.json`, 13 hours earlier. The crashed run itself had no state file (`not-closed`), so it was never in a plan | Nothing. Only `FileNotFoundError` is skipped, and a vanished directory holds nothing to keep. `PermissionError` and every other walk error still raise, so an unreadable directory still cannot hide an unregenerable checkout. A run that vanishes whole is listed with no checkouts and removed by `_remove_unit`'s existing `lexists` check. Kept green: `test_sweep_aborts_before_removal_if_a_planned_path_disappears` (a planned path that vanishes before removal still aborts by name), the citation, committed-clone, borrower and walk-count tests, `ReportKitTests`, ruff and mypy (§3) | None for the fatality. `raise error` arrived with the module (`8bc7727b`, IMPL-8 of `operator-findings-20261023-1908-evidence-retention-cleanup.md`). Its OP-02 rule is "keep unless proven prunable", which a vanished path does not engage. Searched `git log -S"def fail(error: OSError)"`, `docs/audits` and `CHANGELOG.md` for `vanish`, `FileNotFoundError` and `onerror` | **Remove the fatality for a vanished path in both walkers.** In each `fail`, raise only when the error is not a `FileNotFoundError`. `fix.patch` hunk: `tools/evidence_retention.py` +4/−2. Fixing `checkouts` alone is not enough, because `_declared_repositories` then fails the same way (§4: `[0, 'FileNotFoundError']`). Test `test_a_directory_that_vanishes_mid_walk_does_not_end_the_sweep` adds lines only. It asserts with one `assertEqual` both walkers' readings, the sweep's exit status and its stderr. `regular_bytes` has the same shape on `list` and `prune`; no failure was measured there, so it is not touched |
| CR-02 | 2 | ❌ crit. | `tools/evidence_retention.py` `_repository_citations`, the committed-citation read `_git(repo, "grep", "-I", "-h", "-F", *needles, "HEAD", "--")`. Test home: `tests/test_evidence_retention.py` `EvidenceRetentionTests` | **Cited evidence of a closed cycle is deleted whole whenever the citing reports live on another worktree's branch.** Spa.cz runs one linked worktree per merge request (`git worktree list`: 11 checkouts, for example `spacz_web_corp-mr1-review` on `spa-mobile-api-mr1-review2` and `spacz_web_corp-mr3-review` on `spa-mobile-api-mr3-review2`), and each cycle's reports are committed on its own branch. Measured loss: `removal-20261119T064628141500Z.json` holds the row `run spacz_web_corp-mr1-review2-20261118 2088891085`. A `kind: run` row is the "closed, uncited run" branch, yet `git grep -l spacz_web_corp-mr1-review2-20261118 spa-mobile-api-mr1-review2 -- docs` lists 8 committed files (`git log -S` dates them 2026-11-18). The same record frees MR2's cited targets, so the classifying `HEAD` was MR2's. **Next loss, forecast at HEAD (§5):** from the primary checkout, the committed citations name only `mobile-api-20261109` and `mr2-review2-20261118`. Four closed runs are uncited (`mr2-review-20261113`, `mr3-review2-20261119`, `mr4-review-20261114`, `mr4-review2-20261119`; their `STATE.md` reads closed), so any `--apply` sweep of this repository removes each of them whole unless another keep reason holds. The MR3 run alone is 5.1 GB and is cited by 8 committed reports on its branch | Nothing. Citations only add keep reasons, so the change can keep more and never remove more. A worktree with no `HEAD` (bare) adds nothing, and `HEAD` itself is still read. Price: on the consumer's 1 GB-tree repository the committed read goes from 5.3 s (one tree) to 11.3 s (12 trees) per classification (§5). Kept green: `test_citations_cover_head_and_nonignored_working_tree_but_not_root_or_ignored_files`, `test_sweep_keeps_foreign_and_cited_runs_and_removes_only_safe_items` (which has a linked worktree on its own branch), `test_a_committed_citation_frees_a_repo_clone_even_in_a_live_run`, `test_cited_whole_run_returns_only_clean_uncited_checkouts` (§3) | The keep rule is recorded: OP-02 and C-03 of `operator-findings-20261023-1908-evidence-retention-cleanup.md` (E-01 "never prune what committed artifacts reference"; E-07: cited runs were 96.2% of a wholesale delete's bytes). C-03 sets the corpus as "every `--repo` repository's files (HEAD tree and working tree…)". That decision was made for a repository with one checkout. No record weighs a linked worktree's branch. Searched `docs/audits` for citation scope with `branch` or `worktree`, `git log -S_repository_citations`, and `CHANGELOG.md` | **Remove the loss.** Also pass every worktree's `HEAD` from the existing `_worktree_entries(repo)` to the same `git grep` (`-h` drops the rev prefix, and the citation parser is unchanged). `fix.patch` hunk: `tools/evidence_retention.py` +2/−1. Test `test_a_run_cited_on_a_linked_worktree_s_branch_is_not_removed` adds lines only. It asserts with one `assertEqual` the classification and the dry sweep's removals. No new reader, flag or state. A branch that is checked out in no worktree stays outside the corpus, as C-03 has it; that case has no measured loss |
| CR-03 | 6 | 💡 low | `tools/report_kit.py` `generate`: the Card IDs list is narrowed only by an `attempt_context` named in a run directory's `launch-input.json`. Test home: `tests/test_report_kit.py` `ReportKitTests` | **A repair round's signer is told to report cards it never attempted, and writes a deviation for it.** MR3 round 2 was `prepare --cards IMPL-2 --verification <round-1 report>`. Its `launch-input.json` reads `"cards": ["IMPL-2"]` and `"attempt_context": null`. Its `collect.json` receipts hold IMPL-2 only. The kit's `signer-brief.md` still lists `#IMPL-1`, `#IMPL-2` and `#IMPL-3`, and the round-2 signer recorded that as a deviation (consumer item 3). Reproduced: stock lists all three (`test.log` §1) | Nothing. Narrowing applies only when **every** run directory's launch input names a `cards` list, so a first attempt prepared without `--cards` is unchanged, and so is a round that mixes a full run with a subset retry. An attempt context still narrows afterwards, and the predicted outcome map is untouched. Kept green: all 13 `ReportKitTests`, the two attempt-context tests among them (§3) | `f7290695` (IMPL-9: "report-kit listed every guide heading under Card IDs. Read attempted_cards from the one attempt context") fixed the same symptom, but only for runs that carry a repair-preflight attempt context. `start-impl/SKILL.md` makes `--attempt-context` conditional ("when a prerequisite belongs to another worker"), so an ordinary repair carries none | **Remove the stale card rows** from a repair brief: read the `cards` list `prepare` already writes into each run's `launch-input.json`. `fix.patch` hunk: `tools/report_kit.py` +11/−0. Test `test_a_repair_launch_s_cards_select_the_brief_s_cards` adds lines only and asserts the brief's Card IDs with one `assertEqual` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v97.md#CR-01` | unittest's result line for the regression test. It deletes a listed directory before each walker descends into it, then runs `sweep` dry on the same fixture, and compares the readings, exit status and stderr with one `assertEqual` | `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_directory_that_vanishes_mid_walk_does_not_end_the_sweep` from the repository root. The observable is unittest's own result line, an exact structural reading | At `c8c7f025`: `FAILED (errors=1)`, because the test is absent (`test.log` §0). With only the test hunk: `FAILED (failures=1)`, reading `(['FileNotFoundError', 'FileNotFoundError'], 1, 'EVIDENCE_RETENTION: [Errno 2] No such file or directory: …/www/gradient')` against `([0, 1], 0, '')` (§1). With all of `fix.patch`: `OK` (§2) |
| `docs/audits/pragmatic-review-report-v97.md#CR-02` | unittest's result line for the regression test. It commits a citation of a closed run on a linked worktree's branch, then compares the run's classification from the primary checkout and the dry sweep's removals with one `assertEqual` | `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_run_cited_on_a_linked_worktree_s_branch_is_not_removed` from the repository root. The observable is unittest's own result line, an exact structural reading | At `c8c7f025`: `FAILED (errors=1)`, because the test is absent (§0). With only the test hunk: `FAILED (failures=1)`, reading `('prunable', [], 0, ['cited-on-branch'])` against `('keep', ['cited'], 0, [])` (§1). With all of `fix.patch`: `OK` (§2) |
| `docs/audits/pragmatic-review-report-v97.md#CR-03` | unittest's result line for the regression test. It writes a repair run's `launch-input.json` naming `IMPL-2` of a three-card guide, generates the kit, and compares the brief's Card IDs with one `assertEqual` | `python3 -m unittest tests.test_report_kit.ReportKitTests.test_a_repair_launch_s_cards_select_the_brief_s_cards` from the repository root. The observable is unittest's own result line, an exact structural reading | At `c8c7f025`: `FAILED (errors=1)`, because the test is absent (§0). With only the test hunk: `FAILED (failures=1)`, listing `#IMPL-1`, `#IMPL-2`, `#IMPL-3` against `#IMPL-2` alone (§1). With all of `fix.patch`: `OK` (§2) |

## Questions answered

1. **Triage, measured against HEAD.**

   | # | Subject | Verdict | Reading | Smallest change, size, inline fit |
   |---|---|---|---|---|
   | 1 | Protected verifier and outcome agents could not write their reports | By design; the coordinator's route is the right one | The verifier's envelope reads `"publication": "host-owned: return the complete report text between … =====BEGIN VERIFICATION REPORT===== and =====END VERIFICATION REPORT===== with the SHA-256 of those bytes … the orchestrator writes, stages, gates and commits. Do not stage, commit or modify the target checkout."` and `"workspace_mode": "dedicated clean checkout, read-only for the verifier"`. That route was priced and kept in v76. The coordinator sees it in the launch's `prompt.txt` envelope, and in nothing else it prints. `launch-outcome`'s envelope carries no `publication` or `workspace_mode` key (MR3 `outcome/launch/prompt.txt`), yet the outcome owner ran under the same refusal. The coordinator applied the verifier's digest-matched save by analogy, and it held (`39c09dad6c`, digest `3f9b623c…`) | none. Adding the clause to the outcome envelope is an addition with no failure behind it (dropped below) |
   | 2 | The report-kit signer script sets no `cwd` | No finding: no measured failure | `_workflow_script` emits `agent(PROMPT, {label, phase, model, effort})`, and the brief names the guide and card refs relative to `--root` (`_display`). The coordinator's c30 signer needed no `cwd` because its session ran in the toolkit checkout, which is `--root`. The Spa.cz session runs in the primary checkout (branch `spa-mobile-api-mr2-review2`), while MR3 lives in the linked worktree `spacz_web_corp-mr3-review`. There, `docs/plumbrule/impl-guides/…-1134.md` does not exist, so the consumer pinned `cwd` to the worktree (`orchestrator-evidence.md` item 7). The signer succeeded both times, with the prompt and brief unchanged | Emitting `cwd: <root>` in the generated `agent()` call is +1 line and would remove the hand edit. It is not proposed: there is no failure, and whether the Workflow `agent()` honours `cwd` is a harness fact this review could not measure without a launch |
   | 3 | The signer brief lists every guide card for a repair subset | Real defect: CR-03 | Row CR-03 | +11, outside the bound |
   | 4 | `facts["authorship"]` had to be embedded by hand | Consumer route; the route exists and is documented | `round_close.report` embeds `facts["authorship"]` itself (`if "authorship" in facts: rendered = implementation_authorship.embed(...)`). `references/implementation-report-authorship.md` says "Publish with `round_close.py report` from the same facts, the signer's `report-author` output replacing the drafter record under `authorship`". The coordinator's `c29-next-20261116/scripts/publish-v90.sh` does exactly that (`f['authorship']=json.load(open(K+'/signer-author.json'))`, then `round_close.py report --facts facts-publish.json`). Calling `embed` by hand duplicates that step | none |
   | 5 | `lifecycle_gate_dispatch` invoked with `$ARGS` under zsh did not word-split | Out of scope: shell semantics | zsh does not split unquoted parameter expansions; that is zsh's default (`SH_WORD_SPLIT` off). No toolkit file emits a `$ARGS` command (`grep -rn '$ARGS'` over `tools`, `references` and every `SKILL.md`: none). In zsh, use an array (`args=(--root . --path …)`, then `"${args[@]}"`) or `${=ARGS}` | none |
   | 6 | The managed probe was refused at baseline because the verifier checkout has no `lib/vendor` | By design, with v94's answer corrected for the verifier route | See answer 2 below. Measured in `round-2/verify/launch2/verifier/probes/run-probes.json`: `"overlays": ["lib/vendor"]`, `"source_root": "…/round-2/verify/target"`, refusal `command-refused: script path is not readable in checkout: lib/vendor/bin/phpunit ([Errno 2]…)` | none in the toolkit |
   | 7 | About 5.1 GB per run; is pruning manual? | Not manual. A sweep releases the checkouts, but CR-02 must land first in a multi-worktree repository | See answer 3 below. `close` only marks; `sweep` removes | CR-02, +2/−1, fits |
   | 8 | `close-round` waited 3,600 s twice on another project's gate lock | By design | `tools/host_gate_lock.py`: "two full gate blocks never run at once, whatever checkout each sits in, because the cause is the host and not the tree". `DEFAULT_WAIT_SECONDS = 3600.0`, and a waiter "gives up after a bound with a named refusal that says the gate did not run — a busy host is never a gate result". So a 3,600 s wait, then a refusal naming the holder (pid 96634), is the intended behaviour. `PLUMBRULE_HOST_GATE_WAIT_SECONDS` lengthens the wait. `PLUMBRULE_HOST_GATE_LOCK` names another lock file, but that deliberately gives up the serialization | none |
   | 9 | `sweep --apply` exit 1 on a path that vanished mid-classification | Real defect: CR-01. Nothing was deleted before the crash | Row CR-01 | +4/−2, outside the bound by one added line |

2. **Subject 6: where the overlay is declared, and whether the verifier route carries it.**
   - **The declaration was made, and in the right place.** A managed probe's dependency directory is declared per call:
     `scratch_workspace.py run-probes … --overlay lib/vendor` on the CLI route, or `dependency_overlays: ["lib/vendor"]`
     in the `plumbrule_workspace run-probes` call on the protected Codex bridge (`PROMPT_BRIDGE`). The MR3 verifier
     passed `--overlay lib/vendor`.
   - **It is copied from `--repo`'s working tree, never from anywhere else.** The verifier ran `run-probes --repo .`
     from its `canonical_cwd`. That is `launch-verify`'s `--target`, a fresh `git clone --shared` (`_ensure_verify_target`)
     that never holds an ignored directory. `lib/vendor` is ignored and exists only in the primary checkout. So the
     overlay copied an absence, and the baseline found no `lib/vendor/bin/phpunit`. `launch-verify` has no overlay
     option; `--gate-overlay` exists only on `close-round --final`, for its `final-clone`.
   - **Correcting v94 subject 2.** "A declared dependency overlay puts it there" holds when the probe's `--repo` is a
     checkout that holds `lib/vendor`. It does not hold for the verifier's own target.
   - **Even with the overlay present, this consumer cannot measure.** The managed child would start
     `lib/vendor/bin/phpunit`, whose first line is `#!/usr/bin/env php`, so it would run the host's Homebrew PHP 8.5.9
     (`/usr/local/bin/php`). The operator's rule for this repository is that no host-side PHP runs
     (`orchestrator-evidence.md` item 4). A docker wrapper is refused by design (`ALLOWED_COMMAND_NAMES`, IV-06).
   - **Consumer answer.** Under the no-host-PHP rule, mutation evidence for this repository stays unmeasured, and the
     verifier records the refusal, as it did. If the operator ever admits host PHP for probes, the verifier's call is
     `run-probes --repo <checkout holding lib/vendor> --ref <verified head> --overlay lib/vendor …`. Alternatively, the
     coordinator copies `lib/vendor` into `<launch-verify --target>/lib/vendor` after `launch-verify` and before the
     launch. It is ignored, so the target stays clean for `git status`. No toolkit change either way.
3. **Subject 7: does `close` release the checkouts?**
   - **`close` releases nothing.** `evidence_retention.py close <run> --resume <resume.json> --repo <repo>` only
     appends `Evidence status: closed` to the run's `STATE.md` and `RESUME*.md` files, and to the waves runs of the same
     guide (`_mark_closed`). MR3's `outcome/retention-close.out` shows exactly that.
   - **`sweep` releases them (the step `/session-wrap-up` runs).** Run it dry first, then with `--apply`:
     `python3 <toolkit>/tools/evidence_retention.py sweep --repo <checkout>`.
     - A closed run with no keep reason is removed whole (`closed, uncited run`).
     - A cited run is kept. Its clean, regenerable clones of the same repository are removed when a committed artifact
       names them (`regenerable clone a committed artifact names`), and also when nothing cites them
       (`uncited regenerable checkout`).
   - **Legacy root.** The same rules apply to the legacy root, provided the run's `launch-input.json` names a root in
     the same repository as `--repo`. Otherwise the run is kept as `foreign-run` or `unattributed`, which is why the
     coordinator's toolkit sweep kept every Spa.cz run.
   - **On this host it already works.** The 06:46Z record removed five verifier targets (about 1.04 GB each) and two
     runs.
   - **MR3 specifically.** The three targets (`round-1/verify/target`, `round-2/verify/target`, `outcome/target`, about
     1 GB each) are clean (`git --no-optional-locks status` empty). Their commits are on `spa-mobile-api-mr3-review2`,
     and that branch's committed reports cite them. So a sweep whose citation corpus includes that branch removes all
     three and keeps the cited run.
   - **Before CR-02 lands, do not `--apply` a sweep in this repository.** From the primary checkout, MR3 and three other
     closed runs read as uncited and would be removed whole (row CR-02, §5). From `spacz_web_corp-mr3-review`, the
     other merge requests' runs would be removed instead.
   - **Safe interim.** The dry sweep is safe, and so is removing by hand only those three clean, regenerable MR3 clones.
     That is what the sweep would do to them.
   - **After CR-02:** `sweep --repo /Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp`, dry, then
     `--apply`.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| Host-owned publication for protected owners | The coordinator writes, checks the digest of and commits each returned report | The protected owner never writes the target; the orchestrator's staged run is the verdict of record | v76 Priced and kept; `launch_verify` envelope |
| Walk errors other than `FileNotFoundError` stay fatal | An unreadable directory still stops a sweep | "Keep unless proven prunable" (OP-02): an unreadable tree could hide an unregenerable checkout | `operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02` |
| `sweep` refusing a planned path that vanished before removal | One refused apply | It names the path before anything is removed, and is pinned by `test_sweep_aborts_before_removal_if_a_planned_path_disappears`, kept green | `test.log` §3 |
| One host-wide gate lock with a 3,600 s wait | Up to an hour blocked behind another project's gate | Recorded cause: two whole-tree gates on one host (the host froze); a refusal is never a gate result | `tools/host_gate_lock.py` docstring; CLAUDE.md host-gate-lock line |
| `ALLOWED_COMMAND_NAMES` excluding a docker wrapper | No mutation evidence on a docker-only PHP repository | Recorded IV-06 | `tools/probe_runner.py`; v94 Priced and kept |
| Citation corpus limited to worktree `HEAD`s, not every branch | A cycle branch with no checkout reads as uncited | No measured loss of that shape. Every branch would cost one tree grep per branch | CR-02 scope note |

## Additive recommendations found and dropped

- A `publication` and `workspace_mode` clause in `launch-outcome`'s envelope, mirroring `launch-verify` (subject 1). The
  coordinator already applied the route correctly.
- `cwd: <root>` in `report-kit`'s generated `agent()` call, or a repository-root line in the signer brief (subject 2). No
  failure was measured, and whether the harness honours `cwd` was not measurable here.
- A `--gate-overlay`-like copy of ignored dependency directories into `launch-verify`'s target (subject 6). It is useless
  under this consumer's no-host-PHP rule.
- A free-disk precondition before verify-target clones (subject 7). Already dropped in v94 subject 3.
- Making `regular_bytes` tolerate a vanished file on `list` and `prune`. Same shape as CR-01, but no failure was measured.

## Inline fit

- **CR-02 fits the bound of `references/inline-repair.md`:**
  - It is one commit changing `tools/evidence_retention.py` within 3 added and 3 removed lines (+2/−1), plus one test
    file that only adds lines (`tests/test_evidence_retention.py`, +23 for its test).
  - Its `Read how` is a backticked command.
  - The file is neither a lifecycle artifact nor a dependency manifest.
  - The targeted gate reaches `tools.evidence_retention` through `tests.test_evidence_retention`, which imports it.
  - It becomes a subject once admitted under G-64.
  - **Scope:** it widens C-03's corpus only in the direction C-03 exists for (E-01), so it is not a judgment call over a
    decision.
  - **Placement:** not inside a toolkit wave's prepare-to-close window, or while a protected owner is running.
- **CR-01 does not fit:**
  - It is +4/−2 in the same file, one added line over the bound, and §4 shows that both walkers need it.
  - It takes P1's `--commit-index --targeted-gate`, if the operator confirms it as a `landed` fix, or a one-card guide.
  - It is a separate commit from CR-02.
- **CR-03 does not fit:**
  - `tools/report_kit.py` +11 is outside the bound.
  - It takes the full route, or P1.

## Open operator questions

None. Admission is the standing G-162/G-64 route. Until CR-02 is released, the consumer should not `--apply` a sweep in
`spacz_web_corp` (answer 3).

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `c8c7f025e9b828183847a5825058e1863e4f7261`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v97.md`
