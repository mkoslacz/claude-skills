# Implementation Report — b16-brain-memory-impl-guide-20261216-1112.md

**Source:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1312.md`
**Delivery round:** 3 of 5

## Summary

- **Source guide:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`
- **Source report:** `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md`
- **Goal doc:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-goal.md`
- **First guide:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261216-1111.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1312.md`
- **Previous verification-chain head:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1312.md`
- **Newest prior implementation evidence:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1239.md`
- **Attempted card subset:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3`
- **Worker terminal receipts:** Canonical wave 1 receipts reproduced in Card results.
- **Integration writer:** `orchestrator:integration-w1-fa58b2b480e8`, base `ec0039bdaff0fa04a6a35e98d936224df89ad76f`; writer and integrated head `fa58b2b480e895f48c51650f0b511f219ca5ed37`.
- **Ownership result:** One shared serial workstream; collector accepted writer and integration owner with clean closeout. No integration repairs.
- **Wave gate exit status:** wave 1: 0 (marker present, log 976B)
- **Installation:** tracked 32; claude 32; codex 32; gemini 32 — isolated installer; no live installation.
- **Result commit:** `fa58b2b480e895f48c51650f0b511f219ca5ed37`
- **Toolkit version:** 16.12.92
- **Runtime and workspace mode:** Codex native, shared serial worktree; isolated HOME and TMPDIR.
- **Reasoning tier applied:** Writer standard/default gpt-6.2-sol/low; signer gpt-6.1-terra/low.
- **Agent bases:** Writer base `ec0039bdaff0fa04a6a35e98d936224df89ad76f`, writer and integration head `fa58b2b480e895f48c51650f0b511f219ca5ed37`.
- **Routing receipt:** Two cards, one shared-path workstream; native writer gpt-6.2-sol/low. No escalation or fallback recorded.
- **Cost vector:** Writer 13:21:00 to approximately 13:23:48 CET. Prompt/context bytes: 57011 B (retained writer launch message 493 B plus bound brief 56518 B); whole-run total unmeasured. Tokens, money, complete wall time and complete coordination costs unavailable.
- **Baseline tests:** 7,466 tests across 195 modules, full gate exit 0 at prior integration head `c9c98964a3369705efc6c4bcda49e93d07c30f01`.
- **Final tests:** 7,466 tests across 195 modules, 0 failed, `python3 tools/concurrent_test_run.py` at `fa58b2b480e895f48c51650f0b511f219ca5ed37`; full gate exit 0.
- **Branch coverage (changed files):** Supplemental isolated branch instrumentation: profile.py 107/146 branches; session_quality.py 274/316; combined 381/462 (82.5%). Focused suite 107 tests, one skipped.
- **Mutation score (changed files):** not measured; no managed mutation worktree or probes authorized
- **Managed-probe capacity evidence:** not applicable; no managed probes
- **Managed-probe owner closeout:** not applicable; no managed probes
- **Source-integrity evidence:** Worktree count beyond primary: 13 before (integration capture worktree_list) and 13 after (`git worktree list --porcelain`, counted worktree lines minus one); `impl-save/*` tags: 306 (`git tag -l impl-save/*`); `worktree-wf_*` branches: 1 (`git branch --list worktree-wf_*`), measured after join. Before values for tags and branches and tracked/untracked bytes, index, config, refs and Git administration were not captured.
- **Final post-join global audit:** not separately recorded
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1` | implemented | `fa58b2b480e895f48c51650f0b511f219ca5ed37`; recorded reading below. |
| `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3` | implemented | `fa58b2b480e895f48c51650f0b511f219ca5ed37`; recorded reading below. |

### IMPL-1

Read how: `python3 -c "import json,pathlib as P,subprocess,sys,tempfile;d=P.Path(tempfile.mkdtemp());okc=d/'ok.json';badc=d/'bad.json';okc.write_text(json.dumps({'brain_memory':{'schema_version':1,'vault_root':'/tmp','profile':'brain_vault_http','brain_vault_http':{'mcp_name':'brain-vault','url':'https://mac-mini-bot.tail59dda3.ts.net:8767/mcp','timeout':30}}}));badc.write_text(json.dumps({'brain_memory':{'schema_version':1,'vault_root':'/tmp','profile':'brain_vault_http','brain_vault_http':{'mcp_name':'brain-vault','url':'http://example.com:8767/mcp','timeout':30}}}));r1=subprocess.run([sys.executable,'brain-memory/setup/profile.py','render','--config',str(okc),'--client','claude'],capture_output=True,text=True);r2=subprocess.run([sys.executable,'brain-memory/setup/profile.py','render','--config',str(okc),'--client','codex'],capture_output=True,text=True);r3=subprocess.run([sys.executable,'brain-memory/setup/profile.py','resolve','--config',str(badc)],capture_output=True,text=True);t1='brain-vault' in P.Path('brain-memory/setup/templates/claude-session-start.sh').read_text(encoding='utf-8');t2='brain-vault' in P.Path('brain-memory/setup/templates/codex-session-start.sh').read_text(encoding='utf-8');t3='brain-vault' in P.Path('brain-memory/SKILL.md').read_text(encoding='utf-8');print(r1.returncode==0 and r2.returncode==0 and r3.returncode!=0 and t1 and t2 and t3)"`

Result: `True` at `fa58b2b480e895f48c51650f0b511f219ca5ed37`.

### IMPL-3

Read how: `python3 -c "import pathlib as P,subprocess,sys,tempfile;d=P.Path(tempfile.mkdtemp());s=d/'AI'/'Sessions';s.mkdir(parents=True);(s/'2026-12-16-0900-codex-ok.md').write_text('---\ntype: ai-session\nsession_contract: 3\ndate: 2026-12-16\ntopic: Test\nrecord_type: audit\ndelivery_state: not-applicable\nsemantic_summary: OK.\n---\n# T\n');(s/'2026-12-16-0901-codex-bad.md').write_text('---\nfoo: [unclosed\n---\n# B\n');r=subprocess.run([sys.executable,'brain-memory/setup/session_quality.py','refresh-index','--vault',str(d)],text=True,capture_output=True);idx=(s/'__index.md').read_text(encoding='utf-8') if (s/'__index.md').is_file() else '';doc=P.Path('brain-memory/setup/doctor.sh').read_text(encoding='utf-8');print(r.returncode==0 and 'kind: session-index' in idx and 'notes: 2' in idx and '## Nieprzypisane' in idx and '## Recent' in idx and '--refresh-index' in doc)"`

Result: `True` at `fa58b2b480e895f48c51650f0b511f219ca5ed37`.

### Worker terminal receipts

```json
[{"actual_changed_paths":["brain-memory/setup/profile.py","brain-memory/setup/session_quality.py","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py"],"cards":["IMPL-1","IMPL-3"],"collector_status":"normal","expected_base":"ec0039bdaff0fa04a6a35e98d936224df89ad76f","final_head":"fa58b2b480e895f48c51650f0b511f219ca5ed37","owner":"01a27ecc-7c43-7333-82e1-ef6e61af3d53","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["brain-memory/setup/profile.py","brain-memory/setup/session_quality.py","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py"],"cards":[],"collector_status":"normal","expected_base":"ec0039bdaff0fa04a6a35e98d936224df89ad76f","final_head":"fa58b2b480e895f48c51650f0b511f219ca5ed37","owner":"orchestrator:integration-w1-fa58b2b480e8","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]
```

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the compatibility note identifying Python versions without tomllib.","judgment":"legitimate-why","lines":2,"path":"brain-memory/setup/profile.py","start":25},{"decision":"Keep the executable interpreter directive for the session CLI.","judgment":"legitimate-why","lines":1,"path":"brain-memory/setup/session_quality.py","start":1},{"decision":"Keep the regression rationale for a shared file without a memory namespace.","judgment":"legitimate-why","lines":9,"path":"tests/test_brain_memory_contract.py","start":1455},{"decision":"Keep the partial migration explanation that motivates exercising both configuration files.","judgment":"legitimate-why","lines":7,"path":"tests/test_brain_memory_setup_contract.py","start":1518}],"judgments":[{"decision":"pass","evidence":"Both status 200 and 202 could hide a protocol error. An empty acknowledgement is required before the doctor sends its status request.","rule":"Think Before Coding","subject":"brain-memory/setup/profile.py _http_probe"},{"decision":"pass","evidence":"Checking the node kind before flattening routes both empty and populated mismatched tags through the common per-note error path.","rule":"Simplicity First","subject":"brain-memory/setup/session_quality.py _construct_unique_mapping"},{"decision":"pass","evidence":"The controlled fixture now varies the notification acknowledgement independently of the initialize and memory_status replies. It checks the call trace stops before the last request.","rule":"Surgical Changes","subject":"tests/test_brain_memory_setup_contract.py"},{"decision":"pass","evidence":"The CLI and doctor tests check the names of malformed documents and the index projection alongside unaffected valid neighbours. The selector test also checks the exact file and parser diagnostic.","rule":"Goal-Driven Execution","subject":"tests/test_brain_memory_contract.py"}],"measurement":{"base":"ec0039bdaff0fa04a6a35e98d936224df89ad76f","changed_paths":[{"base":{"blob_oid":"acb37ec9f20600ddc51841ba09c4e6676cecf282","bytes":20418,"sha256":"25946463b42c7c92803d4c9629077c8e8f255a69127ac6242fdcb64ebc79acb8"},"head":{"blob_oid":"f7b18d6abbb00684df44c8d36c68e8428972550b","bytes":20545,"sha256":"dfe5d8af559da639d2f2247104fb5658d6f813d1f81dd188eca3a7952fc034e3"},"old_path":"brain-memory/setup/profile.py","path":"brain-memory/setup/profile.py","status":"M"},{"base":{"blob_oid":"80b9a70167bbbee618a70f2c40e969adfd39ca31","bytes":59711,"sha256":"8695f5c93f77cbc3cf1e038c8c85c30b075524fea3c77273b1eb8862481b5b6a"},"head":{"blob_oid":"b31004bd49138fec21c926bcb019a890a995a3f8","bytes":59832,"sha256":"19154b3ec6506d916be668a19c8d1cdecfd592a90c246a2822ed14110cc76824"},"old_path":"brain-memory/setup/session_quality.py","path":"brain-memory/setup/session_quality.py","status":"M"},{"base":{"blob_oid":"122ba687fd20a0a7b2af21b83ea406ae00cd2002","bytes":111704,"sha256":"0ac27a23a28a6eabf065a76e4f770604cb0d389df0e5a04ca34fb7a3b96e9b21"},"head":{"blob_oid":"43754b8f420c04db707d6802f3b0747fbc5fc55c","bytes":113029,"sha256":"26bd33c15e40dbff3c52134ca8e9aa58f39af670b8d858a8c8ef62d6d8ec2308"},"old_path":"tests/test_brain_memory_contract.py","path":"tests/test_brain_memory_contract.py","status":"M"},{"base":{"blob_oid":"57c76c04a9ac21af9b7addec58cda6300a24a608","bytes":80670,"sha256":"fe194e5e02ed2c566547247bbcb0af94612eecf802a22744bf1beb75c1119017"},"head":{"blob_oid":"6dd5e85e119510919e9cf2cf4815bc51cf49b989","bytes":82059,"sha256":"0cd9666d3ecc7e37fb2d2a9dc6f353c1b829966fb14fb64379534cf8fbff6f1c"},"old_path":"tests/test_brain_memory_setup_contract.py","path":"tests/test_brain_memory_setup_contract.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"f7b18d6abbb00684df44c8d36c68e8428972550b","bytes":20545,"sha256":"dfe5d8af559da639d2f2247104fb5658d6f813d1f81dd188eca3a7952fc034e3"},"metrics":{"code_lines":470,"comment_lines":6,"comment_to_code":"6/470","longest_comment_block":{"end":26,"lines":2,"start":25},"parser":"python-tokenize"},"path":"brain-memory/setup/profile.py","status":"M"},{"head":{"blob_oid":"b31004bd49138fec21c926bcb019a890a995a3f8","bytes":59832,"sha256":"19154b3ec6506d916be668a19c8d1cdecfd592a90c246a2822ed14110cc76824"},"metrics":{"code_lines":1629,"comment_lines":2,"comment_to_code":"2/1629","longest_comment_block":{"end":1,"lines":1,"start":1},"parser":"python-tokenize"},"path":"brain-memory/setup/session_quality.py","status":"M"},{"head":{"blob_oid":"43754b8f420c04db707d6802f3b0747fbc5fc55c","bytes":113029,"sha256":"26bd33c15e40dbff3c52134ca8e9aa58f39af670b8d858a8c8ef62d6d8ec2308"},"metrics":{"code_lines":2364,"comment_lines":59,"comment_to_code":"59/2364","longest_comment_block":{"end":1463,"lines":9,"start":1455},"parser":"python-tokenize"},"path":"tests/test_brain_memory_contract.py","status":"M"},{"head":{"blob_oid":"6dd5e85e119510919e9cf2cf4815bc51cf49b989","bytes":82059,"sha256":"0cd9666d3ecc7e37fb2d2a9dc6f353c1b829966fb14fb64379534cf8fbff6f1c"},"metrics":{"code_lines":1761,"comment_lines":70,"comment_to_code":"70/1761","longest_comment_block":{"end":1524,"lines":7,"start":1518},"parser":"python-tokenize"},"path":"tests/test_brain_memory_setup_contract.py","status":"M"}],"head":"fa58b2b480e895f48c51650f0b511f219ca5ed37","repository_distribution":{"longest_comment_block":{"count":289,"max":107,"median":"2/1","p90":11},"ratio":{"count":289,"max":"127/188","median":"3/296","p90":"3/49"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

Fresh full gate at integration head, completed 13:34:57 CET with exit 0; 7,466 tests in 445.3s across 195 modules and all published checks passed.

```json
{"argv": ["sh", "-c", "python3 tools/concurrent_test_run.py && python3 -m coverage report --include='references/finding_guard.py' --fail-under=91 && python3 -m coverage report --include='tools/*' --fail-under=83 && python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83 && python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85 && python3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95 && python3 references/finding_guard.py check --root . --base HEAD && python3 tools/skill_payload_budget.py && python3 -m ruff format --check . && python3 -m ruff check . && python3 -m mypy && git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error"], "ended_at": "2026-12-16T12:34:57Z", "environment": {"CI": null, "LANG": "sha256:297f792bd0768734cdd318f150dea7c95b8ea4d5e61328884748382fc8e10a29", "LC_ALL": "sha256:99fed2d548c2eb1022f4067f97fe838a2c3ea60ee0e0f53086788505c3ababad", "LC_CTYPE": "sha256:99fed2d548c2eb1022f4067f97fe838a2c3ea60ee0e0f53086788505c3ababad", "LIFECYCLE_GATE_SCOPE": null, "LIFECYCLE_GATE_STAGED_PATHS": null, "NODE_OPTIONS": null, "NODE_PATH": null, "PATH": "sha256:6255c1170fdd7fa80ca30bdceb1ae033333cc3c96cc423c24a6326c2d92952d8", "PLUMBRULE_PYTHON": "sha256:b97e084f39ae349128a0901451e5c0a0c6117efdccc48aae497a576a8578ecaa", "PYTHONHASHSEED": null, "PYTHONHOME": null, "PYTHONPATH": null, "TZ": null, "VIRTUAL_ENV": null}, "executables": {"git": {"path": "/usr/bin/git", "sha256": "ed6f5284033aa2aae6a58427c25ba3ab119947b40365627b24e5d51a4b70a1cd"}, "node": {"path": "/opt/homebrew/Cellar/node/26.15.0/bin/node", "sha256": "d43ee9b814f9cfa96b87fb42325cedeecd7f16d4e3883f823dcf3f4073241cc9"}, "sh": {"path": "/bin/sh", "sha256": "f338dc2ba97328cb8aa29c57a348abf3267de71ef42ee1adf293b179542f2962"}, "shellcheck": {"path": "/opt/homebrew/Cellar/shellcheck/0.12.0/bin/shellcheck", "sha256": "6af507d793f62f5b3ba804d9cf270aa31fb54c6ab5647933205fc9f4db74109b"}, "xargs": {"path": "/usr/bin/xargs", "sha256": "f6adc50116e2d48de1a3c63e26f89212579b23ef3d3d24f3bfdf738ee45884ff"}}, "exit": 0, "gates": ["full regression", "quality gates"], "last_line": "Success: no issues found in 62 source files", "log_bytes": 25773, "log_sha256": "6c12240943c88741f01defd5e13ed002c2ad3934ac45c0037da7f4d4b2061560", "measured": "fa58b2b480e895f48c51650f0b511f219ca5ed37", "pythons": {"python3": {"distributions": 13, "distributions_sha256": "c705d8548cd876f8d9388e0c46724b8c39d7a7844d100ab3739365001b41c444", "path": "/opt/homebrew/Cellar/python@3.14/3.14.11/Frameworks/Python.framework/Versions/3.14/bin/python3.14", "version": "3.14.11 (main, Dec  8 2026, 12:24:15) [Clang 21.0.0 (clang-2100.4.1.1)]"}}, "schema": "full-gate-run-v1", "started_at": "2026-12-16T12:24:24Z"}
```

## Architectural changes

The HTTP probe requires an empty notification acknowledgement before continuing. YAML mapping construction checks node kind before flattening and routes malformed tagged nodes to the existing per-note error path.

## Warnings

No live installation or real-vault verification occurred. Independent verification remains required.

## CLAUDE.md Changes Made

None.

## Deviations from plan

No managed mutation probes were run; no managed mutation worktree was authorized. No integration repairs.

## Failed / skipped cards

None.

## Suggested Memory Updates

None.

## Follow-up

Run fresh independent verification: `/impl-verify docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md`.

## Implementation report authorship

```json
{"admission":{"finding_guard":0,"head":"fa58b2b480e895f48c51650f0b511f219ca5ed37","preflight":0,"report_sha256":"0a9bd5003fcce5359e41b3b79c18d6f631271a23a350882193c9ab598b07ae76"},"contract":{"runtime_execution_sha256":"c9d19c20efcc6604dafebc390772d386c8b1fe072f688dbd937c025d058a598e","toolkit_commit":"fa58b2b480e895f48c51650f0b511f219ca5ed37"},"decisions":{"card_outcomes":{"docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1":"implemented","docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3":"implemented"},"report_sha256":"0a9bd5003fcce5359e41b3b79c18d6f631271a23a350882193c9ab598b07ae76","signer_run_id":"01a27ed0-106c-7860-b70f-311e3ecf7a1c"},"schema":"implementation-report-authorship-v1","signer":{"launch_receipt":{"accepted_effort":"low","accepted_model":"gpt-6.1-terra","issued_at":"2026-12-16T12:24:55.861Z","launch_sha256":"0a5e39b6373b5818e451357ce3a8d364464b15145ffe5df8fa5c02bcfac14899","native_record":"/Users/botmateusz/.codex/sessions/2026/12/16/rollout-2026-12-16T13-24-54-01a27ed0-106c-7860-b70f-311e3ecf7a1c.jsonl","no_history_run_id":"01a27ed0-106c-7860-b70f-311e3ecf7a1c"},"resolution":{"arguments":{"model":"gpt-6.1-terra","reasoning_effort":"low"},"authority":"final","catalogue":{"child_records":"/Users/botmateusz/.codex/sessions/2026/12/16","evidence":"parent-call-and-child-rollout","fork_turns":"none","models":{"gpt-5.6-luna":["low","medium","high","xhigh","max"],"gpt-6-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6-luna":["low","medium","high","xhigh","max"],"gpt-6-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-terra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.3-astra":["low","medium","high","xhigh","max","ultra","persistent"]},"parent_record":"/Users/botmateusz/.codex/sessions/2026/12/16/rollout-2026-12-16T11-10-47-01a27e55-47a8-7f21-b772-2c532920596a.jsonl","schema":"codex-native-capabilities-v1","selectors":["model","reasoning_effort"],"tool":"collaboration.spawn_agent"},"profile":"default","resolved":{"effort":"low","model":"gpt-6.1-terra"},"runtime":"codex","schema":"cardless-rung-v1","selectors":["model","effort"],"source":"contract","task_class":"synthesis/integration","tier":"high","transport":"native"}}}
```

## Handoff
- Source: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`
- Scope: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3`
- State: implemented
- Evidence: `fa58b2b480e895f48c51650f0b511f219ca5ed37`; two recorded readings returned `True`
- Next: /impl-verify docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md
