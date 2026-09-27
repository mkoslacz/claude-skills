# Protected verification: ordinary measurements and artifact-root completion

Base candidate: `ecd2e43904e94d04a680890f1fca7f84aa2b8299`, branch
`codex/protected-verification`. This is a toolkit repair, not a review cycle or
an Asystent verification verdict. The independent [recheck](20260928-protected-verification-recheck.md)
and its [reproduction JSON](evidence/protected-verification-recheck-20260928.json)
are retained byte-for-byte.

## Confirmed causes and repair

1. The protected shell correctly denied temporary writes, while its broker only
   exposed mutation probes, audit and draft saving. A disposable ordinary
   `tempfile.mkdtemp()` command reproduced the same native read-only failure;
   the public broker rejected `run-measurement` before the fix. The new generated
   action runs exact ordinary argv for `reading`, `acceptance` or `gate` in the
   existing leased, pinned native sandbox. It accepts no source/base/owner/env
   overrides and uses no probe specification, mutation overlay or synthetic test
   counters. Temporary, cache and build output stays in the disposable checkout.
2. The special refusal grammar hardcoded the legacy artifact prefix. It now uses
   the lifecycle reader's artifact-root and safe-path rules, retaining all three
   literal ordered Source members. The staged publication corpus had the same
   legacy-prefix filter; it now actually validates reports in both roots instead
   of skipping the newer root.

Measurement evidence binds the admitted native verifier owner, requested and
native command, expected commit, explicit capacity/time/output limits, decoded
stdout/stderr, native exit status, tracked snapshot integrity and exact owner
closeout. Nonzero product exits remain valid observations; they are not PASS.
Timeouts, output overruns, interrupted commands and changed tracked inputs cannot
become valid measurements. The host saves evidence exclusively outside source;
the model receives a bounded preview and the saved path/hash.

Ordinary gates may retain their exact `sh -c` block. Probe command rules remain
unchanged. Process groups stop before worktree removal, including SIGTERM and
timeout with a TERM-ignoring grandchild. The leader remains unreaped until group
shutdown, preventing cleanup from selecting a reused PID. Interrupted evidence
is saved before cancellation propagates. Source and shared Git remain protected
by the native write boundary; only the trusted host manages Git worktrees.

## Evidence and checks

- [Before-fix ordinary reproduction](evidence/protected-ordinary-before-20260928.json):
  actual Codex read-only sandbox exit 1 and unsupported public action.
- [Retained ordinary sandbox proof](evidence/protected-ordinary-real-sandbox-20260928.json):
  real temporary SQLite/application data, cache and build writes, exact argv,
  exit 0, unchanged tracked inputs and clean lease/registration/path closeout.
  Sixteen source/shared-Git/evidence/outside direct and alias write attempts were
  denied. Admission for this disposable fixture is explicitly a host fixture.
- [27 protected tests](evidence/protected-followup-native-tests-20260928.log):
  existing probe/readiness paths plus ordinary acceptance, negative reading,
  shell gate, timeout, output bound, SIGTERM and source-write denial. Generated
  dispatch reaches admission through the app-server protocol fixture, then runs
  the measurement in the real native sandbox with owner `thread-fixture`.
  The protocol fixture is not a model run.
- [Source-root before/after evidence](evidence/pre-admission-roots-result-20260928.json):
  41 report tests pass, including a six-test public matrix for legacy, new and
  mixed provenance. Public preflight and actual staged publication reader accept
  canonical reports. Malformed tuples, unsafe paths, extra preamble/moment fields,
  and noncanonical Handoff Evidence/Source remain rejected. Malformed staged bytes
  cannot hide behind valid worktree bytes. Refusals neither close open work nor
  reopen verified work.
- The [complete suite](evidence/protected-followup-full-suite-20260928.log) ran
  **4,150 tests across 80 modules in 689.2 seconds**. Its only failure was the
  installed-recipe reader rejecting three unqualified helper paths in the new
  documentation row. The final correction qualifies those paths; the affected
  [complete dispatcher module](evidence/protected-followup-recipe-rerun-20260928.log)
  passed **91/91** afterwards, alongside **61/61** ownership/context checks.
  The skill is 47,881 bytes; existing ceilings and fixtures are unchanged.
  All 79 other modules passed, including actual sandbox, public publication,
  runtime, admission, payload, Goal/subset and terminal regressions. This is a
  complete run plus a scoped correction/rerun, not a claimed all-green full run.
- The [first full run](evidence/protected-followup-full-suite-first-20260928.log)
  is retained too: six failed modules exposed archived diagnostic copies being
  mistaken for live lifecycle reports, stale fixture signatures, prose-contract
  issues, an omitted helper ownership entry and insufficient child-start time
  under parallel load. Corrections preserve authority and real assertions;
  the next full run passed those modules. No coverage floor or product bound
  changed.
- Required coverage is **94% / 86% / 87% / 88% / 98%** for finding guard,
  tools, scratch workspace, phase contract and learning guard respectively.
  Finding guard, payload budget, Ruff formatting/lint, mypy and ShellCheck pass.
  Exact commands, outputs and source/evidence hashes are in the
  [validation manifest](evidence/protected-followup-validation-20260928.json)
  and its linked gate evidence.

## Actual runtime and validation limits

[Fresh catalogue evidence](evidence/protected-runtime-catalogues-20260928.json)
selects `/usr/local/bin/codex`, resolving to npm's
`/usr/local/lib/node_modules/@openai/codex/bin/codex.js`, version **0.157.1**.
The owned server reports the same version and exposes **gpt-6-sol / ultra**.
Luna is present but its unsupported ultra effort is correctly refused. The
separately queried standalone **0.154.0** lacks Sol and Luna. Both catalogues
use the same `plumbrule` client, include hidden models and exhaust pagination;
each is bound to its own fresh process and both owned processes close normally.
No existing daemon was restarted or reidentified through changed disk bytes.

No new model task ran in this follow-up. Real sandbox measurements, protocol
fixtures and the previous candidate's live-model evidence are separate claims.
No Asystent acceptance sweep or independent product verification ran. The new
ordinary evidence is never a reusable `full-gate-run-v1` record. Capacity limits
govern allocation admission rather than a continuous disk quota. Commands must
keep children in the managed foreground/process group; detached services are
outside this cleanup contract. Output is bounded UTF-8 text with invalid bytes
replaced, explicitly identified in the evidence.

## Activation boundary

The fix is prepared and checked in the candidate repository only. No installation,
activation, push or product continuation was performed. The active toolkit remains
at `0599bf14d57eb9c3f779e7c6234509ba9af4d47e`. Asystent remains clean at
`b1824f7009493a3a78d62c565c319a346eee47ab`.

After a separately authorized activation, the generated verifier payload provides
the ordinary measurement route without operator-authored transport instructions.
Only independent verification of the existing attempt 2/2 may resume: six verified
cards, exact remainder IMPL-122/126/127, costs and the exhausted repair slot retain
their existing authority. This toolkit repair authorizes neither another repair
batch nor attempt 3.
