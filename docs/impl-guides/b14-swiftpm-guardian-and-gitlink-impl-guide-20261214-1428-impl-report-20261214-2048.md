# Implementation Report — b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md

**Source:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`
**Delivery round:** 4 of 5

## Summary

- **Source guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Source report:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
- **Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
- **First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** review-cycle, selective repair
- **Verification feedback:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`
- **Previous verification-chain head:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`
- **Newest prior implementation evidence:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md`
- **Attempted card subset:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- **Worker terminal receipts:** `.plumbrule/tmp.noindex/waves/b14-r4-w1/close-round/merged-collection.json`: one completed clean writer and integration owner
- **Integration writer:** `orchestrator:integration-w1-beb22ec1721f`
- **Ownership result:** two completed clean receipts; three changed paths covered
- **Wave gate exit status:** wave 1: 0 (marker present, log 18439B)
- **Installation:** not applicable
- **Result commit:** `beb22ec1721fc3257fb763043a33ae692f1f1ae9`
- **Toolkit version:** 16.12.89
- **Runtime and workspace mode:** native Codex writer; shared workspace, isolated fixtures and disposable final clone
- **Reasoning tier applied:** IMPL-3 standard/promoted gpt-6.2-sol/medium
- **Agent bases:** `db09a1488218c1be7a6637b2ad85370df57d4e13` → `beb22ec1721fc3257fb763043a33ae692f1f1ae9`
- **Routing receipt:** `.plumbrule/tmp.noindex/waves/b14-r4-w1/tier-resolution.json` and native record
- **Cost vector:** Prompt/context bytes: 8709 B signer brief only; other context, total tokens and spend unavailable; final regression 464.8 seconds.
- **Baseline tests:** 7,399 discovered in 195 modules at `fc4b29141d1c754260d572bb7e0ca21875d080a1`; discovery only
- **Final tests:** 7,430 tests in 195 modules, zero failed, 464.8 seconds; exit 0 at `beb22ec1721fc3257fb763043a33ae692f1f1ae9`; differential lane 11 green; `.plumbrule/tmp.noindex/waves/b14-r4-w1/close-round/full-gate.log`
- **Branch coverage (changed files):** Branch-enabled combined coverage: wave_driver 89%; not a branch-only percentage.
- **Mutation score (changed files):** not measured; independent verification owns fresh falsifiability
- **Managed-probe capacity evidence:** not measured in this round; IMPL-3 concerns gitlink integration
- **Managed-probe owner closeout:** not applicable to this round
- **Source-integrity evidence:** Prior round measured 12 worktrees beyond primary (`git worktree list --porcelain | awk '/^worktree / {n++} END {print n-1}'`), 304 impl-save tags (`git tag --list 'impl-save/*' | wc -l`), and 1 workflow branch (`git branch --list 'worktree-wf_*' | wc -l`); no fresh residue count recorded. Complete before/after source, index, config, refs and administration digests unavailable. Collection records clean writer closeouts; isolated final clone used.
- **Final post-join global audit:** full regression and quality gates exit 0 at `beb22ec1721fc3257fb763043a33ae692f1f1ae9`; `.plumbrule/tmp.noindex/waves/b14-r4-w1/close-round/` records; independent global managed-probe audit not recorded
- **Total cards:** 1
- **Cards merged (shared root cause):** 0

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | implemented | See IMPL-3 below. |

### IMPL-3

Clone-local Git configuration forces gitlink dirt visibility even when a private global configuration ignores submodules. Both final close routes rejected gate writes in strengthened regressions. Independent verification remains required.

Required reading at `beb22ec1721fc3257fb763043a33ae692f1f1ae9`:

```text
python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"
```

```text
True
```

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| Feedback | IMPL-3 | both final close regressions under private global diff.ignoreSubmodules=all | inherited ignore → clone-local none | pinned contents read; dirty gate writes refused |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No mutation probes measured in this round.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the explanation of why the fixture needs literal paths and report bodies for the AST reader.","judgment":"legitimate-why","lines":10,"path":"tests/test_codex_wave.py","start":65},{"decision":"Keep the distinction between commits already covered by a writer receipt and an uncovered gap.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5607},{"decision":"Keep the reasons for the isolated publication preflight and returning a path and digest for large drafts.","judgment":"legitimate-why","lines":8,"path":"tools/wave_driver.py","start":194}],"judgments":[{"decision":"pass","evidence":"The final status reader inherits diff.ignoreSubmodules. Setting it to none on the parent clone before the .gitmodules check covers unmapped links and retains the existing override for mapped links.","rule":"Think Before Coding","subject":"tools/wave_driver.py::_track_gitlink_dirtiness"},{"decision":"pass","evidence":"Both final closes already call this helper. One bounded Git config call via _gate_overlay_git reuses its failure handling and the existing post-gate status check.","rule":"Simplicity First","subject":"tools/wave_driver.py::apply_gate_overlays"},{"decision":"pass","evidence":"Both fixtures put gate.gitconfig outside their source repositories and scope GIT_CONFIG_GLOBAL to the close. Production writes only to the final clone after validating a pinned gitlink. Ordinary overlays are unchanged.","rule":"Surgical Changes","subject":"tests/test_codex_wave.py::test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates"},{"decision":"pass","evidence":"Three targeted tests passed in a disposable checkout. Both CLIs saw the pinned bytes and rejected an exit-zero gate write under the private ignore setting. With the base driver both writes were accepted and only forced status showed the changes.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver_2.py::_exercise_final_gitlink_gate"}],"measurement":{"base":"db09a1488218c1be7a6637b2ad85370df57d4e13","changed_paths":[{"base":{"blob_oid":"0e9d0b247831c85c0d25eca3795b377a977c9554","bytes":207241,"sha256":"fdc60f1a8e910ad844b530a5c58a161625f4c6d863e48ae703177197007d7406"},"head":{"blob_oid":"2f87f1c0c26e69e40ce094bcd35a1cf843622ad9","bytes":207528,"sha256":"19ff548e15b8562f62f7eae149822bc2e808445b91992340104fc59a5c1efcfa"},"old_path":"tests/test_codex_wave.py","path":"tests/test_codex_wave.py","status":"M"},{"base":{"blob_oid":"8a2a2147cd99f753e41d37788674db4b5cbb9f9f","bytes":410578,"sha256":"bd635a12e847e2db283e19273dd311e3d9976caaaad1c857cb86642b2f8426b6"},"head":{"blob_oid":"704b74759dddf71ee6c63971e4d69859b8496682","bytes":410799,"sha256":"b49a65284f4cd2a5e8118c2d4f1fd1c2354bbe8d2db801100b052e55306d4da2"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"4cd3ed9f1a66df8ee756e5af49b8cacc5839a2b6","bytes":503295,"sha256":"44e42610bb82ef298ac79d395a9d980c26b8394f42ae94d8ca869d9543cbbfa9"},"head":{"blob_oid":"6625ad3177d7e8b670a6de5441ba4ec200163cd7","bytes":503486,"sha256":"4be980e7398cb3b1b73b95654b16311f505673c05b619941f295dc6eb5760b1b"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"2f87f1c0c26e69e40ce094bcd35a1cf843622ad9","bytes":207528,"sha256":"19ff548e15b8562f62f7eae149822bc2e808445b91992340104fc59a5c1efcfa"},"metrics":{"code_lines":4718,"comment_lines":74,"comment_to_code":"74/4718","longest_comment_block":{"end":74,"lines":10,"start":65},"parser":"python-tokenize"},"path":"tests/test_codex_wave.py","status":"M"},{"head":{"blob_oid":"704b74759dddf71ee6c63971e4d69859b8496682","bytes":410799,"sha256":"b49a65284f4cd2a5e8118c2d4f1fd1c2354bbe8d2db801100b052e55306d4da2"},"metrics":{"code_lines":9528,"comment_lines":83,"comment_to_code":"83/9528","longest_comment_block":{"end":5610,"lines":4,"start":5607},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"6625ad3177d7e8b670a6de5441ba4ec200163cd7","bytes":503486,"sha256":"4be980e7398cb3b1b73b95654b16311f505673c05b619941f295dc6eb5760b1b"},"metrics":{"code_lines":11956,"comment_lines":205,"comment_to_code":"205/11956","longest_comment_block":{"end":201,"lines":8,"start":194},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"beb22ec1721fc3257fb763043a33ae692f1f1ae9","repository_distribution":{"longest_comment_block":{"count":288,"max":107,"median":"2/1","p90":11},"ratio":{"count":288,"max":"127/188","median":"12549/1249712","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

Final `python3 tools/concurrent_test_run.py` exit 0, 7,430 tests in 195 modules, 464.8 seconds; quality gate exit 0, `QUALITY GATES OK`, at `beb22ec1721fc3257fb763043a33ae692f1f1ae9`. Records: `.plumbrule/tmp.noindex/waves/b14-r4-w1/close-round/`. Writer scoped suites: 564/564 passed in each default and new layout.

## Architectural changes

The existing gitlink overlay helper sets clone-local `diff.ignoreSubmodules=none` before the .gitmodules check, covering mapped and unmapped links in both final close routes.

## Warnings

Independent verification has not yet assessed this implementation. Fixture evidence does not establish a live guardian result.

## CLAUDE.md Changes Made

None.

## Deviations from plan

None recorded.

## Failed / skipped cards

None. IMPL-1 and IMPL-2 were independently verified earlier and were not selected for this round.

## Suggested Memory Updates

None.

## Follow-up

Independently verify IMPL-3 and continue the existing cycle. No live guardian, installation, main merge, version or changelog edit, tag, or push was performed.

## Runtime cost receipt

```json
{"artifact_commit":"beb22ec1721fc3257fb763043a33ae692f1f1ae9","artifact_path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md","artifact_sha256":"f5f51e2c1b2e669ce3bc690de4baf3109c37ed1f603bcbeb4fe3d52daff7f17e","coordination":{"handoffs":0,"launches":0,"provenance":"event-identities","retries":0,"waits":0},"events":[],"local":{"context_bytes":{"provenance":"signer brief only; partial","value":8709},"prompt_bytes":{"provenance":"signer brief only; partial","value":8709},"wall_clock_seconds":{"provenance":"final regression only","value":464.8}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Implementation report authorship

```json
{"admission":{"finding_guard":0,"head":"beb22ec1721fc3257fb763043a33ae692f1f1ae9","preflight":0,"report_sha256":"c8af633ca60826dbbfb5d168d3f20e978d1286102321a67ed6cdb2f78d0458ac"},"contract":{"runtime_execution_sha256":"d861c01e9b7992a32757c250202393676949de009945e128bd7dcd70634c5b0d","toolkit_commit":"beb22ec1721fc3257fb763043a33ae692f1f1ae9"},"decisions":{"card_outcomes":{"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3":"implemented"},"report_sha256":"c8af633ca60826dbbfb5d168d3f20e978d1286102321a67ed6cdb2f78d0458ac","signer_run_id":"01a27619-6b53-75f0-b009-7c30fdc9ca22"},"schema":"implementation-report-authorship-v1","signer":{"launch_receipt":{"accepted_effort":"low","accepted_model":"gpt-6.1-terra","issued_at":"2026-12-14T19:48:28.533Z","launch_sha256":"36c68872fd67ef632fcf2c8526582a33afb02c70e6bdbf9aade1e9934c2382cf","native_record":"/Users/botmateusz/.codex/sessions/2026/12/14/rollout-2026-12-14T20-48-27-01a27619-6b53-75f0-b009-7c30fdc9ca22.jsonl","no_history_run_id":"01a27619-6b53-75f0-b009-7c30fdc9ca22"},"resolution":{"arguments":{"model":"gpt-6.1-terra","reasoning_effort":"low"},"authority":"final","catalogue":{"child_records":"/Users/botmateusz/.codex/sessions","evidence":"parent-call-and-child-rollout","fork_turns":"none","models":{"gpt-5.6-luna":["low","medium","high","xhigh","max","ultra"],"gpt-6-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6-luna":["low","medium","high","xhigh","max","ultra"],"gpt-6-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-terra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.3-astra":["low","medium","high","xhigh","max","ultra","persistent"]},"parent_record":"/Users/botmateusz/.codex/sessions/2026/12/14/rollout-2026-12-14T14-27-14-01a274bc-6a8c-7b22-82c1-e9f54b7de63c.jsonl","schema":"codex-native-capabilities-v1","selectors":["model","reasoning_effort"],"tool":"collaboration.spawn_agent"},"profile":"default","resolved":{"effort":"low","model":"gpt-6.1-terra"},"runtime":"codex","schema":"cardless-rung-v1","selectors":["model","effort"],"source":"contract","task_class":"synthesis/integration","tier":"standard","transport":"native"}}}
```

## Handoff
- Source: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- Scope: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- State: implemented
- Evidence: IMPL-3 implemented at `beb22ec1721fc3257fb763043a33ae692f1f1ae9`; final gates exit 0.
- Next: Run independent verification of IMPL-3.
