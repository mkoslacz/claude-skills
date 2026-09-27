# Independent recheck of protected verification repair

Reviewed candidate: `ecd2e43904e94d04a680890f1fca7f84aa2b8299`, against `0599bf14d57eb9c3f779e7c6234509ba9af4d47e`.

**Disposition: do not activate yet.** Two remaining gaps reproduce on the actual Asystent artifact layout and measurement command. The active checkout remains at `0599bf1`; Asystent remains clean at `b1824f7009493a3a78d62c565c319a346eee47ab`. These diagnostics add no lifecycle verdict or implementation attempt.

## P1 — Ordinary verification measurements have no writable scratch route

The protected shell remains globally read-only. The host broker in `tools/protected_workspace.py` offers only `run-probes`, `audit`, and `save-report`. This repairs admission and mutation probes, but it does not provide an ordinary acceptance/measurement route. `references/full-measurements.md` still requires the verifier to run the exact whole-set acceptance command, unless explicitly owned and validly measured by the implementer. The Asystent implementation report leaves that sweep to verification.

Concrete reproduction, with npm Codex 0.157.1 and the same 60-second probe bound:

```sh
/usr/local/bin/codex sandbox -P :read-only -C /Users/botmateusz/workspaces/asystent-2 /usr/local/bin/python3 -B acceptance/run.py --op OP-35 --strict --jsonl --jobs 1 --probe-timeout 60 --no-cache
```

Exit 1, `at_target: false`, immediately reports `No usable temporary directory found`. The harness creates its test instance with `tempfile.mkdtemp` in `acceptance/harness.py:146`. The identical Python command outside the sandbox exits 0, `at_target: true`, `questions=1 complete=1/1`. This is a runtime refusal, not a new product regression. An initial 15-second unsandboxed control timed out; the matching 60-second comparison above supersedes that inadequate control.

Do not disguise an ordinary acceptance run as a mutation probe or synthesize unittest/TAP counters. The probe runner requires test-suite evidence and mutation semantics, while the exact acceptance command emits product observations. Add a bounded, source-protecting public route for ordinary required readings/acceptance and any non-reusable full gates; retain authentic command, result, owner and cleanup evidence. Test a measurement that genuinely needs a temporary directory, not only the read-only VALUE fixture. Preserve existing gate-reuse and measurement ownership rules.

## P2 — Canonical refusal still rejects the supported artifact root

`tools/pre_admission_report.py:54-56` hard-codes `docs/(audits|impl-guides)/` in `SOURCE`; line 281 rejects other prefixes. Asystent uses the supported `docs/plumbrule/impl-guides/` root (`references/artifact-roots.md:13`).

Take `tests.test_report_content_contract_2.PreAdmissionBlockedVerificationReportsTests().report()`. Public `round_close.py preflight --role verification` passes the canonical legacy form. Replacing only `docs/impl-guides/` with `docs/plumbrule/impl-guides/` makes the same public preflight and shared publication reader reject:

```text
pre-admission blocked Handoff Source is not canonical
```

Reuse the existing artifact-path rules for supported roots, preserving exact paths, the three-part tuple and strict special-form validation. Add public preflight/publication cases for both roots and valid mixed historical provenance; invalid source tuples must still refuse. This is a remaining coverage gap in the repair, not a reason to weaken normal report requirements.

## Confirmed progress and validation limits

- The actual resolver now selects npm Codex 0.157.1, and protected dispatch/terminal bind the catalogue to their own fresh process. The model/profile policy remains intact.
- Independently ran the complete protected-workspace, protected-flow, protected-guards and codex-thread modules: **67 tests PASS, 39.739 s**. This includes real macOS sandbox/managed-child tests; protocol fixtures remain distinct from model calls.
- The complete runtime, launch-preconditions and terminal-owner modules passed **131 tests in 308.621 s**, using subprocess protocol fixtures plus a real binary/version resolution. No new model turn was launched.
- Separately, **8** targeted report/preflight/envelope tests and **10** native-record identity/lineage tests passed. These do not cover the unsupported new artifact prefix above.
- All **38** source hashes in the author's validated-source manifest match the candidate. All **25** path/hash pairs in the retained live flow result match existing files. The disposable fixture is clean at its declared terminal commit `13f356195d9bc00deda06752c3767a5a9e1d4627`.
- The author's full run recorded 4,135 tests with one stale historical fixture failure, followed by its correction/rerun and affected terminal/phase reruns. This review did not rerun the full suite or any model turn.
- The successful live fixture established admission/probes/publication/BOUND for its deliberately tiny product. Its ordinary tests did not require writable temporary application state; it does not cover the remaining Asystent measurement blocker.

Raw independent reproduction: [evidence](evidence/protected-verification-recheck-20260928.json).

## Continuation boundary

Finish these two toolkit fixes and recheck the corresponding public paths before activation. Preserve all existing runtime/payload/admission protections. Once activated, resume independent verification of Asystent attempt 2/2, preserving six verified cards, exact remainder IMPL-122/126/127, costs and the exhausted repair slot. Do not start another product repair or attempt 3 as part of this toolkit repair.
