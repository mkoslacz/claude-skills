# Implementation guide — Codex rollout compression and historical recovery re-validation

**Toolkit version:** 16.3.1
**Source:** `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md`
**Generated:** 2026-10-19T12:24Z
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz's decision of 2026-10-19 (code D1-A, "hotfix 16.3.2 now"; source E-01) orders R1a and R1b as this standalone round, asks whether the Handoff Scope error is a cascade, and excludes R1c and item 8. The severity filter `low` admits all three findings; each becomes a card. No finding is proposed `rejected`, `discharged` or `landed`, so this guide writes no decision report.

Attempted cycles: 0 for every subject. No earlier guide carded a `.jsonl.zst` rollout fallback. No earlier guide carded the not-read-recovery call sites of `read_calls`. The terminal abort recovery repair (`docs/diagnostics/20260930-1810-terminal-abort-recovery.md`) added `retained_toolkit` to `read_calls` for `tools/terminal_recovery.py`. That is the pattern IMPL-2 copies, and it was a different subject that closed. The paperwork gate does not fire: no prior cycle exists for these subjects.

OP-03 is a proven cascade of OP-01 and OP-02. The source names no code change for it (E-07, E-08). It cannot be folded into one fix card as a second Source: the historical artifact fails both readers, so neither IMPL-1 nor IMPL-2 alone removes the error. It is therefore the test-only card IMPL-3, in the same agent and after both fixes. Its DoD is its own reading at target plus one end-to-end fixture. That fixture carries both triggers at once — a `.jsonl.zst`-only original rollout and a different running checkout. It proves that `finding_guard.analyze` emits neither the `not-read recovery:` line nor the `Handoff Scope exact refs differ` line once both fixes are in, and that it emits both at the guide's base.

Scope beyond the Area cells. B-01 and E-01 say "wherever a native rollout is read". The OP-01 Area cell names three readers. A fourth reads a native Codex rollout directly: `tools/terminal_owner.py` `_operator_gate`, which reads the operator-authorization rollout with `native_path.read_bytes()` before `codex_native.rows`. IMPL-1 owns it so the requirement keeps its "every reader" cardinality. Every other rollout read in `tools/` goes through `protected_runtime_record._records` or `codex_native.rows`, which IMPL-1 repairs. That covers `codex_thread._require_collected_workspace`, `launch_preconditions._bound_rollout`, `delegated_routing`, `workflow_codex._rollout`, `inner_redispatch`, `observation_correction` and `round_evidence`. `codex_thread`'s own `--log` file is the toolkit's JSONL, never Codex-compressed, and stays untouched (source Execution preview).

Every card runs at `standard`. Each one extends an existing reader or call site, and none repeats after a `failed` outcome. No card changes a mandatory-path file: `invocation_files()` reaches none of `tools/codex_native.py`, `tools/protected_runtime_record.py`, `tools/outcome_measurement_recovery.py`, `tools/codex_thread.py` or `tools/terminal_owner.py`, so no context figure moves.

Python version: the toolkit's floor is 3.12 (`pyproject.toml` `requires-python`, mypy `python_version = "3.12"`). The stdlib `compression.zstd` exists only from 3.14. Decompression must import it at call time and must fail closed with a named reason when it is absent. Tests must cover that branch on every interpreter.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-01` | `protected_runtime_record._records` (every admission, launch calibration and `_codex_bound_rollouts` root/child read), `codex_native.rows` (binding, final message, retry, observation correction), `outcome_measurement_recovery._read` through `_native_rows` (not-read recovery validation reached from `finding_guard.analyze`), `terminal_owner._operator_gate`; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-02` | `outcome_measurement_recovery._retained_admission` (reached from `_original_failure` and the fresh-context check, so from `finding_guard._validate_recovery_artifacts`) and `codex_thread._retained_verification_call` (reached from `_retained_admission`, `outcome_measurement_recovery.collect` and `codex_thread.collect_verifier_native`); IMPL-2, Agent 1 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-03` | `finding_guard.analyze` → `_validate_recovery_artifacts` → `_validate_scope` over a committed not-read recovery; IMPL-3, Agent 1 | OP-03 reading plus the IMPL-3 end-to-end fixture | Orchestrator integrator |

## Cards

### IMPL-1: Native rollout readers fall back to the `.jsonl.zst` sibling

**Source:** `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Codex rollout compression and historical recovery re-validation
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 3562.7s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, baseline commit `34b66b56c6d9417401504530b9c288afb4e77e4e` (16.3.1). The count was measured by the SPA round's official gate at `f111cb1c09b00202fbf5cec2a16a1d590b4fa87b`. `34b66b56` differs from that commit only in two lifecycle reports, `CLAUDE.md` and `version.txt`, so the count stands for it. Per-module seconds from that gate, retained only to size the run, never a threshold: tests.test_outcome_measurement_recovery 780.4 s, tests.test_terminal_effect_gate 292.5 s, tests.test_protected_runtime_record 51.4 s.

#### Context

Codex now compresses every retained rollout under `~/.codex/sessions/` to a `<name>.jsonl.zst` sibling and removes the plain file (E-09). The rollout this consumer's own not-read recovery needs is already in that state. Four readers open a recorded `.jsonl` path directly, and none of them falls back:

- `protected_runtime_record._records` (`tools/protected_runtime_record.py` near 1211). It raises `cannot read native evidence`, which `_codex_bound_rollouts` (near 1721 and 1750) rewraps as `DELEGATED_CHILDREN_UNREADABLE: root/child … rollout file is unreadable`, losing the cause.
- `codex_native.rows` (`tools/codex_native.py` near 26), which raises `CODEX_NATIVE_EVIDENCE: cannot read runtime record`.
- `outcome_measurement_recovery._read` (near 71). It stats the path before reading, so it raises a bare `FileNotFoundError`.
- `terminal_owner._operator_gate` (near 432), which digests `native_path.read_bytes()` before and after `codex_native.rows`.

No reader records a whole-file rollout digest today. The digests that do exist are computed over parsed rows: `outcome_measurement_recovery`'s `subsequent_tool_activity` manifest, checked as `native activity changed`, and `terminal_owner`'s before/after read digest. Those digests must hold over the decompressed content. `compression.zstd` is stdlib only from Python 3.14, and this toolkit supports 3.12+.

#### Reading at guide time

`docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-01` — From the toolkit root: `python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/hotfix-1632-20261019/readings/op01-zst-fallback-reading.py`

Value at emission: `{'protected_runtime_record._records': 'ProtectedAdmissionError', 'codex_native.rows': 'ValueError', 'outcome_measurement_recovery._read': 'FileNotFoundError'}`

The script imports `tools.protected_runtime_record`, `tools.codex_native` and `tools.outcome_measurement_recovery` from the toolkit root and calls their three readers on a `.jsonl` path whose only sibling is `.jsonl.zst`. Re-run at this guide's head `a827065e`: the same value. After this card: `{'protected_runtime_record._records': 'returned rows', 'codex_native.rows': 'returned rows', 'outcome_measurement_recovery._read': 'returned text'}` (source Execution preview).

#### What to do

1. In `tools/codex_native.py`, add one rollout byte reader. It reads `path`. Only when that path ends in `.jsonl`, is absent, and `path.with_name(path.name + ".zst")` is a regular non-symlink file, it decompresses that sibling instead. Import the decompressor at call time with `importlib.import_module("compression.zstd")`, so mypy at `python_version = "3.12"` sees no unresolved import. A missing module is a refusal naming `compression.zstd` and the sibling path. A sibling that fails to decompress is a different refusal naming it as corrupt. When neither file exists, the original read error is kept exactly as it is today, so "never existed" stays distinguishable from "compressed and undecompressable".
2. Route `codex_native.rows`, `protected_runtime_record._records` (lazy import, as `_codex_bound_rollouts` already does), `outcome_measurement_recovery._read` and `terminal_owner._operator_gate`'s two digest reads through that reader. `_read` keeps its absolute and non-symlink requirement and its stat-stability check, and applies both to the file it actually reads. `_records` turns the reader's refusal into a `ProtectedAdmissionError` that keeps the named reason. `_codex_bound_rollouts` appends that reason to its existing `root rollout file is unreadable` and `child … rollout file is unreadable` texts.
3. Keep every existing digest check computed over the decompressed content. Add no new digest scheme: the source places the scheme out of scope.
4. Tests:
   - In the new `tests/test_codex_rollout_compression.py`, cover the reader and the three named readers over a `.zst`-only rollout. Cover the plain file winning when both exist, and both files absent keeping today's messages. Cover a corrupt sibling and a non-`.jsonl` path with only a `.zst` sibling. Cover `compression.zstd` made unimportable (patch the import, so this test runs on every Python). Tests that need real compression `skipUnless` the module imports.
   - In `tests/test_outcome_measurement_recovery.py`, with `RecoveryFixture`: a published recovery whose operator-consent rollout survives only as `.jsonl.zst` validates. The same sibling with one tool-activity row altered refuses `native activity changed`.
   - In `tests/test_terminal_effect_gate.py`: the operator gate admits its native authorization from a `.jsonl.zst`-only rollout. The fixture names that record `.git/operator-native.json`, so this test writes it under a `.jsonl` name for the fallback to apply.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical (`tests/test_observation_correction.py` pins `cannot read runtime record`). Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`; the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/codex_native.py`, `tools/protected_runtime_record.py`, `tools/outcome_measurement_recovery.py`, `tools/terminal_owner.py`, `tests/test_outcome_measurement_recovery.py`, `tests/test_terminal_effect_gate.py`, `tests/test_codex_rollout_compression.py`
- New files: `tests/test_codex_rollout_compression.py`
- Dependencies: none (stdlib `compression.zstd`, Python 3.14+, imported at call time)

#### Definition of Done
- [ ] OP-01's reading prints `{'protected_runtime_record._records': 'returned rows', 'codex_native.rows': 'returned rows', 'outcome_measurement_recovery._read': 'returned text'}` at the round's result commit.
- [ ] With `compression.zstd` unimportable, each of the four readers refuses a `.zst`-only rollout with a reason naming `compression.zstd`; the test runs on every supported Python.
- [ ] With both the plain file and the sibling absent, `codex_native.rows` still raises `CODEX_NATIVE_EVIDENCE: cannot read runtime record …` and `_records` still raises `cannot read native evidence: …`.
- [ ] A `.zst`-only consent rollout with one altered tool-activity row refuses `native activity changed`.
- [ ] The new tests pass at the round's result commit, and the `.zst`-only cases fail against the guide's base.
- [ ] `python3 -m mypy` reports no new error for `tools/codex_native.py` under `python_version = "3.12"`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- When both `rollout.jsonl` and `rollout.jsonl.zst` exist, the plain file's bytes are read and the sibling is never opened.
- A `.zst` sibling that is a symlink is refused by `outcome_measurement_recovery._read`, as the plain path is today.
- `native.json` with only `native.json.zst` beside it is not decompressed: `codex_native.rows` raises `cannot read runtime record` unchanged.
- A truncated or non-zstd `.zst` sibling raises the corrupt-sibling reason, never `json` decode noise.

#### Test scenarios
- **Unit:** each reader over a `.zst`-only, plain-only, both-present, both-absent, corrupt and module-absent input; the asserted value is the returned rows/text or the exact reason.
- **Integration:** `outcome_measurement_recovery.validate_report` over a published fixture recovery whose consent rollout is `.zst`-only, with and without an altered row; the terminal operator gate over a `.zst`-only authorization rollout.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3

### IMPL-2: Historical recovery re-validates its launch against its own retained toolkit

**Source:** `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — Codex rollout compression and historical recovery re-validation
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 3562.7s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, baseline commit `34b66b56c6d9417401504530b9c288afb4e77e4e` (16.3.1). The count was measured by the SPA round's official gate at `f111cb1c09b00202fbf5cec2a16a1d590b4fa87b`. `34b66b56` differs from that commit only in two lifecycle reports, `CLAUDE.md` and `version.txt`, so the count stands for it. Per-module seconds from that gate, retained only to size the run, never a threshold: tests.test_outcome_measurement_recovery_refusals 403.5 s, tests.test_codex_thread 100.5 s.

#### Context

`round_evidence.read_calls`'s app-server branch (`tools/round_evidence.py` near 3225) resolves the expected client as `Path(__file__).with_name(entry.thread_client)`, which is the running checkout. It does so unless the caller passes `retained_toolkit`. When `retained_toolkit` is passed, it requires `provenance == "verification"` and the call's own `dispatch_payload_binding.toolkit_root` to equal that root, then resolves the client under it.

Two call sites re-validate a retained launch and pass nothing:

- `outcome_measurement_recovery._retained_admission` (near 860).
- `codex_thread._retained_verification_call` (near 648). It is reached from `_retained_admission`, `outcome_measurement_recovery.collect` and `codex_thread.collect_verifier_native`.

Both raise `recorded argv differs from the resolved launch route` whenever the validation runs from another checkout. `tools/terminal_recovery.py` (near 289) already passes `retained_toolkit=Path(request["toolkit_root"])`.

What is re-resolved live: only the client script path, through `Path(__file__)`. What the retained record holds and is not consulted: the call's `dispatch_payload_binding.toolkit_root` and the launch context's `protected_dispatch.toolkit_root`. Both read `/Users/botmateusz/workspaces/claude/claude-skills` in the historical evidence (E-09). `tools/round_evidence.py`, named in the Area cell, is left unchanged: the source keeps `read_calls`'s signature and its no-`retained_toolkit` default, which a fresh launch still needs.

#### Reading at guide time

`docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-02` — From the toolkit root: `python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/hotfix-1632-20261019/readings/op02-retained-toolkit-reading.py`

Value at emission: `RoundEvidenceError: recorded argv differs from the resolved launch route`

The script calls `tools.outcome_measurement_recovery._retained_admission` with `tools.codex_thread._retained_verification_call` stubbed, over one retained app-server call bound to a synthetic toolkit root. Re-run at this guide's head `a827065e`: the same value. After this card: `KeyError: 'protected_dispatch'`. That is the source's named after-fix value: the first retained-launch check is no longer the refusal, and the minimal fixture fails on the `protected_dispatch` structure it deliberately omits.

#### What to do

1. In `tools/outcome_measurement_recovery.py` `_retained_admission` and `tools/codex_thread.py` `_retained_verification_call`, pass `retained_toolkit=Path(metadata["protected_dispatch"]["toolkit_root"])` to `round_evidence.read_calls`. Follow the pattern in `tools/terminal_recovery.py` near 289.
2. Leave `read_calls` itself unchanged.
3. Tests:
   - In `tests/test_outcome_measurement_recovery_refusals.py`, add a class without the heavy fixture `setUp`. Its retained verification call names a toolkit root other than the running one, and that root holds `tools/codex_thread.py`. `_retained_admission` (with `_retained_verification_call` stubbed, as the reading does) passes the launch-route check. A call whose binding `toolkit_root` differs from the context's `protected_dispatch.toolkit_root` refuses `retained launch is not bound to its original toolkit`.
   - In `tests/test_codex_thread.py`, `_retained_verification_call` passes the same check for that foreign root. A `read_calls` call with no `retained_toolkit` still refuses the foreign argv.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/outcome_measurement_recovery.py`, `tools/codex_thread.py`, `tests/test_outcome_measurement_recovery_refusals.py`, `tests/test_codex_thread.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `KeyError: 'protected_dispatch'` at the round's result commit, and never `RoundEvidenceError: recorded argv differs from the resolved launch route`.
- [ ] A retained call bound to a toolkit root other than the running checkout passes `_retained_admission`'s and `_retained_verification_call`'s launch-route check; a binding root differing from `protected_dispatch.toolkit_root` refuses `retained launch is not bound to its original toolkit`.
- [ ] `round_evidence.read_calls` without `retained_toolkit` still refuses an argv outside the running checkout (`tools/round_evidence.py` unchanged).
- [ ] The new tests pass at the round's result commit, and the foreign-root case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A retained call whose `provenance` is not `verification` is refused by `read_calls`'s retained branch, never admitted against the running checkout.
- A live `collect_verifier_native` from the same checkout that launched still collects: its context's `toolkit_root` equals the running root.

#### Test scenarios
- **Unit:** `_retained_admission` and `_retained_verification_call` over a foreign-root call, a mismatched-binding call and a non-verification call.
- **Integration:** the existing protected native collection tests in `tests/test_codex_thread.py` pass with the retained root threaded through.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3

### IMPL-3: The Handoff Scope cascade disappears with OP-01 and OP-02

**Source:** `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-03`
**Severity/Priority:** low
**Workstream:** A — Codex rollout compression and historical recovery re-validation
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 3562.7s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, baseline commit `34b66b56c6d9417401504530b9c288afb4e77e4e` (16.3.1). The count was measured by the SPA round's official gate at `f111cb1c09b00202fbf5cec2a16a1d590b4fa87b`. `34b66b56` differs from that commit only in two lifecycle reports, `CLAUDE.md` and `version.txt`, so the count stands for it. Per-module seconds from that gate, retained only to size the run, never a threshold: tests.test_outcome_measurement_recovery 780.4 s.

#### Context

Test-only. `references/finding_guard.py` `_validate_recovery_artifacts` (near 2922) sets `recovery_effect_refs` only after `validate_report` returns. When `validate_report` raises, `_validate_scope`'s fallback (near 2673) selects the `## Finding decisions row` role and reports the recovery's own EFF ref as unexplained. The source proved this is a cascade, not a defect (E-07, E-08), and owes no edit to `_validate_scope`, `_scope_ref_mismatch` or the `roles` order.

This card pins that proof in an executable fixture once IMPL-1 and IMPL-2 land. On the frozen clone, the Scope line cannot disappear even after both fixes. The clone's path differs from the recorded consumer root, so `_original_failure` still refuses `original launch provenance differs` (E-08's third patched run). That reading is recorded, not repaired.

#### Reading at guide time

`docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#OP-03` — From the toolkit root: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from references import finding_guard as g;assert Path('references/finding_guard.py').resolve()==Path(g.__file__).resolve();b=chr(96);scope=b+'docs/audits/example.md#EFF-01'+b;empty=g._validate_scope(g.Artifact(path='p.md',handoff={'Scope':scope},recovery_effect_refs=set()));full=g._validate_scope(g.Artifact(path='p.md',handoff={'Scope':scope},recovery_effect_refs={'docs/audits/example.md#EFF-01'}));print((empty,full))" references/finding_guard.py`

Value at emission: `(['Handoff Scope exact refs differ: Scope names docs/audits/example.md#EFF-01, which no ## Finding decisions row does'], [])`

Re-run at this guide's head `a827065e`: the same value. After this card: the same value, and the end-to-end test this card adds to `tests/test_outcome_measurement_recovery.py` reads the same cascade through `finding_guard.analyze` over a published fixture recovery. This is the target: with `recovery_effect_refs` populated, `_validate_scope` returns `[]`, so the cure is upstream (source Execution preview).

#### What to do

1. In `tests/test_outcome_measurement_recovery.py`, add one end-to-end test over `RecoveryFixture`. Publish a not-read recovery, then:
   - Move its original failure rollout to a `.jsonl.zst` sibling and remove the plain file.
   - Simulate a different running checkout by patching `tools.round_evidence.__file__` to a path under a temporary directory. That is the value `read_calls` resolves the live client from. Do not copy the toolkit.
   - Assert that `finding_guard.analyze(fixture.root)` reports no error and accepts the recovery's EFF closure.
2. In the same test, with only the rollout move applied and `__file__` unpatched, and again with only the `__file__` patch, assert that the errors hold the `not-read recovery:` line. Any `Handoff Scope exact refs differ` line in them must name that same artifact. The cascade never appears without its cause.
3. Change no byte of `references/finding_guard.py`. Extend `tests/outcome_recovery_fixture.py` only if a seam is missing.
4. Read E-02's command against the frozen clone at the result commit and record its output in the implementation report.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tests/test_outcome_measurement_recovery.py`, `tests/outcome_recovery_fixture.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `(['Handoff Scope exact refs differ: Scope names docs/audits/example.md#EFF-01, which no ## Finding decisions row does'], [])` at the round's result commit.
- [ ] The end-to-end test passes at the round's result commit: `finding_guard.analyze` reports `[]` for a published recovery whose original rollout is `.jsonl.zst`-only and whose validation runs under a patched `round_evidence.__file__`. Against the guide's base, the same fixture reports both the `not-read recovery:` line and the `Handoff Scope exact refs differ` line.
- [ ] `references/finding_guard.py` is byte-identical to the guide's base.
- [ ] E-02's command `python3 references/finding_guard.py open --root /Users/botmateusz/.local/share/plumbrule/delivery-evidence/hotfix-1632-20261019/asystent-frozen-cad25f9`, read at the result commit, prints neither `recorded argv differs from the resolved launch route` nor a rollout-unreadable reason for `docs/plumbrule/audits/outcome-review-alpha-acceptance-not-read-recovery-20261005-2252.md`. Its remaining lines are recorded verbatim. E-08 predicts `not-read recovery: outcome recovery: original launch provenance differs`, the clone-path artifact.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- With both triggers repaired, `analysis.accepted_recovery_closures` holds the recovery's achieved EFF, so the guard closes it rather than listing it open.
- With either trigger alone, the EFF stays open in `finding_guard.open_findings`, never silently closed.

#### Test scenarios
- **Unit:** none beyond the OP-03 reading, which exercises `_validate_scope` directly.
- **Integration:** `finding_guard.analyze` over the published fixture under the three trigger combinations named in What to do.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One native-rollout byte reader with the `.jsonl.zst` fallback and a named fail-closed reason when `compression.zstd` is absent | IMPL-1 | `tools/codex_native.py` | IMPL-1 (`codex_native.rows`, `protected_runtime_record._records`, `outcome_measurement_recovery._read`, `terminal_owner._operator_gate`), IMPL-3 |

**Note:** IMPL-1 creates the reader before IMPL-3 relies on it. Both run in the same agent, in card order.

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first. Split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range.

The writer runs through the delegated Codex pipeline under the operator's executor act `docs/audits/operator-decisions-20261014-1844-codex-delegation.md#X-01` (economy and standard).

One agent carries all three cards:

- IMPL-1 and IMPL-2 both change `tools/outcome_measurement_recovery.py`.
- IMPL-1 and IMPL-3 both change `tests/test_outcome_measurement_recovery.py`.
- IMPL-3 is blocked by both fixes, and its end-to-end fixture reads their combined effect.

### Guide execution wave 1 (single agent)
- Relation forced by: file ownership — IMPL-1 and IMPL-2 share `tools/outcome_measurement_recovery.py`, IMPL-1 and IMPL-3 share `tests/test_outcome_measurement_recovery.py`; dependency — IMPL-3 is blocked by IMPL-1 and IMPL-2
- **Agent 1 — Workstream A: Codex rollout compression and historical recovery re-validation** — IMPL-1, IMPL-2, IMPL-3 — files: `tools/codex_native.py`, `tools/protected_runtime_record.py`, `tools/outcome_measurement_recovery.py`, `tools/terminal_owner.py`, `tools/codex_thread.py`, `tests/test_codex_rollout_compression.py`, `tests/test_outcome_measurement_recovery.py`, `tests/test_outcome_measurement_recovery_refusals.py`, `tests/test_terminal_effect_gate.py`, `tests/test_codex_thread.py`, `tests/outcome_recovery_fixture.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 3 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-hotfix-1632` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands:

- Each card's own readings.
- `python3 -m unittest tests.test_codex_rollout_compression`.
- For the slow fixture modules (`tests.test_outcome_measurement_recovery`, `tests.test_outcome_measurement_recovery_refusals`, `tests.test_terminal_effect_gate`, `tests.test_codex_thread`), only the test classes a card adds or changes.
- `python3 -m mypy` and `python3 -m ruff check` over the changed files.

The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, through `round_evidence.py gate-run`, under the host lock and with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md`
- Scope: `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md#{OP-01,OP-02,OP-03}`
- State: `planned`
- Evidence: `a827065e0e3b84695cd424bc3673a3b8595375ab`; each reading re-run at that commit reproduces its value at emission, and E-02's guard reading reproduces both error lines
- Next: `/start-impl docs/impl-guides/operator-findings-20261019-1404-codex-rollout-compression-recovery-impl-guide-20261019-1424.md`
