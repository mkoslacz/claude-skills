# Implementation Report — b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md

**Source:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`
**Delivery round:** 5 of 6

## Summary

- **Source guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Source report:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
- **Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
- **First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** review-cycle, selective repair; D1-A approved one resumption solely for IMPL-3: `docs/audits/operator-decisions-20261214-2140-b14-resume.md`
- **Verification feedback:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`
- **Previous verification-chain head:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`
- **Newest prior implementation evidence:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md`
- **Attempted card subset:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- **Worker terminal receipts:** `.plumbrule/tmp.noindex/waves/b14-r5-w1/close-round/merged-collection.json`: two completed clean receipts
- **Integration writer:** `orchestrator:integration-w1-f444b62dc5ca` owns `tools/round_evidence.py` and assertion correction in `tests/test_wave_driver_2.py` via integration repair
- **Ownership result:** writer five paths and integration six paths covered; clean closeouts
- **Wave gate exit status:** wave 1: 0 (marker present, log 18439B)
- **Installation:** not applicable
- **Result commit:** `f444b62dc5ca2371c1054274c85a7ed7560fe525`
- **Toolkit version:** 16.12.89
- **Runtime and workspace mode:** native Codex writer; shared workspace, isolated fixtures and disposable final clone
- **Reasoning tier applied:** IMPL-3 standard/promoted gpt-6.2-sol/medium
- **Agent bases:** `a0d8aebf85806bcadf2204661571d8aa8addcd33` → `f444b62dc5ca2371c1054274c85a7ed7560fe525`
- **Routing receipt:** `.plumbrule/tmp.noindex/waves/b14-r5-w1/tier-resolution.json` and native record
- **Cost vector:** Prompt/context bytes: 8709 B signer brief only; other context, total tokens and spend unavailable; final regression 476.0 seconds.
- **Baseline tests:** 7,399 discovered in 195 modules at `fc4b29141d1c754260d572bb7e0ca21875d080a1`; discovery only
- **Final tests:** 7,434 tests in 195 modules, zero failed, 476.0 seconds; exit 0 at `f444b62dc5ca2371c1054274c85a7ed7560fe525`; differential lane 11 green; `.plumbrule/tmp.noindex/waves/b14-r5-w1/close-round/full-gate.log`
- **Branch coverage (changed files):** Branch-enabled combined coverage: wave_driver 89%, codex_wave 88%, round_evidence 88%; these are combined, not branch-only percentages.
- **Mutation score (changed files):** not measured; independent verification owns fresh falsifiability
- **Managed-probe capacity evidence:** not measured in this round; IMPL-3 concerns gitlink integration
- **Managed-probe owner closeout:** not applicable to this round
- **Source-integrity evidence:** Prior round measured 12 worktrees beyond primary (`git worktree list --porcelain | awk '/^worktree / {n++} END {print n-1}'`), 304 impl-save tags (`git tag --list 'impl-save/*' | wc -l`), and 1 workflow branch (`git branch --list 'worktree-wf_*' | wc -l`); no fresh residue count recorded. Complete before/after source, index, config, refs and administration digests unavailable. Collection records clean writer closeouts; isolated final clone used.
- **Final post-join global audit:** full regression and quality gates exit 0 at `f444b62dc5ca2371c1054274c85a7ed7560fe525`; `.plumbrule/tmp.noindex/waves/b14-r5-w1/close-round/` records; independent global managed-probe audit not recorded
- **Total cards:** 1
- **Cards merged (shared root cause):** 0

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | implemented | See IMPL-3 below; independent verification pending. |

### IMPL-3

Both final close routes check explicitly materialized gitlinks with literal paths and `--ignore-submodules=none` even under Git configuration overrides. Required reading at `f444b62dc5ca2371c1054274c85a7ed7560fe525`:

```text
python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"
```

```text
True
```

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| Feedback | IMPL-3 | both close routes under global and process Git ignore settings | inherited status alone → ordinary status plus explicit literal gitlink status | exit-zero dirty gates refused before success record |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No mutation probes measured in this round. Candidate controls exercised both close routes and pre-run refusal; independent verification remains pending.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the explanation of why the fixture must use literal paths and report text for the AST reader.","judgment":"legitimate-why","lines":10,"path":"tests/test_codex_wave.py","start":65},{"decision":"Keep the reason the launch fixture must satisfy both plan readers during a real declaration.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver.py","start":117},{"decision":"Keep the distinction between history already covered by a writer receipt and a commit beyond its reach.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5658},{"decision":"Keep the captured-index requirement that explains why producing commits use the checked dispatcher.","judgment":"legitimate-why","lines":5,"path":"tools/codex_wave.py","start":1288},{"decision":"Keep the provenance requirement for unused declarations and the existing schema constraint when none are supplied.","judgment":"legitimate-why","lines":6,"path":"tools/round_evidence.py","start":6115},{"decision":"Keep the reason the publication check runs in scratch and returns the draft identity instead of its full text.","judgment":"legitimate-why","lines":8,"path":"tools/wave_driver.py","start":194}],"judgments":[{"decision":"pass","evidence":"The explicit --ignore-submodules=none status query exposed changes to both requested links with GIT_CONFIG_GLOBAL, GIT_CONFIG_COUNT and a per-module GIT_CONFIG_PARAMETERS value active together. Ordinary status hid those edits.","rule":"Think Before Coding","subject":"tools/round_evidence.py::_clean_head"},{"decision":"pass","evidence":"The existing GateGitlink type selects validated paths for one shared argument builder. Both target closes and the built-in full and quality gates forward those arguments before the command separator.","rule":"Simplicity First","subject":"tools/wave_driver.py::gate_gitlink_check_arguments"},{"decision":"pass","evidence":"The ordinary whole-tree check still rejected an untracked file with and without selection. The extra literal query for vendor/quoted [link] left a hidden change to vendor/quoted l outside its scope. The assembled orchestration code measured 4,414,199 bytes against 4,420,000.","rule":"Surgical Changes","subject":"tools/round_evidence.py::full_gate_run"},{"decision":"pass","evidence":"The revised assertion compares the decoded list before the command separator for each named gate. Missing, duplicate and extra --check-gitlink= values fail the comparison. The production bytes match the earlier assembly where both real target closes rejected exit-zero writes without a success record and separate probes confirmed pre-run refusal.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver_2.py::test_close_round_final_runs_the_official_gates_in_a_clean_clone_and_writes_the_readings and tests/test_codex_wave.py::test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates"}],"measurement":{"base":"a0d8aebf85806bcadf2204661571d8aa8addcd33","changed_paths":[{"base":{"blob_oid":"2f87f1c0c26e69e40ce094bcd35a1cf843622ad9","bytes":207528,"sha256":"19ff548e15b8562f62f7eae149822bc2e808445b91992340104fc59a5c1efcfa"},"head":{"blob_oid":"d05cac400c2f383854c6cde0239e8bbea848ce4a","bytes":208292,"sha256":"7c614ea195756aa7c5a9e9f560e8b4891860c1c411c10ab2f1bd6df7bd81748b"},"old_path":"tests/test_codex_wave.py","path":"tests/test_codex_wave.py","status":"M"},{"base":{"blob_oid":"00a409a1342a1dc0591a71e89a543aa51b92a2ed","bytes":337337,"sha256":"2935da561c40572ec8f34f35ed1384f680550bbe216360944c4fd35fce8dc3b7"},"head":{"blob_oid":"d7e3b275f7c67f87500807184291745452690b21","bytes":338170,"sha256":"27021e4c07ea0fade3bc82cc77241992d1b806e74b320168cd2f6c16f0eea8da"},"old_path":"tests/test_wave_driver.py","path":"tests/test_wave_driver.py","status":"M"},{"base":{"blob_oid":"704b74759dddf71ee6c63971e4d69859b8496682","bytes":410799,"sha256":"b49a65284f4cd2a5e8118c2d4f1fd1c2354bbe8d2db801100b052e55306d4da2"},"head":{"blob_oid":"36e583fff3c8b3c684705c485e5d801192f0a283","bytes":412719,"sha256":"9d4539b37755c45cafc8d1d6ebdeaadd243e0abfdd70c95ec0586b426b640c6f"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"4ca10314be2555c4699462495f249e93b7e630d0","bytes":82070,"sha256":"0efb1eb0c1f8033236a97ad8d1b07b7bc5c94690e7779bd1250a7f56792bd3ce"},"head":{"blob_oid":"b1ac32d3ecbbb268ad47253d216e00c0f80d65cd","bytes":82107,"sha256":"30fabc3a10673006f8a459288f6e26db4d3b5fc01b72e19a318bf2caeea3c1fe"},"old_path":"tools/codex_wave.py","path":"tools/codex_wave.py","status":"M"},{"base":{"blob_oid":"af211b4212fd770c6d581577b44391a24b4e498c","bytes":328204,"sha256":"d8eff5749586ccf5a4891b75891d8766bbadb00f910a1ae522a369bf044dedac"},"head":{"blob_oid":"26bbe04c59bdfb81da4a4eac36ffd25541f3a7e8","bytes":328776,"sha256":"c9899230127b100d89ec696834f7005104fd6456d141791c52c4d58a27ce34c4"},"old_path":"tools/round_evidence.py","path":"tools/round_evidence.py","status":"M"},{"base":{"blob_oid":"6625ad3177d7e8b670a6de5441ba4ec200163cd7","bytes":503486,"sha256":"4be980e7398cb3b1b73b95654b16311f505673c05b619941f295dc6eb5760b1b"},"head":{"blob_oid":"714e31768dad5c7b3e847f43107d9438e04a8e8a","bytes":503894,"sha256":"564c7fb8392e56adc9bce4f3c94c93fc386e5d22c1bbf9a0e9a7a44eb5c6cf82"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"d05cac400c2f383854c6cde0239e8bbea848ce4a","bytes":208292,"sha256":"7c614ea195756aa7c5a9e9f560e8b4891860c1c411c10ab2f1bd6df7bd81748b"},"metrics":{"code_lines":4736,"comment_lines":74,"comment_to_code":"74/4736","longest_comment_block":{"end":74,"lines":10,"start":65},"parser":"python-tokenize"},"path":"tests/test_codex_wave.py","status":"M"},{"head":{"blob_oid":"d7e3b275f7c67f87500807184291745452690b21","bytes":338170,"sha256":"27021e4c07ea0fade3bc82cc77241992d1b806e74b320168cd2f6c16f0eea8da"},"metrics":{"code_lines":7659,"comment_lines":94,"comment_to_code":"94/7659","longest_comment_block":{"end":120,"lines":4,"start":117},"parser":"python-tokenize"},"path":"tests/test_wave_driver.py","status":"M"},{"head":{"blob_oid":"36e583fff3c8b3c684705c485e5d801192f0a283","bytes":412719,"sha256":"9d4539b37755c45cafc8d1d6ebdeaadd243e0abfdd70c95ec0586b426b640c6f"},"metrics":{"code_lines":9574,"comment_lines":83,"comment_to_code":"83/9574","longest_comment_block":{"end":5661,"lines":4,"start":5658},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"b1ac32d3ecbbb268ad47253d216e00c0f80d65cd","bytes":82107,"sha256":"30fabc3a10673006f8a459288f6e26db4d3b5fc01b72e19a318bf2caeea3c1fe"},"metrics":{"code_lines":2113,"comment_lines":21,"comment_to_code":"21/2113","longest_comment_block":{"end":1292,"lines":5,"start":1288},"parser":"python-tokenize"},"path":"tools/codex_wave.py","status":"M"},{"head":{"blob_oid":"26bbe04c59bdfb81da4a4eac36ffd25541f3a7e8","bytes":328776,"sha256":"c9899230127b100d89ec696834f7005104fd6456d141791c52c4d58a27ce34c4"},"metrics":{"code_lines":7472,"comment_lines":167,"comment_to_code":"167/7472","longest_comment_block":{"end":6120,"lines":6,"start":6115},"parser":"python-tokenize"},"path":"tools/round_evidence.py","status":"M"},{"head":{"blob_oid":"714e31768dad5c7b3e847f43107d9438e04a8e8a","bytes":503894,"sha256":"564c7fb8392e56adc9bce4f3c94c93fc386e5d22c1bbf9a0e9a7a44eb5c6cf82"},"metrics":{"code_lines":11967,"comment_lines":205,"comment_to_code":"205/11967","longest_comment_block":{"end":201,"lines":8,"start":194},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"f444b62dc5ca2371c1054274c85a7ed7560fe525","repository_distribution":{"longest_comment_block":{"count":288,"max":107,"median":"2/1","p90":11},"ratio":{"count":288,"max":"127/188","median":"12555/1250896","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

Final `python3 tools/concurrent_test_run.py` exit 0, 7,434 tests in 195 modules, 476.0 seconds; quality gate exit 0, `QUALITY GATES OK`, at `f444b62dc5ca2371c1054274c85a7ed7560fe525`. Records: `.plumbrule/tmp.noindex/waves/b14-r5-w1/close-round/`. Initial targeted integration gate passed 5,319 of 5,320 tests; the live prose-assertion census refused membership in a recorded argv in the built-in gate fixture. Integration corrected the assertion to compare exact decoded gitlink option lists before the command separator for each named gate. The revised targeted gate passed 5,320 tests in 126 modules in 525.6 seconds (`.plumbrule/tmp.noindex/b14-cycle/r5-integration/revised-targeted-gate.log`). Writer default and new layouts each initially passed 567/568: the sole `DELEGATED_RUN_NOT_DURABLE` fixture refused the system-temporary checkout. The exact test passed in 2.554s and 2.493s respectively after relocation to a persistent ignored checkout with byte-identical candidate. Four targeted production-route and built-in gate tests passed in 17.156s.

## Architectural changes

The ordinary full status remains; an additional literal `git status --ignore-submodules=none` checks only admitted materialized gitlinks. Both production close paths propagate validated gitlink arguments.

## Warnings

The final result remains subject to independent verification. Mutation score and complete source-integrity digests are unavailable. Orchestration payload measured 4,414,199 bytes against 4,420,000 bytes. Feature branch and isolated fixtures only; no live guardian, install, main merge, version or changelog edit, tag, or push.

## CLAUDE.md Changes Made

None.

## Deviations from plan

D1-A authorized one resumption for IMPL-3 and extended the budget to 6 rounds. Integration repair added `tools/round_evidence.py` to ownership and corrected the assertion after the first targeted gate refusal. The system-temporary fixture was relocated with identical candidate bytes.

## Failed / skipped cards

None; IMPL-1 and IMPL-2 were already independently verified and were not selected for this round.

## Suggested Memory Updates

None beyond cycle delivery evidence.

## Follow-up

Publish the signed report and independently verify IMPL-3 against the integration commit; maintain the stated release boundary.

## Runtime cost receipt

```json
{"artifact_commit":"f444b62dc5ca2371c1054274c85a7ed7560fe525","artifact_path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2230.md","artifact_sha256":"ffb23823e4a605cda08c121113904b66d7b6607db0a86d1e8991e8aacfb14674","coordination":{"handoffs":0,"launches":0,"provenance":"event-identities","retries":0,"waits":0},"events":[],"local":{"context_bytes":{"provenance":"signer brief only; partial","value":8709},"prompt_bytes":{"provenance":"signer brief only; partial","value":8709},"wall_clock_seconds":{"provenance":"final regression only","value":476.0}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Implementation report authorship

```json
{"admission":{"finding_guard":0,"head":"f444b62dc5ca2371c1054274c85a7ed7560fe525","preflight":0,"report_sha256":"a86cdd30b08504d79e9f3103c8f543cd104f9ed1e9e2e83a5870cfccdcc22b42"},"contract":{"runtime_execution_sha256":"d861c01e9b7992a32757c250202393676949de009945e128bd7dcd70634c5b0d","toolkit_commit":"f444b62dc5ca2371c1054274c85a7ed7560fe525"},"decisions":{"card_outcomes":{"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3":"implemented"},"report_sha256":"a86cdd30b08504d79e9f3103c8f543cd104f9ed1e9e2e83a5870cfccdcc22b42","signer_run_id":"01a27676-9ed1-7100-85fb-19bad414592a"},"schema":"implementation-report-authorship-v1","signer":{"launch_receipt":{"accepted_effort":"low","accepted_model":"gpt-6.1-terra","issued_at":"2026-12-14T21:30:16.201Z","launch_sha256":"842208c0c7cbc24600ad9cfaaa63dbcbb529866542fc49fd476cf118a93dbb13","native_record":"/Users/botmateusz/.codex/sessions/2026/12/14/rollout-2026-12-14T22-30-15-01a27676-9ed1-7100-85fb-19bad414592a.jsonl","no_history_run_id":"01a27676-9ed1-7100-85fb-19bad414592a"},"resolution":{"arguments":{"model":"gpt-6.1-terra","reasoning_effort":"low"},"authority":"final","catalogue":{"child_records":"/Users/botmateusz/.codex/sessions","evidence":"parent-call-and-child-rollout","fork_turns":"none","models":{"gpt-5.6-luna":["low","medium","high","xhigh","max","ultra"],"gpt-6-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6-luna":["low","medium","high","xhigh","max","ultra"],"gpt-6-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-terra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.3-astra":["low","medium","high","xhigh","max","ultra","persistent"]},"parent_record":"/Users/botmateusz/.codex/sessions/2026/12/14/rollout-2026-12-14T14-27-14-01a274bc-6a8c-7b22-82c1-e9f54b7de63c.jsonl","schema":"codex-native-capabilities-v1","selectors":["model","reasoning_effort"],"tool":"collaboration.spawn_agent"},"profile":"default","resolved":{"effort":"low","model":"gpt-6.1-terra"},"runtime":"codex","schema":"cardless-rung-v1","selectors":["model","effort"],"source":"contract","task_class":"synthesis/integration","tier":"standard","transport":"native"}}}
```

## Handoff
- Source: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- Scope: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- State: implemented
- Evidence: IMPL-3 implemented at `f444b62dc5ca2371c1054274c85a7ed7560fe525`; final gates and required reading recorded above.
- Next: Independent verification of IMPL-3.
