# Pragmatic Review — v161

## Review moment
- **Date:** 2026-12-02 01:05:04
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones at the reviewed commit, the consumer's release and `main`)
- **Commit:** 89ea8e6f170595ef8441c33a7b7bafb84af4a5c3 — release: 16.12.60 — seven readers compare folded lifecycle identities, so the docs/plumbrule layout holds no known differential
- **Scope:** one class finding in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances"), blocker mode (G-426): the points a measurement-repair scope passes disagree on whether a reader inside a committed lifecycle artifact is editable.
  - **Trigger.** Consumer abdiag, toolkit 16.12.60, layout `docs/plumbrule/`, package `review-cycle-direct-change-20261201-2140`. Verification `…-verify-report-20261202-0014.md` emitted IV-01, `Probe defect`, whose Location is "`docs/plumbrule/impl-guides/quick-fixes-impl-guide-20261201-2140.md` IMPL-1 Read how (the F4 fixture of built())". The committed supplement, `measurement-repair`, `repair-preflight` and `prepare --measurement-repairs --attempt-context` passed. The writer edited one token of the guide plus code. `close-round` committed it (c2df8c1) and refused at collect. The coordinator restored the guide (8b2634b) and adopted it at a second close, which refused at the writer-union check. The intake was treated as data, and every claim was reproduced before it was believed. No consumer repository was read.
  - **Toolkit text read:**
    - `tools/round_evidence.py`: `repair_measurement_corrections` and its `artifact`, `effective_repair_guide`, `repair_guide_text`, `repair_feasibility`, `repair_preflight`, `repair_dispatch_context`, `generate_round`, `parse_integration_repairs`, `gap_collection`, the `collect`, `plan-admission`, `measurement-repair` and `repair-preflight` CLI branches of `main`.
    - `tools/wave_driver.py` (`render_brief`, `validate_writer_call`, `prepare`, `close_round`, `collect_flags`, `read_decisions`, `DECISIONS_PRECEDENCE`, `evidence_only_admission`, `no_writer_commit`); `tools/codex_wave.py` (`_repair_wave_guide`); `tools/worker_terminal_record.py` (`INTEGRATION_BOUNDARY`, `lifecycle_record`, `validate_writer_provenance`); `tools/reader_adjudications.py` (`read_reader_adjudications`); `tools/inner_redispatch.py` (`admit`, `cycle_identity_error`, `amend`); `tools/round_close.py` (`_committed_text`); `references/review-cycle-phase-contract.py` (`RepairMeasurementCorrection`); `references/finding_guard.py` (`guard_changes`, `inline_repair_bound`).
    - Contracts: `references/measurement-corrections.md`, `references/review-lifecycle.md`, `references/execution-cost-controls.md`, `references/runtime-execution.md`, `references/report-draft-preflight.md` (`## Evidence-only repair`), `references/historical-reader-adjudication.md`, `references/finding-class.md`, `references/untrusted-content.md`, CLAUDE.md, `pragmatic-review/SKILL.md`.
    - History: the guardian precedent (`docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261127-1357.md#IV-01` and `…-impl-guide-20261127-2148-verify-report-20261127-2318.md`), `docs/audits/pragmatic-review-report-v159.md` (format), the commits `288cd96e`, `b8c57705` and `21367524`.
  - **Where readings ran.**
    - `…/c30-next-20261116/v161/base`: a clean shared clone at the reviewed commit. The reproduction (R1) and the 16.12.60 recovery probe (R5) ran there, from modules copied in untracked.
    - `…/v161/clone`: the brief's clone. `fix-CR-01.patch` was written there, and this report was staged there (R11).
    - `…/v161/ctl`: a fresh clone at the reviewed commit with the patch applied from its file. The patched sweep, the targeted modules and lint ran there (R3, R4, R6–R8). `…/v161/rc` holds the revert controls (R9), `…/v161/rec` the patched recovery probe (R5), and `…/v161/apply-1081` the second apply check (R10).
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` from `mktemp -d`. Git was 2.54.0 (Apple Git-157), Python 3.14.10.
    - `claude`, `codex` and `tmux` shims that log and exit 97 were first on `PATH`; their log stayed empty, so no runtime and no tmux session was started. The readings are in `test.log` (R1–R11).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.60

## Summary

**The refusal is a toolkit defect, reproduced in both layouts (R1).** The points one measurement-repair scope passes disagree on one question: may a writer edit a reader that lives inside a committed guide?
- **Admitted:** `measurement-repair` and `repair-preflight` admit the attempt and say nothing. The projection adds the guide to the writer's files. The brief says "admits editing its reader only within this scope: `<guide>` IMPL-1 Read how".
- **Refused:** collect re-reads the attempt context and refuses "measurement repair immutable artifact was rewritten: `<guide>`". After a restore, the writer-union check refuses "only in the writer union (1): `<guide>`".
- **The refusals are right.** A committed lifecycle artifact is immutable, the reference's own projection sentence ends "The committed guide remains unchanged", and CLAUDE.md says "Never edit an immutable guide to grant this permission".

- **CR-01 (❌ crit.): one predicate, read at every point.** `round_evidence.immutable_reader` names a reader whose file is under the lifecycle boundary no writer produces. The projection adds no such file, and the brief forbids editing it. `measurement-repair` and `repair-preflight` list it as `immutable_readers` before any writer runs. The IV's full Recommendation (`adopted_reading`) stays the correction, applied by the independent verifier. Instances: 5.
- **The consumer's way out** keeps both refusals. Save the code diff, drop the two local commits and keep the reservation. After the fix, re-admit and dispatch the next identity the ledger allows. The delivery round is not spent; the writer dispatch is. See question (d).

**Lens note.** CR-01 subtracts a permission: no writer scope ever holds a lifecycle artifact. The reference stays byte-neutral (20,025 B). The new sentence is paid for by two case-state sentences that are history, not rules: round-12's "IMPL-113 stays verified, and the next attempt still repairs all five dirty cards" and 2258's "The real cycle remains bounded at 14 until a separate operator budget decision".

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | First found by: consumer — abdiag<br>**A measurement repair whose reader is a Read how inside the committed guide is admitted and projected into the writer's files, while collect and the writer-union check refuse the writer's use of it.**<br>• `tools/round_evidence.py:2620` `effective_repair_guide`: the projection behind `prepare`, `plan-admission`, `declare`, `collect` and `codex_wave` (through `repair_guide_text` and `_repair_wave_guide`), historical and dependency rows included. It adds the file at the start of the IV's Location to the card owner's files with no lifecycle check.<br>• `tools/wave_driver.py:1109` `render_brief` (line 1259): "admits editing its reader only within this scope: `<guide>` …".<br>• `tools/round_evidence.py:2976` `repair_preflight` and `tools/round_evidence.py:5917` `main` (`measurement-repair`): admit the attempt and name nothing.<br>• `references/measurement-corrections.md:90`: "only the exact probe file at the start of the IV's Location is added", with no lifecycle exclusion.<br>• Against them: `tools/round_evidence.py:2325` `artifact` (collect's attempt context) refuses the rewritten guide, and `tools/worker_terminal_record.py:1141` refuses the restore.<br>Class: every point a measurement-repair scope passes names a reader inside a lifecycle artifact and admits it to no writer; sweep: `python3 -c "import ast,pathlib as P;f=lambda p,n:next(x for x in ast.walk(ast.parse(P.Path(p).read_text())) if isinstance(x,ast.FunctionDef) and x.name==n);c=lambda x:any(isinstance(y,ast.Call) and getattr(y.func,'id',getattr(y.func,'attr',''))=='immutable_reader' for y in ast.walk(x));k=lambda x:any(isinstance(y,ast.Constant) and y.value=='immutable_readers' for y in ast.walk(x));[print(f'{p}:{f(p,n).lineno}') for p,n,t in (('tools/round_evidence.py','effective_repair_guide',c),('tools/wave_driver.py','render_brief',c),('tools/round_evidence.py','repair_preflight',k),('tools/round_evidence.py','main',k)) if not t(f(p,n))];r='references/measurement-corrections.md';'immutable_readers' in P.Path(r).read_text() or print(r)"`; instances: 5 | **Paid now: a consumer repair round is stopped with no lawful finish.**<br>• Reproduced in both layouts (R1): `measurement-repair`, `repair-preflight` and `prepare --attempt-context` exit 0. The projected files are `src/a.py` and the guide, and the brief offers the guide. `close-round` commits the writer and exits 1 at collect. The restore plus `--integration-path/--integration-repair` exits 1 at the writer-union check.<br>• The writer launch is spent (its reservation stays), the code change sits on an uncollectable commit, and a 16.12.60 re-dispatch offers the guide again (R5).<br>**Size:** `fix-CR-01.patch` numstat: `75 18 tools/round_evidence.py`, `10 2 tools/wave_driver.py`, `5 5 references/measurement-corrections.md`, `75 0 tests/test_measurement_corrections.py`, `25 0 tests/test_wave_driver.py`, `23 4 tests/test_round_evidence.py`, `5 0 tests/test_delivery_flow_e2e.py`, `6 0 tests/test_consumer_chain_e2e.py`, `241 0 tests/test_in_artifact_reader_e2e.py` | **Nothing a reader relies on.** What still holds:<br>• A reader file outside the lifecycle roots is projected exactly as before (round-12's `acceptance/probes/op_54.py`; `tests.test_consumer_chain_e2e_9` and `tests.test_codex_wave` green, R7).<br>• The adjudication, `adopted_reading`, the phase oracle's admission and every refusal are unchanged. Collect still refuses a writer that edits the guide anyway (R5, patched).<br>• Outputs gain `immutable_readers` only when one exists, so an attempt context without one stays byte-identical.<br>**One test fixture moves:** `test_template_integration_wave_and_record_only_files_cell` pinned the `none`-cell mechanics with a `docs/audits/source.md::Read how` reader. It now uses `probes/source_reader.py` and pins the in-artifact case.<br>**The reference is 20,025 B before and after;** `tests.test_skill_behaviour` is green (293 tests, R7). | **For the projection:** `288cd96e` (2026-09-21, round-12 Asystent), whose readers were probe files (`acceptance/probes/op_54.py::_census`).<br>**For the brief sentence:** `b8c57705`, v22 IMPL-11: "The sentence states that the supplement admits editing that reader only within that scope."<br>**For the moved fixture:** `21367524`, "a record-only files cell". None of the three names a reader inside a lifecycle artifact.<br>**Against editing one:** `references/review-lifecycle.md:17`; `references/measurement-corrections.md:92` ("The committed guide remains unchanged"); CLAUDE.md ("Never edit an immutable guide to grant this permission"); `tools/worker_terminal_record.py:40` ("Cards never grant those paths because no writer produces them"); and the guardian precedent, whose IV-01 named `docs/readings/gu_op02g.py`, "a committed copy of IMPL-2's `OP-02g` reading", and whose 2318 verification says "The first guide and its command stay immutable".<br>Searched `git log -S"def effective_repair_guide"`, `-S"only the exact probe file"`, `-S"admits editing its reader only within this scope"`, `-S"docs/audits/source.md::Read how"`, CLAUDE.md and the guardian reports. | **Subtract the lifecycle artifact from every writer scope, by one predicate.**<br>• `round_evidence.immutable_reader(correction)` returns the Location's file when `worker_terminal_record.lifecycle_record` holds, the boundary no writer produces. `effective_repair_guide` skips it; `reader_file` is its old inline parse.<br>• `render_brief` says "admits no edit of its reader: `<file>` is an immutable lifecycle artifact, so edit no byte of it; the IV's full Recommendation is the correction the independent verifier applies. Reader scope: …".<br>• `measurement-repair` and `repair-preflight` add `immutable_readers` (adjudication, card, reader, rule) when nonempty.<br>• The reference says so in the same bytes.<br>• Collect's rewrite refusal and the writer-union check are unchanged, and now agree with the projection by construction.<br>**Pins:**<br>• `LegacyInArtifactReaderTests` and `NewInArtifactReaderTests` (`tests/test_in_artifact_reader_e2e.py`): the consumer's route, attempt context included, through close-round, report, launch-verify, the verification's `Repair measurement verification`, observe and resume.<br>• `InArtifactReaderRepairTests` (2 tests), the in-guide brief assertion in `DecisionsSlotTests`, and the moved `none`-cell test.<br>**Revert controls (R9):** C1 (projection), C2 (brief), C3 (preflight) and C4 (supplement admission) each fail a pin, and the sweep prints that point.<br>**Inline fit: no** (R10: "it changes more than one file plus one added-only test file"; the code file alone: "it changes tools/round_evidence.py by more than 3 added or removed lines"). Route: P1 (`--commit-index --targeted-gate`) under G-64, or the full route. It applies to `main` as a hotfix (R10). |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v161.md#CR-01` | measurement-repair points that admit a reader inside a lifecycle artifact to a writer or do not name it | `python3 -c "import ast,pathlib as P;f=lambda p,n:next(x for x in ast.walk(ast.parse(P.Path(p).read_text())) if isinstance(x,ast.FunctionDef) and x.name==n);c=lambda x:any(isinstance(y,ast.Call) and getattr(y.func,'id',getattr(y.func,'attr',''))=='immutable_reader' for y in ast.walk(x));k=lambda x:any(isinstance(y,ast.Constant) and y.value=='immutable_readers' for y in ast.walk(x));[print(f'{p}:{f(p,n).lineno}') for p,n,t in (('tools/round_evidence.py','effective_repair_guide',c),('tools/wave_driver.py','render_brief',c),('tools/round_evidence.py','repair_preflight',k),('tools/round_evidence.py','main',k)) if not t(f(p,n))];r='references/measurement-corrections.md';'immutable_readers' in P.Path(r).read_text() or print(r)"`, run from the repository root; proxy: an AST census of four named functions (a call to `immutable_reader` in the projection and the brief, the `immutable_readers` key in the two admission outputs) and a substring of the reference, which reads whether each point names the shared predicate and never what it admits; negative control: the patched tree with the `immutable_reader` skip removed from `effective_repair_guide` (R9 C1) → `tools/round_evidence.py:2679` | 5 instances: `tools/round_evidence.py:2620`, `tools/wave_driver.py:1109`, `tools/round_evidence.py:2976`, `tools/round_evidence.py:5917`, `references/measurement-corrections.md`; target: 0 |

## Questions answered

1. **(a) Reproduction, both layouts** (R1; `tests/test_v161_repro_e2e.py` copied untracked into `…/v161/base`, one class per process and a fresh `TMPDIR` each; Legacy 57 s, New 53 s).
   - **The chain** (`DeliveryFlowFixture` and `AdmissionParityFixture`, `TWO_CARD_PACKAGE`, the consumer's own steps):
     1. Round 1 verifies IMPL-1 `partial` and IMPL-2 `verified`, with `IV-01` `Probe defect` `⚠️ med.` on IMPL-1. Its Location and Reader adjudications scope are "`<guide>` IMPL-1 Read how (the fixture print of its Reading at guide time)". `observe` O(1) and `resume` read `verify dirty`, dirty `[IMPL-1]`.
     2. A supplement with that Reader scope, committed through the dispatcher.
     3. `measurement-repair` exit 0, returning the Location verbatim as `reader_scope`.
     4. `repair-preflight --cards IMPL-1 --supplement <S>` exit 0, `launch_admitted: true`, saved as the attempt context.
     5. `prepare <guide> 1 <HEAD> --cards IMPL-1 --verification <V> --measurement-repairs <S> --attempt-context <ctx>` exit 0. Projected files: `['src/a.py', '<guide>']`. The brief's line: "- Supplement `<S>` SHA-256 `…` admits editing its reader only within this scope: `<guide>` IMPL-1 Read how (…)", and its "Files you own" lists both.
     6. The writer edits one token of IMPL-1's reading (`print('fixture')` → `print('fixture-read')`) and `src/a.py`.
   - **Then, identical in both layouts:**
     - `close-round 1 <run> --final` exit 1. Steps: `retain` skipped; `precommit`, `stage`, `commit` and `capture` ok; `close` failed with "close:collect: round evidence blocked: invalid attempt context: measurement repair immutable artifact was rewritten: `<guide>`". The writer commit is on the branch.
     - A restore commit (net guide diff against the wave base: empty), then `close-round … --integration-path <guide> --integration-repair '<guide>=restores the writer's guide edit'` exit 1: "close:collect: round evidence blocked: admitted tree changed paths differ from terminal writer union: only in the admitted tree (0): none; only in the writer union (1): `<guide>`".
     - Branch tail: restore, writer, the repair reservation, the supplement. That is the consumer's 8b2634b, c2df8c1 and d830104.

2. **(b) The owning contracts, quoted at the reviewed commit, and the decision.**
   - `references/review-lifecycle.md:17`: "a committed lifecycle artifact is immutable — corrections create a new linked file."
   - `references/measurement-corrections.md:61`: "Write a new, minute-stamped Markdown supplement beside the guide; commit it before launch. Never append to the committed guide or rewrite the IV report, source, earlier outcomes or ledger rows."
   - `references/measurement-corrections.md:89`: "These commands derive a transient ownership projection from the immutable guide: only the exact probe file at the start of the IV's Location is added to the single agent already owning that card. No directory, product path, sibling card or architecture change is admitted. The committed guide remains unchanged."
   - `references/measurement-corrections.md:71`, the reader adjudication's output: "Its returned `adopted_reading` is the **entire Recommendation cell** read from that IV; a performer cannot select an easier replacement or omit its product-work caveat." And at `:44`: "The entire Findings Recommendation remains the adopted reading, including any surviving product work."
   - `references/measurement-corrections.md:97`, the verifier: it "reads this supplement, the original source/card and the adjudicating IV, checks the diff stays inside the adjudicated reader change, verifies `at_target` and every other conjunct remain byte-identical, and measures positive and negative cases against the unchanged product requirement."
   - CLAUDE.md: "An independently adjudicated reader defect blocking a dirty card uses the same-guide committed supplement in `references/measurement-corrections.md`. Its full IV recommendation constrains the reader-only edit; the executable attempt records the correction. … Never edit an immutable guide to grant this permission."
   - `tools/worker_terminal_record.py:40`, the integration boundary: "Cards never grant those paths because no writer produces them."
   - **The decision: the projection must refuse.** A reader inside a committed lifecycle artifact (a guide's Read how, or any file under the audit, guide or cycle-state roots) is added to no writer scope.
     - The adopted reading, the IV's whole Recommendation, is the correction. The verifier applies it from the supplement and records it under `## Repair measurement verification`. The "reader diff" it checks is then empty by construction: the guide is byte-identical.
     - No edit is lawful. Two sentences decide it: "The committed guide remains unchanged" in the very paragraph that grants the projection, and "corrections create a new linked file".
     - The one lawful editable form is a reader outside the artifact, as the guardian verifier did. Its IV-01 named `docs/readings/gu_op02g.py`, "a committed copy of IMPL-2's `OP-02g` reading", and the 2318 verification records "The first guide and its command stay immutable". A Location naming such a file is projected as before.
     - The consumer's first expectation is therefore the right one. The second, "collect accepts the projected reader edit", would make the guide mutable.

3. **(c) The class finding, the sweep and the smallest fix** (R3, R4, R6–R9).
   - **Every point the scope passes, at the reviewed commit:**

     | Point | Reads | At 16.12.60 | In class |
     |---|---|---|---|
     | `read_reader_adjudications` (verification publication) | the IV's Location as Reader scope | admits a guide path (one backticked file with a suffix) | no: the adjudication itself is lawful |
     | `main`'s `measurement-repair` (supplement admission) | `repair_measurement_corrections` rows | returns them; names nothing | instance (`:5917`) |
     | `repair_preflight` (and every `--attempt-context` re-run) | the same rows | admits; names nothing | instance (`:2976`) |
     | `effective_repair_guide` (`prepare`, `plan-admission`, `declare`, `collect`, `codex_wave` launch and close; historical and dependency rows) | the Location's first file | adds the guide to the owner's files | instance (`:2620`) |
     | `render_brief` (`prepare`, `validate_writer_call`) | each correction of the agent's cards | "admits editing its reader only within this scope" | instance (`:1109`) |
     | `references/measurement-corrections.md` | — | "only the exact probe file … is added", no exclusion | instance |
     | `repair_measurement_corrections.artifact` (collect's attempt context) | the committed guide against its first addition | refuses the rewrite | no: agrees |
     | `validate_writer_provenance` (collect) | writer union against the admitted tree | refuses the restored writer path | no: agrees |
     | `generate_round` ownership (collect), `RepairMeasurementCorrection` (phase contract) | the projected text; the scope as text | follow the projection; judge no file | no: derived or neutral |

     **Count: 5**, as the sweep prints at base (R3). Patched: 0.
   - **The fix** is the subtraction in the Findings row. Each point now reads one predicate, `immutable_reader`, over the existing boundary `lifecycle_record`, and the two refusals are untouched.
   - **The e2e cells** drive the consumer's route in both layouts (R4):
     - `measurement-repair` and `repair-preflight` each print `immutable_readers` naming `IV-01`, `IMPL-1` and the guide, and `prepare` projects `['src/a.py']`.
     - The brief says "admits no edit of its reader: `<guide>` is an immutable lifecycle artifact, so edit no byte of it; …", and no line says "admits editing its reader".
     - The code-only writer's `close-round` is `ok`, and the guide blob is unchanged. The repair verification records `IV-01` `checked` and publishes. After `observe` O(2), `resume` reads dirty `[]`, `IMPL-1` verified and `open_target_ivs` `[IV-01]`: the IV stays carried, as the reference requires.

4. **(d) The consumer's recovery.** `<guide>` is `docs/plumbrule/impl-guides/quick-fixes-impl-guide-20261201-2140.md`, `<V>` its `…-verify-report-20261202-0014.md`, `<S>` the committed `…-measurement-repair-20261202-0035.md`, `<ledger>` the cycle ledger and `<out>` a directory outside the repository.
   - **The two local commits are dropped.** Neither arrangement the consumer can make is collectable, at 16.12.60 or after the fix (R5, both trees). With the guide edited at HEAD, collect refuses the rewrite; with it restored and adopted, the writer-union check refuses the writer's guide bytes. Both commits are local and unpushed, so dropping them rewrites no shared history and keeps the guide edit out of it.
   - **The delivery round is not spent.** `repair-preflight` after `git reset --hard` to the wave base returns the identical `state` (R5: "same state: True"). No implementation report or observation exists for the attempt.
   - **The writer dispatch is spent.** Its reservation stays at the wave base ("A started or aborted launch stays spent"). The next dispatch of IMPL-1's wave is the next identity:
     - the spent row reads `planned | 0`: the next is `"kind":"repair","cycle":1`;
     - it reads `repair | n` and its Bound column exceeds `n`: the next is `"cycle":n+1`;
     - it reads `repair | n` with Bound `n`: the next is refused, "INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent" (R5).
   - **No route at 16.12.60 is both lawful and safe, so this needs the fix.** The 16.12.60 re-dispatch projects the guide again (R5, base: `['src/a.py', '<guide>']`). An operator decision line cannot take it back: `DECISIONS_PRECEDENCE` says a line "removes no Definition of Done bullet, test or owned file".

   ```text
   git -C <abdiag> log -1 --format='%H %s' d830104                       # the reservation of wave1-20261201-231743 (or a descendant of it)
   git -C <abdiag> show d830104:<ledger> | grep -F 'wave1-20261201-231743'  # Kind, Cycle and Bound of the spent dispatch
   git -C <abdiag> diff d830104 c2df8c1 -- . ':(exclude)<guide>' > <out>/c2df8c1-code.patch
   git -C <abdiag> tag abdiag-c2df8c1-writer-evidence c2df8c1           # a tag, so `git branch --no-merged` reads no parked delivery
   git -C <abdiag> reset --hard d830104                                  # drops c2df8c1 and 8b2634b; the reservation stays
   # install the release carrying fix-CR-01, then:
   python3 <toolkit>/tools/round_evidence.py measurement-repair --root <abdiag> --guide <guide> --verification <V> --supplement <S>
   python3 <toolkit>/tools/round_evidence.py repair-preflight --root <abdiag> --guide <guide> --verification <V> --ledger <abdiag>/<ledger> --supplement <S> --cards IMPL-1,IMPL-7 > <out>/rp2.json
   python3 <toolkit>/tools/wave_driver.py prepare <guide> 1 "$(git -C <abdiag> rev-parse HEAD)" --cards IMPL-1 --verification <V> --measurement-repairs <S> --attempt-context <out>/rp2.json --execution-budget <out>/budget2.json --run-id <new-run-id> --decisions <out>/decisions.json <every other flag of the first prepare, unchanged>
   python3 <toolkit>/tools/wave_driver.py close-round 1 <new-run-id> <every flag of the first close, unchanged>
   ```

   - **The files:**
     - `<out>/budget2.json` is `{"record":"<ledger>","feedback":"<V>","kind":"repair","cycle":<the next identity>,"dispatch":"<new-run-id>"}`.
     - `<out>/decisions.json` keeps the writer's code change. It is `{"IMPL-1":["Start from the code diff of the earlier writer commit c2df8c1, saved at <out>/c2df8c1-code.patch: apply it, re-run your readings and keep only what meets the card."]}`. A decision line is an operator gate answer, so Mateusz approves it first. Without it, the new writer redoes the change from the card and IV-01.
   - **What to expect:**
     - `measurement-repair` and `repair-preflight` print `immutable_readers` naming the guide, and the brief forbids the edit.
     - Collect admits the code-only writer.
     - The report records `- **Measurement repair supplement:** <S>`. The verifier applies IV-01's Recommendation and records `IV-01` `checked` with the guide unchanged.
     - IV-01 stays open as a carried target until its own lifecycle closes it (R4).
   - **If the next identity is refused** (`repair | 1` at Bound 1), stop. The documented exhaustion rule applies, "exhaustion leads to formal verification if ready, else BLOCKED", and the next step is an operator decision through `/guide-me`. No toolkit change lifts it. The code also admits a `planned | 0` dispatch of the same wave after the spent repair (R5). `references/execution-cost-controls.md` forbids that ("A repeated planned wave/owner is a repair, never another free planned wave"), so it is open question 2, not a route.

## Readings

- **Base:**
  - R1: the reproduction, both layouts.
  - R2: the projection and the brief lines, inside R1.
  - R3: the sweep at base and patched.
  - R5: the recovery probe at base (Legacy) and patched (Legacy and New).
- **Patched:**
  - R4: the e2e cells.
  - R6: the unit tests.
  - R7: the targeted modules.
  - R8: lint.
  - R9: the revert controls and the sweep under each.
  - R10: the apply checks and the inline bound.
  - R11: this report's staged gate.
- **Targeted modules** (R7), on `…/v161/ctl`, one module per process and a fresh `TMPDIR` each: every module that drives the projection, the brief, `repair-preflight` or the fixture, the decision-supplement cells, the admission-parity cells, the censuses and the context budget. Results are in R7.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. `tests.test_terminal_bootstrap_sandbox` was not run: it starts the real `claude` CLI.
- **The consumer's ledger row was not read.** The next dispatch identity in (d) therefore branches on its Kind, Cycle and Bound; the commands read it first.
- **The `--decisions` line was not driven end to end.** The probe applied the saved diff in the new writer's worktree directly (R5).
- **A reader-only in-artifact repair was not measured.** That is a card with no product work left once its reader is adopted. Its writer would have nothing to write.
- **At `1081a0d7` only the apply check ran (R10).**
- **The real abdiag cycle was not resumed.** Its repository was not read.

## Open operator questions

1. **Route.** The patch exceeds the inline bound (R10). Should it land through P1 under G-64 as a hotfix from `main`, or through the full route?
2. **A noticed defect outside this lens.** `inner_redispatch.admit` admits a `planned | 0` reservation for a wave and owner already dispatched as `repair | 1` in the same attempt (R5). `references/execution-cost-controls.md` says "A repeated planned wave/owner is a repair, never another free planned wave". `test_relabeling_repeated_work_as_planned_and_integration_refuses` covers only planned after planned. Who owns it?
3. **A reader-only in-artifact repair.** With nothing for the writer to write, `no_writer_commit` would end its wave blocked. `## Evidence-only repair` covers only missing recordings. Which route should such a card take: a remeasurement, or an evidence-only form?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| collect's rewrite refusal (`repair_measurement_corrections.artifact`) | one refusal per rewritten artifact | it keeps a committed guide immutable, and it caught the consumer's writer; after the fix it fires only for a writer that disobeys the brief | R1, R5 |
| the writer-union check (`validate_writer_provenance`) | refuses a restored writer path | it refuses silent loss of writer output; a writer's guide edit is not lawful output to drop silently either, so the recovery drops the commits instead | R1, R5 |
| the verifier's in-guide adjudication (`read_reader_adjudications` admitting a guide path) | none | a guide's Read how can be defective; the adjudication stays the authority and only the projection changes | R4 |
| the projection of a reader file outside the lifecycle roots | one file per correction | the round-12 route (`288cd96e`) and the guardian form | `tests.test_measurement_corrections` (24 tests, R6) |

## Additive recommendations found and dropped

- **Collect accepting the projected reader edit.** That would make a committed guide mutable.
- **A writer-union carve-out for an integration-restored lifecycle path.** It would weaken the silent-loss guard to rescue one local commit that the recovery drops anyway.
- **Refusing an in-guide Location at `measurement-repair`.** The adjudication is lawful, and the card's product work still needs its repair round.
- **A relabel check in `inner_redispatch`.** It is an addition, so it is open question 2.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `89ea8e6f170595ef8441c33a7b7bafb84af4a5c3`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v161.md`
