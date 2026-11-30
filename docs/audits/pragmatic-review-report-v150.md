# Pragmatic Review — v150

## Review moment
- **Date:** 2026-11-30 04:51:37
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached clone of the wave-2 writer worktree)
- **Commit:** 7a37393b0a8a66ad50359e716c26cedebbea6e57 — Chain matrix fix: initial Source tuple, outcome tail and repair fixtures [IMPL-2]
- **Scope:** the four D8-A chain-matrix cells that exit 1 at the reviewed commit, in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances").
  - **Subject.** `tests.test_consumer_chain_e2e_5` (`LegacyDecisionSupplementTests`, `NewDecisionSupplementTests`) and `tests.test_consumer_chain_e2e_6` (`LegacyScopedOutcomeTests`, `NewScopedOutcomeTests`), and the toolkit routes they drive: `round_close.py report` (the facts route in `tools/report_preflight.py`), `observe`, `resume --outcome` and the scoped-outcome replay in `tools/round_close.py`.
  - **Trigger.** The wave-2 fix stage's return (`records.noindex/c30-cce-w2/codex-B.fix-return.txt`) reported the four cells as unfixed. The return was treated as a peer's claim set; every failure was reproduced before it was believed. No consumer repository was read.
  - **Toolkit text read:**
    - `tools/round_close.py` (`_ClosingOutcomeReplay.replay` and `summary`, `_replay_scoped_outcome`, `_replay_outcome_group`, `scoped_scope_changes`, `_committed_scoped_outcomes`, `_first_write`, `_adding_commit`, `artifact_file`, `_committed_text`, `resume_machine`), `tools/report_preflight.py` (`draft`, `draft_errors`), `tools/pre_admission_report.py`, `tools/outcome_measurement_recovery.py` (Scope rendering), `tools/round_evidence.py` (`merge_collections`), `references/finding_guard.py` (`_parse_iv_carry`, `finding_identity_aliases`, `finding_target_cards`, the Handoff Scope check, `inline_repair_bound`), `references/review-cycle-phase-contract.py` (`PhasePointers`, `begin_scoped_outcome`, `finish_scoped_outcome`, `_closing_scope`, the repair-carry rule in `accept_verification`).
    - `tests/test_source_field_census.py` (v149's `physical_open_census`), `tests/test_round_close_outcome_resume.py` (`OutcomeResumeFixture`, `ScopedOutcomeReplayTests`), `tests/test_delivery_flow_e2e.py` (`DeliveryFlowFixture`), `tests/test_consumer_chain_e2e*.py`.
    - `references/prototype-delivery-phase-machine.md` (`## Scoped outcome admission`), `review-cycle/SKILL.md` (scoped outcome), `outcome-review/SKILL.md` (`## Scoped admission`, report template), `impl-verify/SKILL.md` (`## Carried target IVs`), `references/measurement-corrections.md`, `references/review-lifecycle.md` (decision vocabulary), `references/report-draft-preflight.md`, `references/finding-class.md`, `references/inline-repair.md`, `references/untrusted-content.md`, and `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md` (`OP-02`, G-403).
  - **Where readings ran.**
    - `…/c30-next-20261116/v150/clone`: a `git clone` of the writer worktree, detached at the reviewed commit, with the four patches applied in the working tree.
    - `…/v150/base-clone`: a second clean clone at the reviewed commit, for the base readings and the apply checks.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, and used a fresh `TMPDIR` from `mktemp -d` under the system per-user temp directory. Git was `2.54.0 (Apple Git-157)`, Python 3.14.10, ruff 0.16.2.
    - No real `claude` or `codex` was started. The readings are in `test.log` (R1–R11).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.52

## Summary

**All four failures are real toolkit defects, and both cells also drive the chain wrongly.** Three toolkit root causes give three findings. With all four patches applied, every cell of the 12-cell matrix passes (R6).

- **CR-01 (⚠️ med.): the facts route cannot publish a repair verification that must carry an open target IV.** `report_preflight.draft` derives Handoff Scope from card rows and new findings only, so it leaves out `## Carried target IVs`. `finding_guard` then refuses with "Handoff Scope must include every Carried target IV original ref" (R5 C1). The contract requires the carry: "a repair verification must carry every target IV open on entry, by its exact original ref". So every consumer that drafts that report through the documented `draft --facts` / `report` route is blocked. A hand-written report is the only way round it. **Instances: 1.**
- **CR-02 (❌ crit.): resume replays a scoped outcome only while its verification is still the chain head.** The live contract and `review-cycle/SKILL.md` say otherwise: "Completion binds the frozen admission even if repair has since advanced the verification head." After any repair round, `resume --outcome` therefore refuses with "closing source, head or order does not follow the reconstructed chain" (R1). That blocks the shape OP-02 names: "a scoped outcome measuring a verification's eligible subset beside dirty repair". **Singular:** one replay engine and one boundary defect, read in three places.
- **CR-03 (❌ crit.): in a layout-`new` repository, the scoped-outcome resume handles paths in the legacy spelling only.**
  - It hands the folded phase pointer to a `git log --follow` read ("has no committed history", R1).
  - It hands a physical path to a phase-contract identity field.
  - It looks up folded identities in report text that spells refs physically.
  - It is a sibling of v149 CR-01: the same `CLAUDE.md` rule, broken where v149's census did not look.
  - **Instances: 8.** One is the Git read the brief named; seven are unfolded comparisons, which surfaced one by one as each fix let the cell run further.
- **Fixture defects.** Nine of them, listed in question 2, are corrected by `fixture.patch`. The most consequential: the decision-supplement cell expected `verify clean` after the repair while IV-01 stayed open, and nothing closed it. The cell now carries IV-01 and closes it with a `landed` decision row.

**The cost is paid now.** OP-02's cells cannot land, and a consumer chain in either shape is blocked. **Breakage is clean:** 58 targeted modules and lint are green on the patched clone (R7, R8).

**Lens note.** The patches add a census and route tests; that is the brief's direction. The subtractions are three second rules that contradict a first one:
- a second Scope derivation that drops a section the reader requires;
- a second head binding in resume that contradicts the contract's frozen admission;
- a second, legacy-only spelling of one identity.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/report_preflight.py` `draft` derives Handoff Scope as `scope = [*refs, *artifact.findings]` (line 3098), so a `## Carried target IVs` section in the facts never reaches Scope. The same report then fails `finding_guard`'s Scope check ("Handoff Scope must include every Carried target IV original ref"). `draft_errors` validates that very section (`artifact.carried_ivs`, line 2340). Class: every report producer that derives Handoff Scope includes every ref the lifecycle reader requires there; sweep: `python3 -c "import pathlib;[print(f'{p}:{n}') for p in ('tools/report_preflight.py','tools/pre_admission_report.py','tools/outcome_measurement_recovery.py') for n,l in enumerate(pathlib.Path(p).read_text().splitlines(),1) if 'scope = [*refs' in l and 'carried_ivs' not in l]"`; instances: 1 | **Paid by every repair verification drafted through the facts route while a target IV at or above the floor is open.** `accept_verification` requires the carry. `references/measurement-corrections.md` keeps the IV open through the repair: "No IV closes from this table". So the measurement-repair route of `references/measurement-corrections.md` cannot finish through the documented producer. **Workaround:** hand-write the report and run `preflight`, which accepts the section. This is why the finding is `⚠️ med.`. **Size:** one line plus a two-line comment | **Nothing.** The derived Scope gains only refs the reader already demands. Every role without a carry section renders byte-identical Scope; 72 `tests.test_report_preflight` and 125 `tests.test_lifecycle_gate_dispatch` tests are green (R7). The other two Scope producers are out of the class by reading. `pre_admission_report` renders the blocked cards of a refusal, which closes nothing and carries nothing. `outcome_measurement_recovery` renders its recovery refs | **For:** `impl-verify/SKILL.md`: "Retain these refs in Handoff Scope". `finding_guard`'s Scope check. `references/report-draft-preflight.md`: "Source and Scope are derived from the tuple and the report's own rows". **Against:** none found. Searched `git log -S"scope = [*refs"`, `git log -S"Carried target IVs" -- tools/report_preflight.py`, and `CLAUDE.md` | **Subtract the second Scope rule.** The facts route derives Scope from all three row sets the reader counts: `scope = [*refs, *artifact.findings, *artifact.carried_ivs]`. Pins: both decision-supplement cells, which now carry IV-01 through the facts route (`fixture.patch`). Revert control R5 C1 brings back the reader's refusal. `fix-CR-01.patch` numstat: `3 1 tools/report_preflight.py`. **Inline fit: bound yes** (R9: `inline_repair_bound` returns `None`), but the cells that prove it need `fixture.patch`, which removes lines from three test files, so the proof cannot ride in the same inline commit. P1 route, or inline plus a separate fixture commit |
| CR-02 | 6 | ❌ crit. | `tools/round_close.py`. `_ClosingOutcomeReplay.replay` breaks on a scoped report whose `Verification report` is not the *current* chain head (line 3467). Its only callers run at observation boundaries in `VERIFY_CLEAN`, `OUTCOME` or `EFFECT_PLAN` (line 7054), at an effect replan, and once at the end (line 7474). None of them runs while a dirty verification is the head. So a scoped outcome admitted at a dirty head stays pending once repair advances the head, and `summary` refuses (line 3515). `_replay_scoped_outcome` (line 3631) and the omission refusal (line 3425) read the same current head. Class: singular — `_ClosingOutcomeReplay`, driven by `resume_machine`, is the one reader that replays a scoped outcome against a verification head; its three head reads share this one boundary defect, and `wave_driver.launch_outcome` selects scoped reports by source, not head (R3) | **Paid by every chain that measures a scoped outcome beside dirty repair and then repairs.** That is the coexistence `references/prototype-delivery-phase-machine.md` admits: "repair may advance its head without invalidating completion of the already admitted measurement". The cell breaks at its first resume after the repair (R1). Fixing it also exposes the inverse loss. Before, a committed scoped report bound to an earlier head was silently skipped by the omission refusal. It is now named or refused at its own boundary (fixture defect 5). **Size:** 14 added lines | **Nothing.** The replay keeps its order checks and runs no new kind of outcome: `scoped_only` breaks on any closing or recovery report. `begin_scoped_outcome` already admits `VERIFY_DIRTY` and `IMPLEMENT` with the head the report names. All 53 `tests.test_round_close_outcome_resume`, 35 `tests.test_resume_closures` and 23 `tests.test_round_close_effect_branch` tests are green (R7) | **For:** `review-cycle/SKILL.md`: "Completion binds the frozen admission even if repair has since advanced the verification head". `references/prototype-delivery-phase-machine.md`: "these committed Markdown facts reconstruct the ephemeral admissions/results on resume". **Against:** none found. The clean-phase boundary replay exists for the reason the dirty one now needs: `test_scoped_report_replays_before_its_effect_enters_the_observation`. Searched `git log -S"before_commit=next_observation_commit"`, `git log -S"_committed_scoped_outcomes"`, and `CLAUDE.md` | **Subtract resume's second head rule.** Replay each scoped report at the boundary where its own verification is the head. (1) `replay(..., scoped_only=True)` breaks on any non-scoped report. (2) The observation-boundary replay also runs in `VERIFY_DIRTY`, scoped only. (3) Before each later implementation attempt is admitted, a scoped-only replay drains reports bound to the head that is about to advance. Pins: both scoped-outcome cells (with `fixture.patch`). Revert control R5 C2 brings back the reported refusal. Hunk (2) is not pinned: reverting it alone leaves the cells green (R5 C2b). It follows the clean-phase rule, for a scoped `EFF` entering an observation at a dirty head. `fix-CR-02.patch` numstat: `14 0 tools/round_close.py`. **Inline fit: no** (R9: "it changes tools/round_close.py by more than 3 added or removed lines"). P1 route |
| CR-03 | 6 | ❌ crit. | `tools/round_close.py`, the scoped-outcome resume path. Sites:<br>• `_replay_scoped_outcome` passes `machine.pointers.verification_chain_head`, a folded identity, to `_adding_commit` → `git log --follow -- <path>` (line 3636).<br>• It looks up folded finding and card refs in the raw `Scoped card evidence` text, with `in` and `.find` (lines 3748, 3753, 3755, 3758).<br>• `_replay_outcome_group` compares the written `Reused scoped achievements` refs with folded admission identities (lines 4331, 4333).<br>• `scoped_scope_changes` puts a physical path into `ScopedScopeChange.closing_verification_report`, which the contract compares with the folded pointer (line 4495).<br>Class: every resume read of a lifecycle path keeps `CLAUDE.md`'s split — a folded identity is resolved before a Git history read, and both sides of an identity comparison are folded; sweep: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests.test_source_field_census import physical_open_census as p,identity_spelling_census as c;[print(s) for s in p(Path('.'))+c(Path('.'))]"`; instances: 8 | **Paid by every layout-`new` repository that measures a scoped outcome.** The first scoped observation refuses: "has no committed history" (R1). Each later site refuses in turn once the one before it is fixed: "scoped card evidence does not prove … verified in declared scope", then "reused scoped evidence differs from its admitted report", then "closing scope changes must bind the named measurement commit and current verification". A consumer writing exact `docs/plumbrule/…` refs hits every site. A consumer writing the folded spelling hits the Git read and the contract field. **Per site:** 1–4 lines | **Nothing.** `_committed_text` and `canonical_ref` are the existing resolver and identity helper. A legacy repository resolves and folds every path to itself, so `ScopedOutcomeLayoutTests` passes on the base tree for `OutcomeResumeFixture` (R5 C3b). It fails there for both layout-`new` fixtures. All 187 `tests.test_round_close` and 130 `tests.test_round_close_2` tests are green (R7). No `SKILL.md` or mandatory-path file changes | **For:** `CLAUDE.md` (Lifecycle): "Alias folding belongs to identity comparisons and open-set digests; Git reads use the uniquely resolved physical artifact path". `round_close.artifact_file`: "never use aliases as Git paths". `docs/audits/pragmatic-review-report-v149.md#CR-01` fixed the same rule for Source and card refs. Its census read neither the phase machine's pointers nor comparisons, so it reads 0 at the reviewed commit (R3). **Against:** none found. Searched `git log -S"verification_commit = _adding_commit"`, `git log -S"closing_verification_report=closing_path"`, and `git show d38ed9b1 --stat` | **Subtract the legacy-only spelling.** (1) Resolve the pointer with `_committed_text` before `_adding_commit`; this deletes the duplicate `_committed_text` read further down. (2) Fold the `Scoped card evidence` text's backticked refs with `canonical_ref` once. (3) Fold the reused row's report and card refs. (4) Store `canonical_ref(closing_path)` in `ScopedScopeChange`. Census changes in `tests/test_source_field_census.py`:<br>• `physical_open_census` takes `PhasePointers`' `str` fields as identity sources, derived from the contract by AST, never listed by hand.<br>• `identity_spelling_census` is new. It finds physical paths handed to `contract.`/`machine.` calls, except `plan_implementation_invocation`, which renders a caller's command from physical paths by design. It also finds written refs compared with folded identities.<br>• Planted controls: `test_the_physical_census_sees_a_phase_pointer_handed_to_git_history` and `test_the_spelling_census_sees_each_unfolded_comparison`.<br>Route tests: `ScopedOutcomeLayoutTests` in `tests/test_round_close_outcome_resume.py`. Each of its two tests runs the legacy layout, layout `new` with folded spellings, and layout `new` with physical spellings. Each hunk's revert moves both the census and the tests by its own sites (R5 C3). `fix-CR-03.patch` numstat: `85 0 tests/test_round_close_outcome_resume.py`, `332 1 tests/test_source_field_census.py`, `12 5 tools/round_close.py`. **Inline fit: no** (R9: "it changes more than one file plus one added-only test file"). P1 route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v150.md#CR-01` | Handoff Scope derivations in the report producers that leave out the carried target IVs | From the repository root run `python3 -c "import pathlib;[print(f'{p}:{n}') for p in ('tools/report_preflight.py','tools/pre_admission_report.py','tools/outcome_measurement_recovery.py') for n,l in enumerate(pathlib.Path(p).read_text().splitlines(),1) if 'scope = [*refs' in l and 'carried_ivs' not in l]"`; proxy: a substring match for a Scope list assembled from `*refs` whose line does not name `carried_ivs`; negative control: the patched tree, whose line reads `scope = [*refs, *artifact.findings, *artifact.carried_ivs]` -> no output (R4) | 1 instance: `tools/report_preflight.py:3098`; target: 0 |
| `docs/audits/pragmatic-review-report-v150.md#CR-02` | exit status of the legacy scoped-outcome chain cell | `python3 -m unittest tests.test_consumer_chain_e2e_6.LegacyScopedOutcomeTests`, from the repository root with a fresh `TMPDIR`; the reading is the process exit status | exit 1 at `7a37393b` ("resume/outcome: closing source, head or order does not follow the reconstructed chain", R1); target: exit 0, with `fixture.patch` applied for the cell's own defects |
| `docs/audits/pragmatic-review-report-v150.md#CR-03` | resume sites that hand a folded identity to a Git history read or compare a lifecycle path in an unfolded spelling with a folded identity | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests.test_source_field_census import physical_open_census as p,identity_spelling_census as c;[print(s) for s in p(Path('.'))+c(Path('.'))]"`; proxy: two AST taint censuses — identities from the identity helpers and `PhasePointers` fields into a derived Git-history opener, and resolved physical paths or written refs (`findall`, `_package_field`, `_field`) compared with folded identities or handed to a `contract.`/`machine.` call; negative control: the patched tree with only the `scoped_scope_changes` hunk reverted -> `tools/round_close.py:4505` (R5 C3) | 8 instances: `tools/round_close.py:3636`, `tools/round_close.py:3748`, `tools/round_close.py:3753`, `tools/round_close.py:3755`, `tools/round_close.py:3758`, `tools/round_close.py:4331`, `tools/round_close.py:4333`, `tools/round_close.py:4495`; target: 0 |

## Questions answered

1. **(a) Reproductions at `7a37393b`** (`test.log` R1; `python3 -m unittest <TestCase>`, one process each).
   - `LegacyDecisionSupplementTests` (73.2 s) and `NewDecisionSupplementTests` (72.7 s):

     ```text
     AssertionError: legacy_decision_supplement/observe: expected exit 0, got 1; round close blocked: a repair verification must carry every target IV open on entry, by its exact original ref; missing ['docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0200.md#IV-01']
     AssertionError: new_decision_supplement/observe: expected exit 0, got 1; round close blocked: a repair verification must carry every target IV open on entry, by its exact original ref; missing ['docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0200.md#IV-01']
     ```

   - `LegacyScopedOutcomeTests` (74.0 s), failing at the resume after the repair round (`test_consumer_chain_e2e_6.py`, `repaired_resume`):

     ```text
     AssertionError: legacy_scoped_outcome/resume: expected exit 0, got 1; round close blocked: resume/outcome: closing source, head or order does not follow the reconstructed chain
     ```

   - `NewScopedOutcomeTests` (44.0 s), failing at the first scoped observation, O(2):

     ```text
     AssertionError: new_scoped_outcome/observe: expected exit 0, got 1; round close blocked: resume: docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0200.md has no committed history
     ```

     The traceback (R2) runs `observe` → `_validate_observation_targets` → `resume_machine` → `_ClosingOutcomeReplay.replay` → `_replay_scoped_outcome` (line 3636) → `_adding_commit` → `_first_write`.
   - Each cell also reports the chain self-check: "never logged its declared steps […]".

2. **(b) Classification.**
   - **Defect 1 is a toolkit defect plus fixture defects.**
     - **Toolkit (CR-01).** The contract makes the carry mandatory, and `references/measurement-corrections.md` keeps IV-01 open through the repair ("the ordinary rule carries every target IV forward until its lifecycle work is independently closed"; "No IV closes from this table").
     - `references/report-draft-preflight.md` makes the facts route a documented producer of verification reports, and that route cannot render the Scope the reader requires (R5 C1).
     - A consumer following `references/measurement-corrections.md` with the facts route hits the refusal.
   - **Fixture defects in the decision-supplement cell:**
     1. The IV row heads its card column `Card`. `impl-verify`'s template and `finding_guard.finding_subjects` read `Source`, so the carry's card binding read empty: "carried target IV must retain an original ref from the exact predecessor".
     2. The repair verification had no `## Carried target IVs` section.
     3. The cell expected `verify clean` after the repair with IV-01 still open, and nothing closed IV-01. The cell now records a `landed` decision row: the reader correction went in as the repair round's commit on `src/a.py`, and no card plans IV-01 (`references/review-lifecycle.md`: "`landed` closes a finding no card planned"). O(2) then omits IV-01.
     4. The closing launch passed both rounds' collections; see defect 7.
   - **Defect 2 is a toolkit defect plus fixture defects.**
     - **Toolkit (CR-02).** The contract and `review-cycle` bind a scoped completion to its frozen admission, and resume binds it to the current head.
   - **Fixture defects in the scoped-outcome cell:**
     5. O(3) omits the committed scoped report from `--outcome`. With CR-02 the toolkit's existing refusal applies: "committed scoped report omitted from explicit replay".
     6. The second `launch-outcome` reuses the first one's `--out`: "refusing to replace existing gap collection artifact".
     7. The launch and terminal pass the initial and repair collections together. Both admit the repaired card's writer: "writer 'agent-2/writer' is admitted by more than one collection" (`merge_collections` merges disjoint sets).
     8. The closing outcome reuses the scoped report's path: "report/write: … already exists".
     9. The closing outcome reuses the scoped outcome's launch owner: "outcome needs a fresh independent owner".
   - **Defect 3 is a toolkit defect (CR-03).** The cell spells refs as G-403 (3) prescribes and as a consumer writes them. The four refusals are the toolkit's.

3. **(c) The class sweeps** (`test.log` R3, R4).
   - **For 3: the Git-history reads that take a folded identity.**
     - Base: `physical_open_census` reads 0 (R3). v149's sources are the Source and card readers and the identity helpers; the phase machine's pointers are not among them.
     - Adding `PhasePointers`' 18 `str`-typed fields as sources finds **1**: `tools/round_close.py:3636`. The census derives `_history` → `_first_write` → `_adding_commit` as path openers on its own.
     - Read by hand and out of the class:
       - every other `_adding_commit`/`_first_write`/`_history` caller passes `segment.physical`, a `_committed_text` result or `artifact_file(...)`. Examples: `round_close.py:7083`, `scoped_scope_changes`, `global_gate_resumption`, `report_preflight.attempt_base_commit`, `outcome_measurement_recovery._first_commit`;
       - `round_evidence.py:4415` passes a `_progress_chain` physical report;
       - `observation_correction.py:425` passes the ledger path.
     - The broader probe (every `str` field of every contract dataclass) gives 58 sites at base, all name collisions (`name`, `report`, `command`). It was rejected as a sweep.
   - **The comparison sweep (same root cause).** `identity_spelling_census` over `tools/*.py` finds **7** at base, all in the scoped-outcome resume path: `round_close.py:3748`, `:3753`, `:3755`, `:3758`, `:4331`, `:4333` and `:4495`. One exception is recorded by design: `round_close.py:7552` (`plan_implementation_invocation`, from physical paths).
     - Total **8**, one root cause, one finding.
     - Patched: **0** (R4).
     - Each hunk's revert moves the census by its own sites (R5 C3).
   - **For 2: every reader that compares a scoped report's verification with a head** (R3):
     - `_ClosingOutcomeReplay.replay`, the head check (`:3462`, `:3467`);
     - its omission refusal, keyed on the current head (`:3425`/`:3430`);
     - `_replay_scoped_outcome` (`:3631`, `:3645`);
     - `_committed_scoped_outcomes` (`:4448`), its helper.
     - `has_scoped_history` (`:6709`) iterates every chain link and is out of the class.
     - `wave_driver.launch_outcome` (`:6385`) selects scoped reports by source.
     - The defect is that none of these runs while a dirty head is current. That is one boundary in one engine, so the finding is `singular`. The replay call sites are `:7058` (clean phases only), `:7189` and `:7474`.
   - **For 1: must the facts route express carried IVs, and which producers lack it?**
     - Yes. The route is a documented verification producer, and the contract makes the section mandatory on every repair verification entered with an open target IV.
     - Producers that derive a Handoff Scope: `report_preflight.draft` (lacks it: **1**), `pre_admission_report` (a refusal that carries nothing) and `outcome_measurement_recovery` (recovery refs).
     - `draft_errors` already validates a carry section, so the reader side needs nothing.
   - **Patches.** One per finding, each applying alone and all four together at `7a37393b` (R10). Regression tests in both layouts:
     - the four decision-supplement and scoped-outcome cells (with `fixture.patch`);
     - `ScopedOutcomeLayoutTests` (legacy, new-folded, new-physical);
     - the planted census controls.

4. **(d) The 12-cell matrix with all patches applied** (`test.log` R6; each module alone, one process, fresh `TMPDIR`, wall seconds). Every module exits 0.

   | Module | Cells | Result | Seconds |
   |---|---|---|---|
   | `tests.test_delivery_flow_e2e_2` | legacy base | `Ran 1 test`, OK | 48.8 |
   | `tests.test_consumer_chain_e2e_2` | new base | `Ran 1 test`, OK | 46.7 |
   | `tests.test_consumer_chain_e2e` | new target-iv-replan (+ 23 reader tests) | `Ran 24 tests`, OK | 89.1 |
   | `tests.test_consumer_chain_e2e_3` | new discharge-residue, legacy target-iv-replan | `Ran 2 tests`, OK | 148.3 |
   | `tests.test_delivery_flow_e2e_3` | legacy discharge-residue (+ 1) | `Ran 2 tests`, OK | 76.0 |
   | `tests.test_consumer_chain_e2e_4` | legacy and new landed | `Ran 2 tests`, OK | 121.8 |
   | `tests.test_consumer_chain_e2e_5` | legacy and new decision-supplement | `Ran 2 tests`, OK | 205.5 |
   | `tests.test_consumer_chain_e2e_6` | legacy and new scoped-outcome | `Ran 2 tests`, OK | 186.1 |

   **`_5` and `_6` exceed OP-02's 150 s module DoD** (G-403 (6)): each cell now runs to `terminal` through a repair round and a second outcome, about 103 s and 93 s per cell. Splitting each module into one cell per shard would bring every module under 150 s. That is a sharding decision for the card owner, not a toolkit finding.

## Readings

- **Base:** R1 (the four reproductions), R2 (traceback), R3 (class sweeps over the base tree, with the patch's census copied in and removed again).
- **Patched:** R4 (sweeps 0), R5 (revert controls C1, C2, C2b, C3, C3b, C3c), R6 (the 12 cells), R7 (targeted modules), R8 (lint), R9 (inline bound), R10 (`git apply --check` on the clean base clone), R11 (this report's staged gate).
- **Targeted tests** on the final patched tree: 58 modules, one process and a fresh `TMPDIR` each (R7). They are every test module that imports `round_close` or `report_preflight` outside the e2e matrix, plus `tests.test_lightweight_contract`, `tests.test_git_spawn_census` and `tests.test_delivery_flow_e2e`. All exit 0, among them:
  - `tests.test_round_close` 187, `tests.test_round_close_2` 130, `tests.test_round_close_outcome_resume` 53;
  - `tests.test_report_preflight` 72, `tests.test_resume_closures` 35, `tests.test_source_field_census` 24;
  - `tests.test_round_evidence` 234, `tests.test_wave_driver` 180, `tests.test_wave_driver_2` 112;
  - `tests.test_review_cycle_phase_contract` 277, `tests.test_falsifiable_card_contract` 231 (`skipped=6`);
  - `tests.test_lifecycle_gate_dispatch` 125, `tests.test_delivery_flow_e2e` 17;
  - `tests.test_lightweight_contract` 130, which includes the prose-assertion sweep.
- **Lint** on the patched clone, all exit 0: `ruff format --check .` ("341 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files").
- **One correction while measuring.** `ProseAssertionSubjectTests` first flagged two `assertIn` lines the census test added. They were rewritten as one `assertEqual`, after which `tests.test_lightweight_contract` passes (R7).

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. The touched modules and every module importing the touched files were run.
- **CR-02's dirty observation-boundary hunk is not pinned.** Reverting it alone leaves the scoped cells green (R5 C2b). No cell measures a scoped `EFF` entering an observation at a dirty head. The hunk mirrors the clean-phase boundary that `test_scoped_report_replays_before_its_effect_enters_the_observation` pins.
- **A scoped report published after the repair verification but bound to the earlier head is not replayed.** `review-cycle` admits that order: "completion binds the frozen admission". The patch drains pending scoped reports before each later attempt is admitted. Admitting at the earlier head and finishing at the publication would split `begin_scoped_outcome` and `finish_scoped_outcome` across the replay. That is a separate change.
- **CR-01 has no in-process unit test.** Its proof is the two decision-supplement cells. A carry needs a committed predecessor verification for `finding_identity_aliases`, which the e2e fixture builds.
- **The censuses are static.** A ref passed through a callable, a dictionary of paths or another module's function is not followed. `identity_spelling_census` reads `tools/*.py` only. The planted controls show the shapes they do see.
- The OP-02 timing reading (the full gate's timing log) was not taken, because it needs the whole-tree runner. The per-module seconds above are direct wall readings.
- The consumer repositories were not read.

## Open operator questions

1. **Routes.** `fix-CR-01.patch` fits the inline bound (R9). Its proof needs `fixture.patch`, so land it inline plus a fixture commit, or through P1 with the others? `fix-CR-02.patch` and `fix-CR-03.patch` do not fit; land them through the P1 route?
2. **Module DoD.** `_5` (205.5 s) and `_6` (186.1 s) exceed the 150 s hard DoD of G-403 (6). Should each be split into one cell per shard?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `_committed_scoped_outcomes` omission refusal | about 12 lines; now fires at a dirty boundary too | it is what keeps a committed scoped report from being silently dropped; CR-02 makes it reach reports of earlier heads | fixture defect 5; `test_a_committed_scoped_report_must_be_named_for_replay` |
| `merge_collections`' disjoint-writer rule | 1 refusal | a writer admitted twice would double-count its receipt; the fixture now passes the repair round's own collections | `tools/round_evidence.py` `merge_collections` docstring |
| `plan_implementation_invocation` taking physical paths | the census's one recorded exception | it renders the exact command a caller passes ("Rendered by the contract from physical paths") | `tools/round_close.py:7541` comment |
| The 58-site broad-field probe | rejected sweep | name collisions (`name`, `report`, `command`), not identities | R3 note |

## Additive recommendations found and dropped

- **Teaching `begin_scoped_outcome` to accept an earlier accepted head.** It would add a second admission rule to the contract. The replay-boundary fix needs none.
- **A layout-`new` variant of every in-process outcome fixture.** One fixture family (`ScopedOutcomeLayoutTests`) and the census cover the class.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `7a37393b0a8a66ad50359e716c26cedebbea6e57`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v150.md`
