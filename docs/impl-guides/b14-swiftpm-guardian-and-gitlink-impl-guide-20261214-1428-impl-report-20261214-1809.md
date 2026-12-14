# Implementation Report — b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md

**Source:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1653.md`
**Delivery round:** 2 of 5

## Summary

- **Source guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Source report:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
- **Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
- **First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** review-cycle, selective repair
- **Verification feedback:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1653.md`
- **Previous verification-chain head:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1653.md`
- **Newest prior implementation evidence:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1618.md`
- **Attempted card subset:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- **Worker terminal receipts:** `.plumbrule/tmp.noindex/waves/b14-r2-w1-admitted/close-round/merged-collection.json`: three completed clean writers and integration owner
- **Integration writer:** `orchestrator:integration-w1-875cd0869ed8`
- **Ownership result:** four admitted receipts, complete and clean; all eleven changed paths covered
- **Wave gate exit status:** wave 1: 0 (marker present, log 18439B)
- **Installation:** not applicable
- **Result commit:** `875cd0869ed810e4e7874b1e30b4d2a66604965e`
- **Toolkit version:** 16.12.89
- **Runtime and workspace mode:** native Codex writers; shared workspace, isolated fixture and disposable final clone
- **Reasoning tier applied:** IMPL-1 and IMPL-3 standard/promoted gpt-6.2-sol/medium; IMPL-2 high/promoted gpt-6.3-astra/xhigh
- **Agent bases:** `a27755c46b57d2bd1abc18cb32fdae8673c44741` → `f308d0dc80a9c5fc530386e50ed63209fb23355b` → `8b5167a8fea06882f83f4e80b49be46b1ed01d28` → `53d8b034df7bc38dbc984c5abdc8236e790211fd`; integration `875cd0869ed810e4e7874b1e30b4d2a66604965e`
- **Routing receipt:** `.plumbrule/tmp.noindex/waves/b14-r2-w1-admitted/tier-resolution.json` and native records
- **Cost vector:** Prompt/context bytes: 10557 B signer brief only; other context and total tokens and spend unavailable; final regression 477.5 seconds.
- **Baseline tests:** 7,399 discovered in 195 modules at `fc4b29141d1c754260d572bb7e0ca21875d080a1`; discovery only
- **Final tests:** 7,424 in 195 modules, zero failed, 477.5 seconds; exit 0 at `875cd0869ed810e4e7874b1e30b4d2a66604965e`; `.plumbrule/tmp.noindex/waves/b14-r2-w1-admitted/close-round/full-gate.log`
- **Branch coverage (changed files):** branch-enabled combined coverage: probe_runner 88%, guardian_host 96%, codex_wave 88%, scratch_workspace 88%; not branch-only percentages
- **Mutation score (changed files):** not measured; independent verification owns fresh falsifiability
- **Managed-probe capacity evidence:** controlled managed mutation and native case admitted; see writer ledger `/tmp/plumbrule-writer-checks/41f608ab398a121e-agent-1.jsonl`; numerical capacity not reported here
- **Managed-probe owner closeout:** fixture source and owner state preserved; see writer ledger and `r2-signer-writer-facts.json`
- **Source-integrity evidence:** Clean workspace closeout in admitted receipts. Prior round measured 12 worktrees beyond primary (`git worktree list --porcelain | awk '/^worktree / {n++} END {print n-1}'`), 304 impl-save tags (`git tag --list 'impl-save/*' | wc -l`), and 1 workflow branch (`git branch --list 'worktree-wf_*' | wc -l`); no fresh residue count recorded. Complete before/after source, index, config, refs and administration digests unavailable.
- **Final post-join global audit:** full regression and quality gates exit 0 at `875cd0869ed810e4e7874b1e30b4d2a66604965e`; `.plumbrule/tmp.noindex/waves/b14-r2-w1-admitted/close-round/` records; independent global managed-probe audit not recorded
- **Total cards:** 3
- **Cards merged (shared root cause):** 0

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1` | implemented | See IMPL-1 below. |
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2` | implemented | See IMPL-2 below. |
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | implemented | See IMPL-3 below. |

### IMPL-1

Dependent build-to-test state is retained within the lease, and external native cache denial is classified even when the child exits 0. Controlled fixture succeeded; native case refused with the original diagnostic, so native successful mutation is not established.

Required reading at `875cd0869ed810e4e7874b1e30b4d2a66604965e`:

```text
python3 -c "import ast,pathlib as P;tree=ast.parse(P.Path('tools/probe_runner.py').read_text(encoding='utf-8'));strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_run');popen_kw={k.arg for n in ast.walk(fn) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='Popen' for k in n.keywords if k.arg};print({'CLANG_MODULE_CACHE_PATH','SWIFTPM_MODULECACHE_OVERRIDE','--disable-sandbox'}.issubset(strs),{'env'}.issubset(popen_kw))"
```

```text
True True
```

### IMPL-2

The installed wrapper passes literal trailing semicolons in reports and notices across ordinary and restricted client fixtures; restricted hello and question remain refused.

Required reading at `875cd0869ed810e4e7874b1e30b4d2a66604965e`:

```text
python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import guardian_host as GH;gm=P.Path('references/guardian-mode.md');C={c.content for t in MarkdownIt().parse(gm.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(GH.SESSION=='plumbrule-guardian',{'single-host-guardian'}.issubset(C))"
```

```text
True True
```

### IMPL-3

Final integration captures exact validated gitlinks in a temporary clone of integrated HEAD. Dirty and advanced nested hosts use the committed pin; staged pins, unrelated dirt and a gate that dirties the clone refuse.

Required reading at `875cd0869ed810e4e7874b1e30b4d2a66604965e`:

```text
python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"
```

```text
True
```

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| Feedback | IMPL-1 | managed Swift fixture | phase scratch lost → build output retained | controlled fixture passed; native refusal remains |
| Feedback | IMPL-2 | copied wrapper exchange | punctuation refused → literal message accepted | isolated pairings passed |
| Feedback | IMPL-3 | real integrated close fixture | dirty gitlink refused → exact committed pin captured | fixture passed and dirty gate refused |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the explanation for exposing only Git in the child PATH. Prepending the entire Xcode bin directory changed Python resolution.","judgment":"legitimate-why","lines":9,"path":"references/scratch_workspace.py","start":4683},{"decision":"Keep the reason for literal fixture paths and bodies. The AST reader must see the path beside the write.","judgment":"legitimate-why","lines":10,"path":"tests/test_codex_wave.py","start":65},{"decision":"Keep the warning that a clean stat cache can prevent the fixture from exercising an index refresh.","judgment":"legitimate-why","lines":10,"path":"tests/test_foreign_repo_gate.py","start":399},{"decision":"Keep the assertion-led tests. No comment block exists to extract.","judgment":"legitimate-why","lines":0,"path":"tests/test_guardian_host.py","start":null},{"decision":"Keep the copied-wrapper assertions. There is no measured comment block.","judgment":"legitimate-why","lines":0,"path":"tests/test_guardian_register.py","start":null},{"decision":"Keep the distinction between an executable that never starts and a silent successful process. These exercise different collection paths.","judgment":"legitimate-why","lines":17,"path":"tests/test_probe_runner.py","start":2759},{"decision":"Keep the explanation of why the fixture checks every materializing argv for submodule recursion control.","judgment":"legitimate-why","lines":4,"path":"tests/test_scratch_workspace_contract.py","start":811},{"decision":"Keep the measured dispatcher note because the wave gate later checks the captured entries. Also keep the new two lines at 1394 explaining the index column and exact gitlink exception.","judgment":"legitimate-why","lines":5,"path":"tools/codex_wave.py","start":1288},{"decision":"Keep the executable shebang because the installed wrapper starts Python in isolated mode.","judgment":"legitimate-why","lines":1,"path":"tools/guardian_host.py","start":1},{"decision":"Keep the existing Node title counterexamples. They explain the false matches that a looser declaration reader would admit and are outside the Swift repair.","judgment":"legitimate-why","lines":25,"path":"tools/probe_runner.py","start":108}],"judgments":[{"decision":"pass","evidence":"Default scratch storage lasts through a build and its dependent test. Each step retains private caches and each phase owns a fresh directory. An observed native denial blocks the phase even with a successful exit or a failing XCTest. The reader is unchanged since 53d8b034. At that commit it classified all four hash-checked output pairs retained in b14-swift-shim-final-result.json from 5a667f8d as swift-tool-write-refused, with the original xcrun_db line and recovery for swift and xcrun on exits 0 and 1. This was a replay. It establishes no native cache relocation or successful native mutation.","rule":"Think Before Coding","subject":"tools/probe_runner.py::_run and _managed_swift_failure, references/managed-probe-worktrees.md"},{"decision":"pass","evidence":"The fixed commands validate arity, binding, kind and request separately from the nonblank message argument. The existing envelope carries literal text. One byte count defines both ID generators and the inbox grammar. The copied wrapper in tests/test_guardian_register.py exchanged console.log(1); and received; unchanged across same-runtime and cross-runtime pairs, including report-only Codex. Temporary homes and stub executables isolated this test from live guardians. The bridge and fixtures match the tested blobs at 53d8b034.","rule":"Simplicity First","subject":"tools/guardian_host.py::run, _open_message and _exchange"},{"decision":"pass","evidence":"Only a worktree modification at an exact validated gitlink triggers capture in a temporary clone of the integrated HEAD. The final gate retains its independent clone and pin check. All eleven paths are in card scope. The only follow-up change at 875cd086 filters receipts by final HEAD and compares their full path lists for equality. The original classification at line 1994 reproduced once against both the round and rule bases and fell to zero on the replacement. The assertion accepted the expected file and rejected a missing or duplicate receipt, a wrong head, a wrong path and an extra path. No rule exemption or gate change.","rule":"Surgical Changes","subject":"tools/codex_wave.py::_integration_checkout_needs_clone, close_integration and tests/test_codex_wave.py:1994-1999"},{"decision":"pass","evidence":"Eleven focused tests passed at 53d8b034. A Darwin lease with deterministic tools consumed the preceding build map at --skip-build, isolated baseline from mutation and restored the source. Cache denials in either phase and a terminal UI case yielded actionable refusals with no red tests. At 875cd086 both Codex gitlink CLI tests and the whole-tree prospective assertion check passed in 19.990 s. Real integration and target capture read detached pinned bytes from clean, modified and advanced nested repositories. The index and nested host state survived. Staged pins and unrelated dirt refused before the gate, and a gate writing the nested file failed despite exit 0. This scope excludes full regression and protected verification.","rule":"Goal-Driven Execution","subject":"tests/test_foreign_repo_gate.py::test_foreign_swift_package_uses_the_generated_probe_and_lease and tests/test_codex_wave.py::test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates"}],"measurement":{"base":"a27755c46b57d2bd1abc18cb32fdae8673c44741","changed_paths":[{"base":{"blob_oid":"a476d79466340ec6868ce7dbfa337ce97d66c8fa","bytes":12060,"sha256":"2972c432a8abe51775be5395797d5cc3d74bb0523ee4630b8b75064725d8cd16"},"head":{"blob_oid":"5ee1e6bbfcf772653821e762503dd3608b1912ff","bytes":12234,"sha256":"f75a64a7d2b7d23b4b9f501b22aca2dab35c0f0b8c63eddebc9bb3e3926c83d6"},"old_path":"references/managed-probe-worktrees.md","path":"references/managed-probe-worktrees.md","status":"M"},{"base":{"blob_oid":"0e1943f5b2086c446f7b8cbab54439709d7c4a72","bytes":291970,"sha256":"25d23dbcc78ab039e209b744e0acf04c2b3c5e9584daadb044cd1295fc861774"},"head":{"blob_oid":"430c9242935ac558f88040c342820f1d32002bac","bytes":292122,"sha256":"3e1b9f53b5516a736891f70882bf1c996941e5c4de542f6055fa17446db83a82"},"old_path":"references/scratch_workspace.py","path":"references/scratch_workspace.py","status":"M"},{"base":{"blob_oid":"b1310432892ff1657c56ca10e5cdd3057c78c629","bytes":203819,"sha256":"f6b7c382b84c9ef0b7182e68a9eb25f71a813b9d760e9e78de97119465422885"},"head":{"blob_oid":"0e9d0b247831c85c0d25eca3795b377a977c9554","bytes":207241,"sha256":"fdc60f1a8e910ad844b530a5c58a161625f4c6d863e48ae703177197007d7406"},"old_path":"tests/test_codex_wave.py","path":"tests/test_codex_wave.py","status":"M"},{"base":{"blob_oid":"674495dbce9f653f007645b9b40710b6166a7664","bytes":98444,"sha256":"e16f1e79df084c9ba7326496a03485e5cca5d42748fc9d11850dd129faf6fe17"},"head":{"blob_oid":"6c0d83eac3849a599443c6262799a4fd4a97e250","bytes":100542,"sha256":"97fb9b371b63302cdd3e5849bf269921554b986964c079288342df9972ab6e3a"},"old_path":"tests/test_foreign_repo_gate.py","path":"tests/test_foreign_repo_gate.py","status":"M"},{"base":{"blob_oid":"7f707170f9a827077341637276c08119546dff44","bytes":36612,"sha256":"8b082d70ed58674d640af140d6c2dd1f92bcf735b4d78a78b88fcd0234547788"},"head":{"blob_oid":"ca06d15ece46542dd091ad345ea67e1cd7c8df5d","bytes":39338,"sha256":"31c7ce326f69e55f3390220146e1c1a435a83e57bc4e96a090b2d2d7bce4c1c1"},"old_path":"tests/test_guardian_host.py","path":"tests/test_guardian_host.py","status":"M"},{"base":{"blob_oid":"cb16b3f731fd8302537eb1c5f7ef704cfc8345e5","bytes":37636,"sha256":"4caa35bfe5a8f2a5fe57e386d708b670375615f0943ecd3d3e85ce64c6fd9821"},"head":{"blob_oid":"ce276e28ffb880ad999109534281322342d4a11b","bytes":37870,"sha256":"572557a01d847e7d80bdcc57ea7ab91b7a2a169260ea25b192dacab45ce1a7b1"},"old_path":"tests/test_guardian_register.py","path":"tests/test_guardian_register.py","status":"M"},{"base":{"blob_oid":"9ae4546f079abf8bdd74805ae7e53357523b42e6","bytes":284736,"sha256":"cda8b6ddc9610a03b35ac08d2a2ab55aa06f6add9fe4ae3ae4b15bea44678fb1"},"head":{"blob_oid":"d6fad0f6871c0d49aa04d0ba229a5304e8478bc7","bytes":285423,"sha256":"4426a3c22779f179562b8261b0918bb1772dc30a05683e86b8f3d8f1b338d4d4"},"old_path":"tests/test_probe_runner.py","path":"tests/test_probe_runner.py","status":"M"},{"base":{"blob_oid":"f2c4f05bdb609d7eb4a1caf7bec9ec24873ae83c","bytes":280821,"sha256":"c08f9ab58efa173f5e0ffb2c4a5db380f1f7addd504965e1da52423fecc453e1"},"head":{"blob_oid":"fd1ec18a60346907a66800c286a3677607ab2738","bytes":280887,"sha256":"cdb7bc851ca23e71142e3778bfc8a85cd707334a4de85621c54c429bfdc0d6c3"},"old_path":"tests/test_scratch_workspace_contract.py","path":"tests/test_scratch_workspace_contract.py","status":"M"},{"base":{"blob_oid":"5ca87eafda821b070204086b9e6621bd05e6e7ec","bytes":80840,"sha256":"9f4b37dbc70fa731e16cde179e2bf16625ab33e4c164cefe3c4ceb2b032daa17"},"head":{"blob_oid":"b158f8dec6c25f0c1189ab5d22fbf0d3b3fa830f","bytes":82513,"sha256":"ecf68935801cb1494e41c71062616e5beeb759eae0dd04599d620f06b1567809"},"old_path":"tools/codex_wave.py","path":"tools/codex_wave.py","status":"M"},{"base":{"blob_oid":"24692f7eb1a6d503afd70f59928893225df70ce9","bytes":22323,"sha256":"0db0d25dc7bb282011e77078e188d5392c85d1c71c443cc1424a8c18fd2fb3ad"},"head":{"blob_oid":"a80afff1d19bd03d30e359a57eea0205ae89a903","bytes":22554,"sha256":"6105eafe9518e53fb9572d083dc62c65c3b2cbe1959ed799649cd7d1d3ca9018"},"old_path":"tools/guardian_host.py","path":"tools/guardian_host.py","status":"M"},{"base":{"blob_oid":"f0baa9f7b4ffe63289b763b16220acb8a1556b86","bytes":175018,"sha256":"823a3b86857cc34037d23ba576d0736e6330462676cb4bed7fbe586faeb3c192"},"head":{"blob_oid":"f2ac78db67a798b802dd5a5967583c217553406a","bytes":175581,"sha256":"a3f366295c28351a6873c47724f0998438d25ab3040ef25b932d0a50a8c438e6"},"old_path":"tools/probe_runner.py","path":"tools/probe_runner.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"430c9242935ac558f88040c342820f1d32002bac","bytes":292122,"sha256":"3e1b9f53b5516a736891f70882bf1c996941e5c4de542f6055fa17446db83a82"},"metrics":{"code_lines":6619,"comment_lines":135,"comment_to_code":"135/6619","longest_comment_block":{"end":4691,"lines":9,"start":4683},"parser":"python-tokenize"},"path":"references/scratch_workspace.py","status":"M"},{"head":{"blob_oid":"0e9d0b247831c85c0d25eca3795b377a977c9554","bytes":207241,"sha256":"fdc60f1a8e910ad844b530a5c58a161625f4c6d863e48ae703177197007d7406"},"metrics":{"code_lines":4712,"comment_lines":74,"comment_to_code":"74/4712","longest_comment_block":{"end":74,"lines":10,"start":65},"parser":"python-tokenize"},"path":"tests/test_codex_wave.py","status":"M"},{"head":{"blob_oid":"6c0d83eac3849a599443c6262799a4fd4a97e250","bytes":100542,"sha256":"97fb9b371b63302cdd3e5849bf269921554b986964c079288342df9972ab6e3a"},"metrics":{"code_lines":2169,"comment_lines":52,"comment_to_code":"52/2169","longest_comment_block":{"end":408,"lines":10,"start":399},"parser":"python-tokenize"},"path":"tests/test_foreign_repo_gate.py","status":"M"},{"head":{"blob_oid":"ca06d15ece46542dd091ad345ea67e1cd7c8df5d","bytes":39338,"sha256":"31c7ce326f69e55f3390220146e1c1a435a83e57bc4e96a090b2d2d7bce4c1c1"},"metrics":{"code_lines":946,"comment_lines":0,"comment_to_code":"0/946","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/test_guardian_host.py","status":"M"},{"head":{"blob_oid":"ce276e28ffb880ad999109534281322342d4a11b","bytes":37870,"sha256":"572557a01d847e7d80bdcc57ea7ab91b7a2a169260ea25b192dacab45ce1a7b1"},"metrics":{"code_lines":839,"comment_lines":0,"comment_to_code":"0/839","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/test_guardian_register.py","status":"M"},{"head":{"blob_oid":"d6fad0f6871c0d49aa04d0ba229a5304e8478bc7","bytes":285423,"sha256":"4426a3c22779f179562b8261b0918bb1772dc30a05683e86b8f3d8f1b338d4d4"},"metrics":{"code_lines":5593,"comment_lines":220,"comment_to_code":"220/5593","longest_comment_block":{"end":2775,"lines":17,"start":2759},"parser":"python-tokenize"},"path":"tests/test_probe_runner.py","status":"M"},{"head":{"blob_oid":"fd1ec18a60346907a66800c286a3677607ab2738","bytes":280887,"sha256":"cdb7bc851ca23e71142e3778bfc8a85cd707334a4de85621c54c429bfdc0d6c3"},"metrics":{"code_lines":6151,"comment_lines":110,"comment_to_code":"110/6151","longest_comment_block":{"end":814,"lines":4,"start":811},"parser":"python-tokenize"},"path":"tests/test_scratch_workspace_contract.py","status":"M"},{"head":{"blob_oid":"b158f8dec6c25f0c1189ab5d22fbf0d3b3fa830f","bytes":82513,"sha256":"ecf68935801cb1494e41c71062616e5beeb759eae0dd04599d620f06b1567809"},"metrics":{"code_lines":2123,"comment_lines":23,"comment_to_code":"23/2123","longest_comment_block":{"end":1292,"lines":5,"start":1288},"parser":"python-tokenize"},"path":"tools/codex_wave.py","status":"M"},{"head":{"blob_oid":"a80afff1d19bd03d30e359a57eea0205ae89a903","bytes":22554,"sha256":"6105eafe9518e53fb9572d083dc62c65c3b2cbe1959ed799649cd7d1d3ca9018"},"metrics":{"code_lines":637,"comment_lines":1,"comment_to_code":"1/637","longest_comment_block":{"end":1,"lines":1,"start":1},"parser":"python-tokenize"},"path":"tools/guardian_host.py","status":"M"},{"head":{"blob_oid":"f2ac78db67a798b802dd5a5967583c217553406a","bytes":175581,"sha256":"a3f366295c28351a6873c47724f0998438d25ab3040ef25b932d0a50a8c438e6"},"metrics":{"code_lines":3699,"comment_lines":153,"comment_to_code":"153/3699","longest_comment_block":{"end":132,"lines":25,"start":108},"parser":"python-tokenize"},"path":"tools/probe_runner.py","status":"M"}],"head":"875cd0869ed810e4e7874b1e30b4d2a66604965e","repository_distribution":{"longest_comment_block":{"count":288,"max":107,"median":"2/1","p90":11},"ratio":{"count":288,"max":"127/188","median":"2351/230288","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

First gate at `53d8b034df7bc38dbc984c5abdc8236e790211fd`: 7,424 tests, one failure in prose-presence assertion census. Integration repaired the test assertion only in `875cd0869ed810e4e7874b1e30b4d2a66604965e`. Final `python3 tools/concurrent_test_run.py` exit 0, 7,424 tests; quality gate exit 0, `QUALITY GATES OK`. Logs and records: `.plumbrule/tmp.noindex/waves/b14-r2-w1-admitted/close-round/`.

## Architectural changes

Swift phases retain a lease-owned build directory; guardian preserves literal message text; integration captures validated gitlinks from the committed pin.

## Warnings

Native xcrun attempted an external cache refresh and was refused, even though its child baseline exited 0. The classification preserves the diagnostic; it does not demonstrate native cache relocation or successful native mutation. No live guardian was exercised.

## CLAUDE.md Changes Made

None.

## Deviations from plan

An earlier writer batch lacked admitted receipts because its declaration followed launch; its candidate hunks were independently accepted or refined by the admitted writers. The first full gate failed; the integration owner repaired the test-only assertion and reran the gates.

## Failed / skipped cards

None skipped; all three require independent verification.

## Suggested Memory Updates

None; coordinator owns cycle memory.

## Follow-up

Publish this report and launch independent verification against its committed report and exact implementation result.

## Runtime cost receipt

```json
{"artifact_commit":"875cd0869ed810e4e7874b1e30b4d2a66604965e","artifact_path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1809.md","artifact_sha256":"2374155f76bd99b3ea16f79484747abfe012dd73c47d6fcde6bec290ca305c07","coordination":{"handoffs":1,"launches":4,"provenance":"event-identities","retries":0,"waits":0},"events":[{"id":"launch:agent-1","kind":"launch"},{"id":"launch:agent-2","kind":"launch"},{"id":"launch:agent-3","kind":"launch"},{"id":"launch:signer","kind":"launch"},{"id":"handoff:integration-to-signer","kind":"handoff"}],"local":{"context_bytes":{"provenance":"signer brief only; partial","value":10557},"prompt_bytes":{"provenance":"signer brief only; partial","value":10557},"wall_clock_seconds":{"provenance":"final regression only","value":477.5}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Implementation report authorship

```json
{"admission":{"finding_guard":0,"head":"875cd0869ed810e4e7874b1e30b4d2a66604965e","preflight":0,"report_sha256":"72d1b9e89079bafc0cdbcb4c9124cb049f454c91c8512a62c1ddca288fcde1fc"},"contract":{"runtime_execution_sha256":"d861c01e9b7992a32757c250202393676949de009945e128bd7dcd70634c5b0d","toolkit_commit":"875cd0869ed810e4e7874b1e30b4d2a66604965e"},"decisions":{"card_outcomes":{"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1":"implemented","docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2":"implemented","docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3":"implemented"},"report_sha256":"72d1b9e89079bafc0cdbcb4c9124cb049f454c91c8512a62c1ddca288fcde1fc","signer_run_id":"01a27588-223e-76f2-a45c-8b9374a4f8bc"},"schema":"implementation-report-authorship-v1","signer":{"launch_receipt":{"accepted_effort":"low","accepted_model":"gpt-6.1-terra","issued_at":"2026-12-14T17:09:47.133Z","launch_sha256":"24f6f8306c7ae24ac1feac43babac063290a079fff1a1c2bc7fd891d2e2967c8","native_record":"/Users/botmateusz/.codex/sessions/2026/12/14/rollout-2026-12-14T18-09-45-01a27588-223e-76f2-a45c-8b9374a4f8bc.jsonl","no_history_run_id":"01a27588-223e-76f2-a45c-8b9374a4f8bc"},"resolution":{"arguments":{"model":"gpt-6.1-terra","reasoning_effort":"low"},"authority":"final","catalogue":{"child_records":"/Users/botmateusz/.codex/sessions","evidence":"parent-call-and-child-rollout","fork_turns":"none","models":{"gpt-5.6-luna":["low","medium","high","xhigh","max","ultra"],"gpt-6-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6-luna":["low","medium","high","xhigh","max","ultra"],"gpt-6-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.1-terra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-astra":["low","medium","high","xhigh","max","ultra"],"gpt-6.2-sol":["low","medium","high","xhigh","max","ultra"],"gpt-6.3-astra":["low","medium","high","xhigh","max","ultra","persistent"]},"parent_record":"/Users/botmateusz/.codex/sessions/2026/12/14/rollout-2026-12-14T14-27-14-01a274bc-6a8c-7b22-82c1-e9f54b7de63c.jsonl","schema":"codex-native-capabilities-v1","selectors":["model","reasoning_effort"],"tool":"collaboration.spawn_agent"},"profile":"default","resolved":{"effort":"low","model":"gpt-6.1-terra"},"runtime":"codex","schema":"cardless-rung-v1","selectors":["model","effort"],"source":"contract","task_class":"synthesis/integration","tier":"standard","transport":"native"}}}
```

## Handoff
- Source: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- Scope: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- State: implemented
- Evidence: `875cd0869ed810e4e7874b1e30b4d2a66604965e`; `.plumbrule/tmp.noindex/waves/b14-r2-w1-admitted/close-round/merged-collection.json` and final gate records
- Next: Publish and independently verify all three attempted cards.
