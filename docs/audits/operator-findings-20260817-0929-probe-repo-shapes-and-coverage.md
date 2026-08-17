# Operator findings — probe repo shapes and managed-probe coverage

**Generated:** 2026-08-17 09:29:11
**Source:** operator request — make the common repository shapes stop refusing, and close the unmeasured branches in the module that runs destructive Git verbs
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` at `02e1792`

## Context measured before writing this report

`git worktree add` honours a per-command `-c filter.<name>.smudge=cat -c filter.<name>.process=`
override, and the result is the raw blob. Measured on a disposable repository whose `.gitattributes`
declared `a.txt filter=expando` with an expanding smudge program: the blob is 18 bytes; an ambient
checkout produced **43 bytes** and executed the project's smudge program; the neutralised checkout
produced **exactly 18 bytes** and executed nothing. That single mechanism removes the reason two of
the refusals below exist, and it removes an execution path at the same time — a custom filter is
project-controlled code, and today the estimator refuses it precisely because its output cannot be
bounded, having already decided that running it is not acceptable.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ medium | 8. Defensive / 5. Security | A repository declaring **any** checkout filter is refused before allocation — `filter=lfs` by name and every other filter as "custom checkout filters cannot be estimated safely". Both refusals exist because the smudge output size cannot be bounded from Git metadata, and the LFS one additionally because smudge writes into shared `.git/lfs`. Requested outcome: neutralise every declared filter per command at checkout and at every `reset --hard`, so the workspace materialises the raw blob at exactly its known size, no project filter program executes, and no shared Git administration is written. Both shapes then admit. Record the neutralised filter names in the estimate's `method`. |
| OP-02 | ⚠️ medium | 10. Configuration | A repository with `core.sparseCheckout` enabled is refused before allocation, because `git worktree add` copies `info/sparse-checkout` and the full-tree estimate would describe a tree that never materialises. But sparse checkout materialises a **subset**, so the full-tree figure is already an upper bound and never under-reports. Requested outcome: admit, record in `method` that sparse checkout is enabled and the estimate is a full-tree upper bound, and add a post-allocation check that every required regular path — probe targets and declared overlays — actually exists in the materialised checkout, refusing by name when one does not. The real risk sparse checkout carries is a probe target outside the cone, and that check is what names it. |
| OP-03 | ⚠️ medium | 10. Configuration | A path declaring `working-tree-encoding` is refused before allocation because a re-encode's output size depends on the blob's own code points. It is nevertheless boundable: any encoding Git can target through iconv emits at most four bytes per Unicode code point, and a UTF-8 blob carries at least one byte per code point, so four times the blob size plus a byte-order mark is an upper bound for every target encoding. Requested outcome: bound it with that derivation written beside it and counted in `method`, the way the CRLF and `$Id$` worst cases already are, rather than refusing the repository. |
| OP-04 | ⚠️ medium | 4. Tests / 17. Quality Feedback Loop | `references/scratch_workspace.py` sits at 78.6728% branch coverage and **121 of its 148 safety refusals never execute** in the suite — concentrated in `_repair_exact_relocated_git_pointer` (10), `_snapshot_declared_overlays` (10), `_sanitize_worktree_attributes` (9) and `_estimate_checkout_capacity` (8). This is the module that runs `git clean -ffdx` and `worktree remove --force` against the operator's repository, and its refusals are the whole defence against pointing those at the wrong path. The number also understates the truth: the `run-probes` CLI is exercised only through real subprocesses, so its `main()` branch reads as dead code. Requested outcome: add the in-process harness the guard already models, cover the refusal arms of the removal and relocation-repair paths first, and raise the recorded floor to the re-measured value. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-01` | whether a managed workspace admits a repository whose `.gitattributes` declares a custom filter, and one declaring `filter=lfs` | run the shape reader in `## Shape reader` below with `custom-filter`, then with `lfs` | `refused: custom checkout filters cannot be estimated safe` and `refused: Git LFS materialization is disabled because work` |
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-02` | whether a managed workspace admits a repository with `core.sparseCheckout` enabled | run the shape reader in `## Shape reader` below with `sparse` | `refused: core.sparseCheckout materializes only part of th` |
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-03` | whether a managed workspace admits a repository declaring `working-tree-encoding` on a path | run the shape reader in `## Shape reader` below with `encoding` | `refused: Git working-tree-encoding checkout transform can` |
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-04` | branch coverage of `references/scratch_workspace.py`, and how many of its `raise ScratchWorkspaceSafetyError` arms never execute | `python3 -m coverage run --branch -m unittest discover -s tests -t . >/dev/null 2>&1; python3 -m coverage report --include='references/scratch_workspace.py' --precision=4 \| tail -1; python3 -c "import coverage,pathlib;c=coverage.Coverage();c.load();d=c.get_data();p=[f for f in d.measured_files() if f.endswith('scratch_workspace.py')][0];ex=set(d.lines(p) or []);src=pathlib.Path('references/scratch_workspace.py').read_text().splitlines();r=[i+1 for i,l in enumerate(src) if 'raise ScratchWorkspaceSafetyError' in l];print(f'{len([n for n in r if n not in ex])}/{len(r)} never execute')"` | `TOTAL 1933 360 674 152 78.6728%` and `121/148 never execute` |

## Shape reader

Every `OP-01`…`OP-03` reading above runs this from the repository root, substituting the shape name
for `SHAPE`. It builds a disposable repository of that shape, drives the real
`ScratchWorkspace.prepare()`, and prints `admitted` or the refusal reason. It is deliberately
behavioural: an earlier round in this repository lost three effect readings to observables pinned at
absolute line ranges, and this one cannot drift with the code.

```bash
python3 -c "
import subprocess,sys,tempfile,pathlib
sys.path.insert(0,'.')
from references.scratch_workspace import CapacityLimits,ScratchWorkspace,ScratchWorkspaceError
shape=sys.argv[1];d=pathlib.Path(tempfile.mkdtemp());r=d/'r';r.mkdir()
G=lambda *a: subprocess.run(['git','-C',str(r),*a],check=True,capture_output=True)
G('init','-q');G('config','user.email','t@t');G('config','user.name','t')
(r/'a.txt').write_text('line\n'*100)
attr={'custom-filter':'a.txt filter=expando','lfs':'a.txt filter=lfs -text','encoding':'a.txt working-tree-encoding=UTF-16'}.get(shape)
if attr:(r/'.gitattributes').write_text(attr+'\n')
if shape=='encoding':(r/'a.txt').write_bytes(('line\n'*100).encode('utf-16'))
if shape=='lfs':(r/'a.txt').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+'1'*64+'\nsize 12345\n')
G('add','-A');G('commit','-qm','i')
if shape=='sparse':G('config','core.sparseCheckout','true')
sha=subprocess.run(['git','-C',str(r),'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()
try:
    with ScratchWorkspace(r,'worker:shape',ref=sha,capacity_limits=CapacityLimits(2,1<<32,1<<20),temporary_root=d/'t') as w:
        w.prepare();print('admitted')
except ScratchWorkspaceError as e:print('refused:',str(e).split(':')[-1].strip()[:48])
" SHAPE
```

## Boundary

The managed child boundary stays macOS-only and this report does not ask for a Linux backend. It
also does not ask for any refusal to be removed that Git metadata genuinely cannot bound — after
this work an unreadable attribute state, an unsupported tree entry and an unmeasurable tree listing
must still refuse by name. What changes is that a shape whose materialised size is knowable, or
knowably bounded, stops being treated as unknowable.

## Handoff

- Source: `operator request — fix the common repo shapes that still refuse and the 21% unmeasured branches`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`
- State: `reviewed`
- Evidence: `02e1792`; four shape readings and one coverage reading taken at that commit, plus the measured 43 B → 18 B filter-neutralisation mechanism
- Next: `/impl-guide docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md medium`
