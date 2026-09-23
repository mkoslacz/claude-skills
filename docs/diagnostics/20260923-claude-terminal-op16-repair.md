# Claude terminal and historical OP-16 continuation repair

This report covers the two follow-up gaps against toolkit
`e094955fb80a9a62f9074c4f7ef1f5063bf487c1`. Input diagnosis:
`asystent-2/docs/diagnostics/2026-09-23-toolkit-fixes-check.md`.
It is toolkit delivery evidence, not an Asystent lifecycle artifact, approval, implementation
attempt or finding closure. The existing reader reuse, worker scope, hard-link boundary and
operator-decision behavior remain in scope for preservation, not redesign.

## Public Claude Code terminal

`round_close.py terminal --context <context.json>` now supports an actual Claude Code orchestrator
and a fresh Claude Code owner. Both runtime fields retain their real family; cross-family protected
execution continues to refuse. Existing Codex behavior remains supported. Implementation commit:
`611215788c12f310b11b19a6f6e19a3e844e9e5e`.

Claude uses its installed native CLI with an explicit fresh UUID and advisory-derived model/effort.
Only Read/Glob/Grep are exposed, with restricted/safe mode, no permission prompts, MCP, settings,
skills, code tools or delegated verdicts. Collection binds the native session path, exact user task,
source payload, current HEAD, every assistant's coordinates, and completed native result. It then
uses the existing protected producer, staged gate, immutable ledger commit, attestation mint and
Goal handoff. The owner cannot mint its own verdict marker. BLOCKED never means product success.

A timed-out wait retains the same child process and native output. `terminal --context <same file>
--collect` reads that execution and never starts another. Continued user turns, substituted native
files, changed evidence, weak permissions, self-issued results and false SUCCESS refuse.

### Actual installed Claude runtime attempt — NOT confirmed end-to-end

One real Claude Code controller invocation was attempted on an isolated fictional delivery, using
CLI **2.1.280**. Controller session:
`ffabe5b1-5e63-4d54-8e5c-05283f2c7a46`.
It was instructed to invoke the public terminal command and collect the same owner after its short
wait. It exited **1 after 1.184 seconds**, before executing the public command:

```json
{"type":"result","subtype":"success","is_error":true,"result":"Failed to authenticate: OAuth session expired and could not be refreshed","session_id":"ffabe5b1-5e63-4d54-8e5c-05283f2c7a46"}
```

The `is_error` value is authoritative despite the native envelope's `subtype: success`; that exact
failure shape has a negative regression. No owner call record, owner native record, ledger,
attestation or handoff was produced. Fixture HEAD remained
`11617bd030ef0d97c3d32d41c3c19f9452cafdbf` and its working tree remained clean. No authentication
configuration was changed, and the invocation was not retried.

Retained local evidence directory:
`/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/plumbrule-claude-terminal-live-crht4btq/`.
It contains `controller-argv.json`, `controller-native.jsonl`, `controller-exit.json`,
`boundary-check.json`, and the fictional fixture/context. Native stdout SHA-256:
`9aaaf7100f22a11d961649c01fe338e62cda1c57ca3db8c4706339678bdb7194`.

The real Claude→owner→publication path therefore remains **unconfirmed because of expired OAuth**.
The account-free process/protocol tests are synthetic and cannot replace this missing live result.
After an authenticated Claude session is available, use its actual session ID in a fresh context;
if a child then times out, collect that same execution instead of launching another.

## Historical closure and current OP-16 proof

Implementation commit: `90128c54bf2225717aaa222fc11a7d35f04db13a`.

The real original closure is
`docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260917-1338.md`.
It contains verified for the original IMPL-16 and an admission heading with explicit waiver prose,
but no protected receipt. Those committed bytes remain historical evidence and are never backfilled.

The new `impl-verify --reader-adjudication` mode obtains a bounded fresh independent judgment without
an implementation report, new card verdict, fabricated recovery-card relation or new delivery.
Public `round_evidence.py historical-adjudication` prepares and validates the exact source/card,
legacy closure digest, current Goal and reader digest. The real protected launch boundary binds
that subject and instruction. A fresh report carries its own admission, reader finding and historical
closure attestation. Absent historical receipts can use this route; malformed supplied receipts
cannot silently fall back to it. Source, Goal, reader and material changes invalidate stale proof.

The ordinary `measurement-repair` path then admits only the named reader for an existing execution
owner. A new finding is retained through the existing `observe` command in a new ledger, preserving
the previous ledger and round count. New dispatch remains subject to the original bound; collection
of already-admitted work preserves its pre-write scope. Fresh correction verification is still
required. The procedure lives in `references/historical-reader-adjudication.md`, with existing
measurement-correction and implementation pointers; no new state registry was added.

### Exact-history regression

The regression starts from Asystent commit `6f943be94df6711b6bba8b84fe51457916c790e7` in a disposable
clone and proves the original 1338 has no receipt. It exercises public preparation, protected native
controlled transport, the ordinary record producer, draft validation, new adjudication/supplement,
measurement admission, a new observation and resume/refusal at 16/16. Its fresh owner/report are
explicitly synthetic; they do not constitute a real Asystent adjudication or permission to change it.

A separate execution reads the exact committed OP-16 reader into a temporary copy and supplies a
controlled clock. The old polling window misses identity appearing at 25 seconds; a bounded longer
window observes it, while identity beyond the extended window still fails. The `at_target` bytes
are unchanged and still reject duplicate identity, new starts, absent counters and incomplete
backfill refusal. This is executable reader evidence, not a production timing claim or applied fix.

## Validation, installation and unchanged product boundary

The final source/documentation freeze, including context provenance, is
`fd3165f95832446bb957bab067acd5709f75fe1e`. Context remeasurement reached `final_verified` with
unchanged ceilings and retained prior provenance; maximum delivery invocation is 231,776 B.

Targeted behavior checks: terminal owner module **15 PASS in 121.717 s**; subsequent tightened
native-error and replay/substitution controls **1 PASS in 2.974 s** and **1 PASS in 6.672 s**.
Historical correction batch **9 PASS in 71.736 s**, including both exact-history OP-16 tests.
These runs are incremental; their counts are not an additional independent whole-suite total.

The full concurrent run executed **3,783 tests in 466.5 s across 70 modules**. All runtime,
reader, sandbox, operator-decision and exact-history modules passed. Six assertions failed in
two documentation bookkeeping modules: the reviewed legacy-example fingerprint included the
changed phrase "ordinary verification grammar", and the context writer's existing 19-byte growth
fixture exceeded the remaining headroom. An exact record diff proved all five legacy paths
unchanged; its fingerprint was refreshed. Runtime/start-impl prose was shortened by 38 B without
removing requirements, changing ceilings or weakening tests. No executable runtime changed after
the full run. The affected documentation/measurement modules are rechecked below rather than
repeating expensive unaffected product-history tests.

The focused post-correction run passed **676 tests across six modules**, each in a separate
branch-coverage process:

| Module | Tests | Time | Result |
|---|---:|---:|---|
| context_budget_rerecord | 24 | 27.830 s | PASS |
| artifact_roots | 3 | 1.208 s | PASS |
| skill_behaviour | 281 | 13.520 s | PASS |
| runtime_execution_contract | 313 | 54.570 s | PASS |
| version_consistency | 32 | 0.198 s | PASS |
| project_context_contract | 23 | 0.037 s | PASS |

The combined full-run and focused branch data passed all published floors: finding guard **93%**
(required 91), tools **86%** (83), scratch workspace **88%** (83), phase contract **87%** (85),
learning guard **98%** (95). This is a full run plus scoped correction/recheck, not a claim of a
second all-green whole-suite invocation. Logs are retained under `/tmp/toolkit-followup-*.log`.

Static checks already passed: Ruff format (245 files), Ruff check, mypy (30 source files),
ShellCheck at error severity, skill payload budget and context provenance check. The lossless
guard passed with 1,221 findings, 1,281 cards, 45 open and 1,047 Git-visible artifacts.

`./install.sh` completed: **30 Claude Code + 30 Codex skill links**, all 60 resolving to this
checkout. No dependency warning, push or deployment occurred.

The real Asystent remains at its pinned HEAD with both pre-existing untracked diagnostic inputs.
Public resume: **16/16**, `next_attempt=null`, `launch_admitted=false`, 13 OP + 21 IV open,
IMPL-108 dirty. Open-set digest:
`a9d5c6294830060c4486c36ca698977b5d1e0ae7dd08ea0a420988e516562362`.
The final frozen runtime was checked with the public command below; it retained the same digest
as the pre-change resume. Output: `/tmp/toolkit-followup-asystent-final-resume.json`.

```bash
python3 tools/round_close.py resume --root /Users/botmateusz/workspaces/asystent-2 --guide docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md --verification docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260923-0216.md --ledger /Users/botmateusz/workspaces/asystent-2/docs/plumbrule/impl-guides/review-cycle-delivery-20260920-1531-ledger-20260923-0238.md
```

No real round 17, product edit, historical-report edit, finding closure, push or deployment occurred.
Both previously demonstrated product defects remain: brief publication can claim success without
its file/retry, and distinct reserved send requests can collapse. Asystent is not ready.

Remaining limits: actual Claude end-to-end execution needs authenticated runtime confirmation;
the public terminal reconstructs same-guide histories; OP-16 continuation fixtures carry synthetic
adjudication/consent and authorize no product work. A future real correction needs its own fresh
independent adjudication and unchanged-acceptance verification, plus any genuine budget decision
before another implementation attempt.

To prepare later work: first confirm authenticated Claude execution with the documented public
terminal procedure on a fictional fixture. For OP-16, acquire today's independent bounded
adjudication through the documented mode using the exact original source/card/1338 closure,
then validate and publish that new evidence through the normal gate. A later implementation
attempt still requires an explicit legitimate budget decision; this delivery supplies none.
