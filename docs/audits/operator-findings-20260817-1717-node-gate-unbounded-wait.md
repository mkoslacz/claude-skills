# Operator findings — the Node quality gate can wait forever

**Generated:** 2026-08-17 17:17:00
**Source:** operator request — run the documented quality block; the run did not return
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills/design-prototype/tools`

## What happened

A routine `npm run test` — one of the six Node commands the documented quality-gate block publishes —
did not return for **57 minutes** against a baseline of roughly two to four minutes. It was not slow;
it was blocked. Measured at the 57-minute mark:

```text
  PID ELAPSED   TIME  %CPU COMMAND
23667   57:03  0:01.16  0.0 node --test
23733   57:00  0:00.48  0.0 node test/quality/executable-quality.test.js
25129   55:54  0:00.76  0.0 npm run test:coverage
25160   55:53  0:00.34 node quality/run-node-coverage.js
25161   55:53  0:01.22 node --experimental-test-coverage --test
```

Three point seven seconds of CPU across five processes in fifty-seven minutes, every one at 0.0%, the
outer runner's main thread parked in `kevent` inside `uv__io_poll`. The whole tree was waiting.

The shape is that `npm run test` runs a test that runs the **entire Node suite again** under
coverage. That nesting is deliberate and guarded — `COVERAGE_INSTRUMENTED` disables the test inside
the instrumented child, so it does not recurse without bound — and on a run where it completes it
costs about two minutes. It is not the nesting that is broken.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ critical | 8. Defensive / 11. DevOps | `runCoveragePackageCommand` launches the nested suite with `spawnSync` (`test/quality/executable-quality.test.js:295`) while its test declares `{ timeout: 120000 }` (`:532`). A synchronous spawn blocks the event loop, and the Node test runner's timeout is scheduled on that loop, so the declared bound **cannot fire**. The nested `npm run test:coverage` carries no bound of its own either. The result is an unbounded wait inside a published gate, with no output and no diagnostic — measured once at 57 minutes before it was killed by hand. Requested outcome: bound the nested command itself, so the wait ends with a named failure rather than never. A declared timeout that the runtime cannot enforce is worse than none, because it reads as a bound in review. |
| OP-02 | ⚠️ medium | 4. Tests | The hang is **intermittent**, not deterministic: the identical command on the identical tree, same machine, same Node 22.22.3, returned `rc=0` in 119 s with `305 tests / 301 pass / 0 fail / 4 skipped` on the very next attempt. So the gate is a race whose losing branch has no bound (`OP-01`). Requested outcome: identify what the nested run waits on — the two `node --test` processes contend for something, and the innermost was itself idle at 0.0% CPU — and record it, so the fix addresses the wait rather than only capping it. |
| OP-03 | ⚠️ medium | 11. DevOps | The gate's behaviour depends on the Node major in a way the documented block does not state. `NODE_COVERAGE_RUNTIME_SUPPORTED` requires major **exactly 22**, so on Node 26 the coverage-package test skips and `npm run test` reports `300 pass / 5 skipped` in ~220 s; on Node 22 it runs and reports `301 pass / 4 skipped`. CLAUDE.md mandates Node 22 for the block, which means the documented configuration is precisely the one that can hang, and the configuration that cannot is the one the docs tell operators not to use. Requested outcome: say in the published block that this command spawns a nested full-suite coverage run on Node 22, and what its bound is once `OP-01` gives it one. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-01` | whether the nested coverage command is launched with a bound the runtime can enforce | from `design-prototype/tools`: `node -e "const s=require('fs').readFileSync('test/quality/executable-quality.test.js','utf8');const m=s.slice(s.indexOf('function runCoveragePackageCommand'),s.indexOf('function assertVerifiableEvidenceReceipt'));console.log(JSON.stringify({spawnSync:m.includes('spawnSync('),timeoutOption:/timeout\s*:/.test(m)}))"` | `{"spawnSync":true,"timeoutOption":false}` |
| `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-02` | whether a bounded `npm run test` returns, and in how long | from `design-prototype/tools` with Node 22 first on `PATH`: `start=$(date +%s); timeout 900 npm run test >/tmp/node-gate.log 2>&1; echo "rc=$? elapsed=$(( $(date +%s) - start ))s"; grep -E '^# (tests\|pass\|fail\|skipped)' /tmp/node-gate.log` | `rc=0 elapsed=119s`, `# tests 305`, `# pass 301`, `# fail 0`, `# skipped 4` — and one earlier attempt of the same command reached 57 minutes without returning |
| `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-03` | whether the published gate block mentions the nested coverage run this command spawns | `grep -c 'nested' CLAUDE.md AGENTS.md README.md` | `CLAUDE.md:0`, `AGENTS.md:0`, `README.md:0` |

## Why this matters more than its subject suggests

This repository's CI has never created a job — 29 recorded runs, each 0 s, zero jobs — so the
documented block executed by hand is the only real quality signal it has. `OP-01` means that signal
can stop responding with no message, on the Node version the documentation makes mandatory. Nothing
here touches an audited third-party repository, so it is not a risk to anyone's code; it is a defect
in the one mechanism the rest of the toolkit's trust rests on.

## Boundary

This report asks for a bound and an explanation, not for the nested coverage run to be removed. That
nesting is what proves the coverage wrapper emits a verifiable receipt from a real run rather than a
fixture, which is worth keeping. It also does not ask for the Node-22 pin to change.

## Handoff

- Source: `operator request — run the documented quality block; the run did not return`
- Scope: `OP-01`, `OP-02`, `OP-03`
- State: `reviewed`
- Evidence: `0426ba1`; a captured five-process tree at 57 minutes with 3.7 s total CPU, and a bounded re-run of the identical command returning `rc=0` in 119 s
- Next: `/impl-guide docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md medium`
