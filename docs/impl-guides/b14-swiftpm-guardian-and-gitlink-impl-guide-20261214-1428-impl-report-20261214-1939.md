# Implementation Report — b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md

**Source:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md`
**Delivery round:** 3 of 5

## Summary

- **Source guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Source report:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
- **Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
- **First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** review-cycle, selective repair
- **Verification feedback:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md`
- **Previous verification-chain head:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md`
- **Newest prior implementation evidence:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1809.md`
- **Attempted card subset:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- **Worker terminal receipts:** `.plumbrule/tmp.noindex/waves/b14-r3-w1/close-round/merged-collection.json`: one completed clean writer and integration owner
- **Integration writer:** `orchestrator:integration-w1-9a99dec97d86`
- **Ownership result:** two completed clean receipts; six changed paths covered
- **Wave gate exit status:** wave 1: 0 (marker present, log 18439B)
- **Installation:** not applicable
- **Result commit:** `9a99dec97d8633e1a98b6aef723b105f2ddc5e50`
- **Toolkit version:** 16.12.89
- **Runtime and workspace mode:** native Codex writer; shared workspace, isolated fixtures and disposable final clone
- **Reasoning tier applied:** IMPL-3 standard/promoted gpt-6.2-sol/medium
- **Agent bases:** `51c7e9e872d9021087918e91df4d198fa36f9256` → writer `28833cd4a69a6b4146a1f490731488d0e0ef47c5` → integration `9a99dec97d8633e1a98b6aef723b105f2ddc5e50`
- **Routing receipt:** `.plumbrule/tmp.noindex/waves/b14-r3-w1/tier-resolution.json` and native records
- **Cost vector:** Prompt/context bytes: 8709 B signer brief only; other context, total tokens and spend unavailable; final regression 512.0 seconds.
- **Baseline tests:** 7,399 discovered in 195 modules at `fc4b29141d1c754260d572bb7e0ca21875d080a1`; discovery only
- **Final tests:** 7,430 in 195 modules, zero failed, 512.0 seconds; exit 0 at `9a99dec97d8633e1a98b6aef723b105f2ddc5e50`; differential lane 11 green; `.plumbrule/tmp.noindex/waves/b14-r3-w1/close-round/full-gate.log`
- **Branch coverage (changed files):** branch-enabled combined coverage: codex_wave 88%, wave_driver 89%; not branch-only percentages
- **Mutation score (changed files):** not measured; independent verification owns fresh falsifiability
- **Managed-probe capacity evidence:** not measured in this round; IMPL-3 concerns gitlink integration
- **Managed-probe owner closeout:** not applicable to this round
- **Source-integrity evidence:** Prior round measured 12 worktrees beyond primary (`git worktree list --porcelain | awk '/^worktree / {n++} END {print n-1}'`), 304 impl-save tags (`git tag --list 'impl-save/*' | wc -l`), and 1 workflow branch (`git branch --list 'worktree-wf_*' | wc -l`); no fresh residue count recorded. Complete before/after source, index, config, refs and administration digests unavailable. Focused clean-host control preserved HEAD, index, pin and nested contents.
- **Final post-join global audit:** full regression and quality gates exit 0 at `9a99dec97d8633e1a98b6aef723b105f2ddc5e50`; `.plumbrule/tmp.noindex/waves/b14-r3-w1/close-round/` records; independent global managed-probe audit not recorded
- **Total cards:** 1
- **Cards merged (shared root cause):** 0

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | implemented | See IMPL-3 below. |

### IMPL-3

Detached integration applies to every admitted gitlink, including a clean nested host. Fixtures exercised pending and integrated writers, dirty and advanced hosts, recorded pins, staged and unrelated changes, and writes by the gate. The clean-host changed-pin control refused before promotion and preserved state. Independent verification remains required.

Required reading at `9a99dec97d8633e1a98b6aef723b105f2ddc5e50`:

```text
python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"
```

```text
True
```

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| Feedback | IMPL-3 | actual close and clean-host changed-pin control | integration depending on host dirt → detached integration for every admitted gitlink | valid pins captured; changed pins and unrelated dirt refused before promotion |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No mutation probes measured in this round.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"The route table has no comment block to extract.","judgment":"legitimate-why","lines":0,"path":"tests/refusal_routes_wave_driver.py","start":null},{"decision":"Keep the explanation of which consumer reports determine sweep priority.","judgment":"legitimate-why","lines":2,"path":"tests/test_refusal_route_census.py","start":825},{"decision":"The shared chain fixture has no comment block to extract.","judgment":"legitimate-why","lines":0,"path":"tests/test_wave_close_reach_chain_e2e.py","start":null},{"decision":"Keep the distinction between the commit covered by a writer receipt and a later gap.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5602},{"decision":"Keep the explanation of how the dispatcher preserves the captured index for the wave gate.","judgment":"legitimate-why","lines":5,"path":"tools/codex_wave.py","start":1288},{"decision":"Keep the publication preflight and draft-size constraints. The separate integration comment explains the need for clean capture and pin checks before promotion.","judgment":"legitimate-why","lines":8,"path":"tools/wave_driver.py","start":194}],"judgments":[{"decision":"pass","evidence":"A clean nested host can still receive a changed pin from a pending writer. Every validated gitlink now goes through detached integration. The independent clean-host reproduction that moved HEAD at 28833cd4 refused before promotion at 9a99dec9 and left HEAD, index bytes, recorded pin and nested contents intact.","rule":"Think Before Coding","subject":"tools/wave_driver.py::_integrate_with_gate_gitlinks"},{"decision":"pass","evidence":"Both CLIs use gate_gitlink_dirt for exact worktree-only changes at admitted paths. Codex reuses its integration clone, and the wave driver delegates picking and committed capture to the existing round_close implementation.","rule":"Simplicity First","subject":"tools/codex_wave.py::_integration_checkout_needs_clone"},{"decision":"pass","evidence":"All six changed files are in IMPL-3 scope. The integrator checks both indexes before fast-forwarding. Independent runs preserved host edits and pins, refused staged or unrelated tracked changes, and removed the temporary worktree on success and refusal.","rule":"Surgical Changes","subject":"tools/wave_driver.py::_integrate_in_detached_checkout"},{"decision":"pass","evidence":"Ten focused wave-driver and Codex tests passed, including refusals of exit-zero target writes. Five extra fixtures covered a clean host with a writer changing its pin, dirty already-integrated writers, advanced pending writers, a staged unrelated file and an unstaged unrelated edit. Only the two valid cases wrote captures and reached the target gate.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver_2.py::_exercise_final_gitlink_gate"}],"measurement":{"base":"51c7e9e872d9021087918e91df4d198fa36f9256","changed_paths":[{"base":{"blob_oid":"7e20f39e9ff5f742efb6789af8143ea0e2077f4c","bytes":3783,"sha256":"d1911b085e91de39b8b4cdd1386b122a8c46c9c617869a1ac28d006dd4a709db"},"head":{"blob_oid":"ddc352d0937c49423ea7e0367ac30d8f009ec966","bytes":4100,"sha256":"a55ee3450fc5d751f316dda1be31ae6f3335ec7af8a6fb17b6cf9785f01263aa"},"old_path":"tests/refusal_routes_wave_driver.py","path":"tests/refusal_routes_wave_driver.py","status":"M"},{"base":{"blob_oid":"2c0de4b670e1cadd1310aa6b17b8f813c1b1dcf1","bytes":50344,"sha256":"9e4cf09c0a5f56fae9ef43cc646f42e3db5d98f27f4bebfd1a8ddf5d5352720c"},"head":{"blob_oid":"43c444a9298ddab6c058bb47a29204ac5c749596","bytes":50436,"sha256":"51993a3cf9547cd5f8ed45375a3d466a973407b1f24745c76d1f80aa93f9903e"},"old_path":"tests/test_refusal_route_census.py","path":"tests/test_refusal_route_census.py","status":"M"},{"base":{"blob_oid":"c79b5ce28a4141ec75c1fedb34fa28eaae6bde4e","bytes":7477,"sha256":"1bea01605d80438d70acf1d81b001172a0318f984f0b4a279ae4acf9c7a4df3b"},"head":{"blob_oid":"6bdd15afb2c4f6dc87b8da4bfcad8cd926718ab1","bytes":7769,"sha256":"0b75acf35d6bb91ccc1feb33ecfbec6396750d49815ec767fce1bddf84a35581"},"old_path":"tests/test_wave_close_reach_chain_e2e.py","path":"tests/test_wave_close_reach_chain_e2e.py","status":"M"},{"base":{"blob_oid":"6a5e315a76071aa7b8bf0521fdf3e73b9beaa6dd","bytes":405269,"sha256":"f91ff0e503367481fbb844f7d4b049d7ea2e3e43bfb40d0f4b839b226976a941"},"head":{"blob_oid":"8a2a2147cd99f753e41d37788674db4b5cbb9f9f","bytes":410578,"sha256":"bd635a12e847e2db283e19273dd311e3d9976caaaad1c857cb86642b2f8426b6"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"b158f8dec6c25f0c1189ab5d22fbf0d3b3fa830f","bytes":82513,"sha256":"ecf68935801cb1494e41c71062616e5beeb759eae0dd04599d620f06b1567809"},"head":{"blob_oid":"4ca10314be2555c4699462495f249e93b7e630d0","bytes":82070,"sha256":"0efb1eb0c1f8033236a97ad8d1b07b7bc5c94690e7779bd1250a7f56792bd3ce"},"old_path":"tools/codex_wave.py","path":"tools/codex_wave.py","status":"M"},{"base":{"blob_oid":"629c49b0b9755ca0deb7cc105e6b52b46a8c4c61","bytes":497897,"sha256":"1ab8d1756c6d9c00728a1dfb936477b282f487ac653f69e0c9156396a0f05842"},"head":{"blob_oid":"4cd3ed9f1a66df8ee756e5af49b8cacc5839a2b6","bytes":503295,"sha256":"44e42610bb82ef298ac79d395a9d980c26b8394f42ae94d8ca869d9543cbbfa9"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"ddc352d0937c49423ea7e0367ac30d8f009ec966","bytes":4100,"sha256":"a55ee3450fc5d751f316dda1be31ae6f3335ec7af8a6fb17b6cf9785f01263aa"},"metrics":{"code_lines":99,"comment_lines":0,"comment_to_code":"0/99","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/refusal_routes_wave_driver.py","status":"M"},{"head":{"blob_oid":"43c444a9298ddab6c058bb47a29204ac5c749596","bytes":50436,"sha256":"51993a3cf9547cd5f8ed45375a3d466a973407b1f24745c76d1f80aa93f9903e"},"metrics":{"code_lines":1204,"comment_lines":11,"comment_to_code":"11/1204","longest_comment_block":{"end":826,"lines":2,"start":825},"parser":"python-tokenize"},"path":"tests/test_refusal_route_census.py","status":"M"},{"head":{"blob_oid":"6bdd15afb2c4f6dc87b8da4bfcad8cd926718ab1","bytes":7769,"sha256":"0b75acf35d6bb91ccc1feb33ecfbec6396750d49815ec767fce1bddf84a35581"},"metrics":{"code_lines":191,"comment_lines":0,"comment_to_code":"0/191","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/test_wave_close_reach_chain_e2e.py","status":"M"},{"head":{"blob_oid":"8a2a2147cd99f753e41d37788674db4b5cbb9f9f","bytes":410578,"sha256":"bd635a12e847e2db283e19273dd311e3d9976caaaad1c857cb86642b2f8426b6"},"metrics":{"code_lines":9523,"comment_lines":83,"comment_to_code":"83/9523","longest_comment_block":{"end":5605,"lines":4,"start":5602},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"4ca10314be2555c4699462495f249e93b7e630d0","bytes":82070,"sha256":"0efb1eb0c1f8033236a97ad8d1b07b7bc5c94690e7779bd1250a7f56792bd3ce"},"metrics":{"code_lines":2111,"comment_lines":21,"comment_to_code":"21/2111","longest_comment_block":{"end":1292,"lines":5,"start":1288},"parser":"python-tokenize"},"path":"tools/codex_wave.py","status":"M"},{"head":{"blob_oid":"4cd3ed9f1a66df8ee756e5af49b8cacc5839a2b6","bytes":503295,"sha256":"44e42610bb82ef298ac79d395a9d980c26b8394f42ae94d8ca869d9543cbbfa9"},"metrics":{"code_lines":11946,"comment_lines":205,"comment_to_code":"205/11946","longest_comment_block":{"end":201,"lines":8,"start":194},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"9a99dec97d8633e1a98b6aef723b105f2ddc5e50","repository_distribution":{"longest_comment_block":{"count":288,"max":107,"median":"2/1","p90":11},"ratio":{"count":288,"max":"127/188","median":"12549/1249712","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

First full run at `28833cd4a69a6b4146a1f490731488d0e0ef47c5` was stopped after independent diff review reproduced a clean-host pin preservation defect. Integration repaired it and the focused control passed (`.plumbrule/tmp.noindex/b14-cycle/r3-pin-integration-focused.log`). Final `python3 tools/concurrent_test_run.py` exit 0, 7,430 tests, 195 modules, 512.0 seconds; quality gate exit 0, `QUALITY GATES OK`, at `9a99dec97d8633e1a98b6aef723b105f2ddc5e50`. Records: `.plumbrule/tmp.noindex/waves/b14-r3-w1/close-round/`.

## Architectural changes

All admitted gitlinks use detached integration and committed-pin capture; both indexes are checked before promotion.

## Warnings

Independent verification has not yet assessed this implementation. Fixture evidence does not establish a live guardian result.

## CLAUDE.md Changes Made

None.

## Deviations from plan

The initial full run was stopped when diff review found a clean-host changed-pin defect. The integration owner repaired it and reran the final gates.

## Failed / skipped cards

No attempted card failed or skipped. IMPL-1 and IMPL-2 were independently verified in round 2 and were not attempted here.

## Suggested Memory Updates

None; coordinator owns cycle memory.

## Follow-up

Publish this report and independently verify IMPL-3 against its committed report and exact implementation result.

## Runtime cost receipt

```json
{"artifact_commit":"9a99dec97d8633e1a98b6aef723b105f2ddc5e50","artifact_path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md","artifact_sha256":"bf4c39fe57bd864edf523ae8b6fb54d45306eec3678eb8c95e4ab75b777f6b67","coordination":{"handoffs":1,"launches":2,"provenance":"event-identities","retries":0,"waits":0},"events":[{"id":"launch:agent-3","kind":"launch"},{"id":"launch:signer","kind":"launch"},{"id":"handoff:integration-to-signer","kind":"handoff"}],"local":{"context_bytes":{"provenance":"signer brief only; partial","value":8709},"prompt_bytes":{"provenance":"signer brief only; partial","value":8709},"wall_clock_seconds":{"provenance":"final regression only","value":512.0}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Implementation report authorship

```json
{"admission":{"finding_guard":0,"head":"9a99dec97d8633e1a98b6aef723b105f2ddc5e50","preflight":0,"report_sha256":"343684be7cce4b22a6909c01d0638b8075aa3ecc7aeef2b2ac140d68ff618653"},"contract":{"runtime_execution_sha256":"d861c01e9b7992a32757c250202393676949de009945e128bd7dcd70634c5b0d","toolkit_commit":"9a99dec97d8633e1a98b6aef723b105f2ddc5e50"},"decisions":{"card_outcomes":{"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3":"implemented"},"report_sha256":"343684be7cce4b22a6909c01d0638b8075aa3ecc7aeef2b2ac140d68ff618653","signer_run_id":"01a275da-e26f-7e33-b261-6bbc7a870d4e"},"schema":"implementation-report-authorship-v1","signer":{"launch_receipt":{"accepted_effort":"low","accepted_model":"gpt-6.1-terra","issued_at":"2026-12-14T18:40:10.200Z","launch_sha256":"0010b43129e25ec742b03f0dd439ec38d96d99fb0555dbe83fb521acdd6fc7b2","native_record":"/Users/botmateusz/.codex/sessions/2026/12/14/rollout-2026-12-14T19-40-08-01a275da-e26f-7e33-b261-6bbc7a870d4e.jsonl","no_history_run_id":"01a275da-e26f-7e33-b261-6bbc7a870d4e"},"resolution":{"arguments":{"model":"gpt-6.1-terra","reasoning_effort":"low"},"authority":"final","catalogue":{"child_records":"/Users/botmateusz/.codex/sessions","evidence":"parent-call-and-child-rollout","fork_turns":"none","models":{"gpt-5.6-luna":["low","medium","high","xhigh","max","ultra"],"gpt-6-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6-luna":["low","medium","high","xhigh","max","ultra"],"gpt-6-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-terra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.3-astra":["low","medium","high","xhigh","max","ultra","persistent"]},"parent_record":"/Users/botmateusz/.codex/sessions/2026/12/14/rollout-2026-12-14T14-27-14-01a274bc-6a8c-7b22-82c1-e9f54b7de63c.jsonl","schema":"codex-native-capabilities-v1","selectors":["model","reasoning_effort"],"tool":"collaboration.spawn_agent"},"profile":"default","resolved":{"effort":"low","model":"gpt-6.1-terra"},"runtime":"codex","schema":"cardless-rung-v1","selectors":["model","effort"],"source":"contract","task_class":"synthesis/integration","tier":"standard","transport":"native"}}}
```

## Handoff
- Source: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- Scope: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- State: implemented
- Evidence: `9a99dec97d8633e1a98b6aef723b105f2ddc5e50`; `.plumbrule/tmp.noindex/waves/b14-r3-w1/close-round/merged-collection.json` and final gate records
- Next: Publish and independently verify IMPL-3.
