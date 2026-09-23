# Claude terminal bootstrap repair and real runtime acceptance

2026-09-23. Toolkit baseline: `1cac45765b7d66a92a60f7c7ae759e442330bcbe`.
Input diagnosis: Asystent's read-only
`docs/diagnostics/2026-09-23-claude-terminal-live-check.md`.

The corrected public Claude Code path completed independent review, the required staged-role
gate, ledger commit, terminal attestation and Goal handoff on a fictional repository. Its result
was **BLOCKED, product_success=false, launch_admitted=false, 4/4 spent**. This is acceptance of
the toolkit transport and terminal lifecycle, not acceptance or repair of Asystent.

## Changes

- Restricted `Read,Glob,Grep` can read the checkout and canonical toolkit references. Three
  exact, bound Bash commands independently hash the canonical protocol and every source, read
  admission HEAD and check cleanliness. Git disables optional locks, hooks, fsmonitor, global
  configuration, global excludes and attributes. No unrestricted shell grant was added.
- Bash uses the required native OS sandbox: bounded reads, no network, no unsandboxed fallback,
  and no product, toolkit, home or Git-administration writes. Only private runtime bookkeeping
  and standard I/O devices remain writable. Collection rejects other Bash commands, background
  or unsandboxed execution, missing native results, errored checks, and incorrect digests/HEAD.
- Claude's runtime directory is allocated under `/tmp` with a short canonical private name and
  mode `0700`. The per-UID path is checked against the installed CLI's 44-byte limit before a new
  launch. Longer paths would silently select shared `/tmp/claude-UID`; that fallback is refused.
  Existing executions are collected without reallocating their runtime directory.
- CLI `2.1.280` hangs at startup when `blockReadsOutsideWorkingDirectories` is combined with
  this explicit sandbox policy. The redundant option was removed: `--restricted`, the limited
  tool inventory, write-tool denials and OS read/write boundaries remain. Empty-input native
  CLI probes reproduced the interaction without calling a model.
- Plain-text refusals preserve the owner's real explanation as quoted data rather than a JSON
  decoder error. Missing proof and malformed returns cannot publish a ledger or mint markers.
  The prompt now states the actual string types for assessment, row evidence and cost values;
  an object-valued assessment receives a precise type error.
- Process-only `CLAUDE_CONFIG_DIR=/Users/botmateusz/.claude` was inherited by the real controller,
  driver and owner, and supplied again for collection. No Keychain or global settings changed.

The public procedure remains in `references/prototype-delivery-phase-machine.md`. The driver
uses the existing runtime, admission, lifecycle gate, commit and attestation mechanisms.

## Real execution

Successful execution evidence directory:

```text
/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/plumbrule-claude-terminal-fixed-qr3e56ub/
```

| Evidence | Observed result |
|---|---|
| Actual controller | Claude Code `52c821c0-0956-4670-8fd3-7564d1469c98` |
| Independent owner | `f5077f31-fe8c-40d2-8d57-f59723307e64`, `claude-opus-5-5`, `xhigh` |
| Runtime | Claude Code `2.1.280`; native print session, restricted and sandboxed |
| Dispatch | Exactly one launch in this context's `calls.json` |
| Bootstrap | Seven native SHA256 results match binding; HEAD matches; clean output is empty; all three Bash results have `is_error=false` |
| Original reads | Canonical protocol and all six bound source files read by the owner |
| Timeout recovery | Launch timed out at 60 seconds; four pending collects, then successful fifth collect of the same owner |
| Gate and commit | Public `lifecycle_gate_dispatch.py --execute`, followed by commit `088350ea86d025c9d2320d774d72dc669365ae3e` |
| Output ledger | `docs/impl-guides/first-guide-ledger-20260923-1929.md` |
| Terminal result | `blocked`; `product_success=false`; `launch_admitted=false`; 4/4 |
| Repeat collection | Same owner, ledger commit, marker and handoff; no further launch or commit |

The fifth collect exceeded the controller tool's foreground wait and finished in its background
task. The controller read that same task's actual output, including exit 0. It did not restart the
owner. A later public `--collect` returned byte-equivalent result fields and unchanged fixture HEAD.

The marker and handoff share digest:

```text
6045f3b64eba6d936efe947be545448661058d8d1d17796801e1e7872adf7265
```

`controller-stdout.jsonl`, `context.log.jsonl`, `calls.json`, `context.json`, `native.jsonl`,
`controller-public-result.txt`, `idempotent-collect.txt` and `verified-run-summary.json` retain
the execution. `tested-toolkit-bytes.json` records the tested source bytes; `tools/terminal_owner.py`
SHA256 was `a05356299b4319adea21a3853912a74e722d734c2e780744268d962a940500d3`.
The original and retained native owner transcripts both hash to
`ab1834565e579475143b450ac66540da874acdf2150f57e0e09da6157f4b9242`.

The fictional repository is under:

```text
/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/plumbrule-claude-terminal-live-crht4btq/fictional-delivery
```

It was clean at `11617bd030ef0d97c3d32d41c3c19f9452cafdbf` before execution and clean at the
ledger commit afterward. The owner explicitly recorded that the fixture's historical PASS rows
were reported evidence, not newly executed product checks, and found BC-1 unproven. Its detailed
limitations remain in the committed ledger; they were not rewritten into a synthetic product PASS.

## Failed executions retained, not hidden retries

Two earlier configurations exposed additional integration defects. Each retained its own context
and at most one owner; timeout collection never launched another owner in that context.

1. `plumbrule-claude-terminal-fixed-z349mbxd`: owner
   `6e234c8e-c97a-4141-b0cf-e62aad8b783a` stopped in native startup with no stdout/native session.
   Multiple same-context collects remained pending. Empty-input probes isolated the permissions /
   sandbox interaction. The stuck process was then stopped, with `startup-stop.json` retained.
   No ledger, attestation or handoff was produced.
2. `plumbrule-claude-terminal-fixed-tpud9hkj`: owner
   `41c920ff-e3c3-4da2-a0f5-4d474a0ba353` read originals and computed hashes, but native Bash
   bookkeeping failed at `/tmp/claude-501/cwd-*` after the long-path fallback. Six same-context
   collects received its eventual return. It also returned object-valued assessment/costs where
   the consumer required strings; the driver refused before publication. This motivated the
   short allocation and explicit return types. No ledger, attestation or handoff was produced.

The final full execution above followed those concrete code corrections. There was no retry to
replace a pending or inconvenient verdict, no fabricated native result and no manual internal-API
substitute for public dispatch or collection.

## Verification

- Final `python3 tools/concurrent_test_run.py`: **3791 tests, 71 modules, 0 failed, 484.2 s**.
  This includes 19 terminal-owner tests, four bootstrap/sandbox tests, and both exact-history
  Asystent OP-16 regressions. The earlier full run (before the native-discovered compatibility
  corrections) was 3788/3788; a targeted intermediate run was 21/21. The final full run was
  repeated because real execution exposed those additional defects.
- Coverage floors: finding guard **93%** (91 required), tools **86%** (83), scratch workspace
  **88%** (83), phase contract **87%** (85), learning guard **98%** (95).
- Ruff format/check, mypy, shellcheck, finding guard, skill payload budget and context-budget
  check passed. No context ceiling, model floor or quality threshold was raised.
- Regression refusals cover protocol text refusal, missing native hash execution, mismatched
  hashes/HEAD, dirty state, extra/compound/unsandboxed commands, errored tool results with otherwise
  matching stdout, malformed assessment, stale/tampered admission and self-issued verdicts.
- Actual macOS Seatbelt probes permit hash/Git checks and private cwd bookkeeping, and deny source,
  toolkit, Git-admin and unrelated-file writes, unrelated/symlink reads, hard links and network.
  That projection is explicitly separate from the successful real Claude execution above.
- The empty-input actual CLI regression uses a temporary empty profile, no model task or owner,
  and requires the expected missing-input error. It catches startup hangs rather than checking
  only for the presence of sandbox words in source.
- `./install.sh` completed successfully: **60 skill links across Claude Code and Codex**.

## Asystent boundary and next use

Read-only public `round_close.py resume` remains **16/16**, `next_attempt=null`,
`launch_admitted=false`, 13 OP + 21 IV open, with digest
`a9d5c6294830060c4486c36ca698977b5d1e0ae7dd08ea0a420988e516562362`.
Asystent HEAD remains `6f943be94df6711b6bba8b84fe51457916c790e7`, with no tracked changes.
No round 17 or Asystent terminal ledger was created. Its publication/retry and distinct-send
pending-evidence product defects remain outside this repair; Asystent is not declared ready.

Use the documented public terminal context and command under the explicit authentication profile.
After timeout, collect the same context. Missing capabilities or owner refusal stop publication;
fix their actual cause before preparing any new independent execution. A BLOCKED terminal handoff
does not authorize another implementation round. Continuing Asystent still requires a separate
operator decision about the exhausted budget and concrete remaining work.

The real-runtime result is specific to this macOS host and CLI version. No live Linux or live
SUCCESS-product path was established here. Runtime proof files remain host-local, including the
temporary fictional Git repository; their paths and hashes above identify them. No push or deploy.
