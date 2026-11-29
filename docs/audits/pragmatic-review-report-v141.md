# Pragmatic Review — v141

## Review moment
- **Date:** 2026-11-29 10:14:43
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached `git clone --shared`)
- **Commit:** 34215605d028e0b73b201beda06667d6352790e0 — release: 16.12.45 — a repair round's final handover lists every wave's collection
- **Scope:** what "the ordinary explicit scope repair" (`references/measurement-corrections.md:94`) refers to, what the toolkit does with a dirty card whose remaining change lies in one product path outside its Scope (a file never in Scope, and a file a recorded move took out of a Scope directory), and the smallest central repair.
  - **Subject.** Reported by `szallas-cr-v5-cycle` on 16.12.45. The NOP v5 round-2 verification (`2a9ee164`) leaves IMPL-02 `partial`. Its remaining change lies in `app/lib/l10n/stay_text.dart`, which was never in IMPL-02's Scope, and in `app/lib/ui/core/ui/destination_screen.dart`, which moved out of the Scope directory `app/lib/screens/`. Neither the consumer nor the coordinator could find the route the phrase names.
  - **Toolkit text read:**
    - `references/measurement-corrections.md` (the projection paragraph ending at line 94), `references/review-lifecycle.md` (the four-sources paragraph of the integration boundary), `references/implementation-report-authorship.md` (`### Single-pass wave close`, `capture --unadmitted`), `references/runtime-execution.md` `## Admission refusal diagnosis`, `references/worker-execution-protocol.md` (`### When you're stuck`, the terminal receipt), `references/full-measurements.md` `**Boundary.**`, `impl-verify/SKILL.md` 2d and 3e, `start-impl/SKILL.md` `### Restore before admission`, `references/inline-repair.md`, `references/untrusted-content.md` and `pragmatic-review/SKILL.md`.
    - `tools/round_evidence.py`: `plan_ownership`, `outside_ownership`, `integration_boundary`, `card_scope_paths`, `ownership_diagnosis`, `plan_admission`, `declare`, `repair_guide_text`, `generate_round` (both ownership branches and `integration_adoption`), `_unadmitted_writer_act`, `merge_collections`, and the `collect`/`plan-admission` CLI. `tools/wave_driver.py`: the `integration-path` flags of `close`, `close-round` and `launch-verify`, and `collect_flags`. `tools/round_close.py`: `_changed_declared_scope`.
    - `CHANGELOG.md` 1384–1386 (D9-A), `docs/diagnostics/20260921-round12-toolkit-repair.md` and `docs/diagnostics/20260922-round14-toolkit-repair.md`.
  - **Predecessors read:** v23 (its CR-01 pointed the integration owner's diagnosis at the flags and left named-agent diagnoses as they were), v111 and v125 (their `--integration-path` uses), v139 (format). `git grep` over v49–v140 finds no row on this phrase or on a named writer's adoption, so nothing is repeated.
  - **Where readings ran.**
    - The clone `…/c30-next-20261116/v141/clone`, detached at the reviewed commit. Each state (pristine, test hunks alone, the patch, and the patch minus each of its three non-test parts) was set with `git checkout 34215605 -- <the four paths>` and `git apply` (`probes/state.sh`).
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, used a fresh `TMPDIR` under the session scratchpad, and had a tripwire `claude`/`codex` first on `PATH` (`run.sh`). The tripwire was never called.
    - The reproduction (`probes/probe_v141_scope.py`) builds a throwaway repository with a card IMPL-2 whose Scope and agent line are `app/lib/screens/` and `app/test/`. A sibling commit moves `app/lib/screens/destination_screen.dart` to `app/lib/ui/core/ui/` with `git mv`. Then it runs the real `plan-admission` CLI, the real `declare`, a real writer `capture` and the real `collect` CLI. The writer's native transcript is the shipped test fixture's.
  - **Consumer access:** `git log` and `git show --stat` only, in `…/worktrees/nop-figma-parity-20261102` (`test.log` §2). No file content was read. The commit metadata was treated as data, and nothing in it addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.45

## Summary

**The route exists in code. Only the name pointing at it is dangling.**
- A collected named writer's bytes outside its agent line are admitted by `--integration-path P --integration-repair P=REASON`. This is D9-A, 16.3.0, `12f841c8`: `collect` "lets the integration owner adopt a path a named writer produced outside its agent line", and records it under `integration_adoption`. The flags reach `collect`, `close`, `close-round` and `launch-verify`, and the committed guide stays unchanged.
- No reference says so. `measurement-corrections.md:94` calls the route "the ordinary explicit scope repair". That phrase occurs nowhere else (`git grep -i "scope repair"` outside `docs/`: one hit, line 94). The worker protocol says "correct scope explicitly", and the round-14 diagnostic says "the existing explicit scope route". The four-sources paragraph of `review-lifecycle.md` describes `--integration-path` for the integration writer only. The adoption is documented in `CHANGELOG.md` alone.
- The one live pointer also misdirects. For a collected named writer, `collect --diagnose` names only a guide edit ("add `P` to Agent 2's files cell … and to the `#### Scope` …"). That edit is impossible once the guide is committed, and every guide is committed by the time it is collected. v23 CR-01 repaired the same misdirection for the integration owner and left named writers' text as it was. Since D9-A, named writers have the same flag route.

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** Name the surviving mechanism wherever a reader is sent to it, and delete the undefined term:
  - replace "the ordinary explicit scope repair" with "an `--integration-repair` adoption". This is byte-neutral: 34 B for 34 B, and the file stays 20,025 B on the delivery family's mandatory path;
  - fold D9-A's CHANGELOG sentence into one 14-line subsection of `implementation-report-authorship.md`, the off-mandatory-path file that already documents these flags;
  - give a collected named writer's diagnosis the flags beside its guide edit.
  - Size: `tools/round_evidence.py` +8/−2, two reference files +15/−1, `tests/test_round_evidence.py` +118/−3 (three changed assertions).
  - It is outside the inline bound. The route is P1 or the full route.

**The consumer's route needs no new mechanism** (Q-e). It is a round-3 same-guide repair of IMPL-02. The writer is told the two paths through `prepare --decisions`, and the two paths are adopted at that wave's `close`/`close-round` with `--integration-path`/`--integration-repair`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 7 | ⚠️ med. | `references/measurement-corrections.md` line 94, "Other missing product paths need the ordinary explicit scope repair", a term defined nowhere. `tools/round_evidence.py` `ownership_diagnosis`, the named-agent `minimal_edit`, which names only a guide edit when `collect` calls it with a writer (`owner` set). The adoption the term should name is `generate_round`'s named-writer branch, which records `integration_adoption` (D9-A); its only prose is `CHANGELOG.md` 1384–1386. Test home: `tests/test_round_evidence.py` `RoundEvidenceTests` | **Paid by every dirty card whose remaining change lies outside its agent line.** The consumer and the coordinator both searched for the route and found none (brief). The synthetic at 16.12.45 (`test.log` §3): `plan-admission` exits 0 with `"refusals":[]`, and `declare` admits `['Agent 2']`, because both compare Scope with the agent line only. `collect` then refuses `writer 'worker:B' changed outside guide ownership: ['app/lib/l10n/stay_text.dart', 'app/lib/ui/core/ui/destination_screen.dart']`. Its diagnosis names, for each path, "add `…` to Agent 2's files cell in the execution plan and to the `#### Scope` of the card whose instruction requires it", an edit to an immutable guide. The same `collect` with both paths passed as `--integration-path`/`--integration-repair` exits 0 and records both under `integration_adoption`. Declaring only one still refuses the other, and the moved file is not matched by its old directory (P6). Without a name, the reachable fallbacks are a target-IV replan guide (one more guide and its own verification) or a stalled card | **Nothing a reader relies on.** The phrase has no reader: no code, test or reference resolves it (`git grep`, §1). The swap is byte-neutral, so `tests.test_skill_behaviour` (293) is unchanged (§6). The integration owner's diagnosis and the plan-time diagnosis (`plan_admission` passes `owner=None`) are byte-identical, so `test_an_integration_capture_carrying_an_ungranted_path_refuses_by_name` and `test_the_guide_time_dry_run_refuses_the_guide_before_a_writer_exists` pass unchanged. Three collect-time named-writer assertions gain the suffix. No refusal, boundary, flag, state or schema changes: `collect` still refuses exactly the same paths (§4 equals §3 apart from the diagnosis text) | **For the term:** `288cd96e` (2026-09-21, round-12 repair) wrote it beside the supplement's narrow projection. At that date the only declared-path route was the integration owner's `--integration-repair` (`db486cac`, 2026-09-09). The adoption of a named writer's path came later (`12f841c8`, 2026-10-15, D9-A). Nothing records a second route by that name. **For the guide-edit diagnosis:** `b9975c14` added it while guides were editable. v23 CR-01 (`be7f82fb`) moved the integration owner to the flags, and its row says "Named-agent diagnoses keep their text". No measured failure was recorded for keeping it, and that keep predates nothing: D9-A was already shipped. Searched: `git log -S` on the phrase, `integration_repair`, `integration_adoption` and the pinning test, `CLAUDE.md`, both round-12/14 diagnostics, and v23 | **Survivor: D9-A's adoption.** (1) Replace "the ordinary explicit scope repair" with "an `--integration-repair` adoption" (34 B for 34 B). (2) Add `### A product path outside the agent line` (14 lines) to `references/implementation-report-authorship.md`, which already documents these flags and is on no mandatory path. It folds in D9-A's one live sentence: ownership is an exact path or a `dir/` prefix of the current name, so a recorded move maps nothing; `plan-admission` and `declare` cannot see the path; the writer is told through `prepare --decisions`; adoption happens at `collect`/`close`/`close-round` and is recorded under `integration_adoption`; the report lists the path as a deviation; a change needing another card or layer takes a target-IV replan. (3) In `ownership_diagnosis`, append "; a committed guide instead: pass --integration-path P and --integration-repair P=<reason> to close or close-round" to a collected named writer's guide edit. No new refusal, flag, file, state or mandatory byte. `fix-CR-01.patch` numstat: `14 0` authorship, `1 1` measurement-corrections, `118 3` `tests/test_round_evidence.py`, `8 2` `tools/round_evidence.py`. **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file", and `tools/round_evidence.py` alone exceeds 3 lines (§8). The byte-neutral swap alone would fit, but it names the flag without defining the adoption. The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) under a G-64 admission, or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v141.md#CR-01` | whether a collected named writer's ownership diagnosis names the `--integration-path`/`--integration-repair` adoption for a path its Scope never named and for a path a sibling's rename moved out of a Scope directory (plan admission still refusing neither, and an undeclared moved path still refused), and whether `measurement-corrections.md`'s other-missing-paths sentence names a flag `collect` parses, with its defining heading present | From the repository root run `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_a_dirty_card_s_path_outside_its_agent_line_is_adopted_not_scoped tests.test_round_evidence.RoundEvidenceTests.test_the_supplement_names_the_route_for_other_missing_paths`. It is unittest's own result line over `assertEqual` on tuples; proxy: the second test locates the sentence by the substring `Other missing product paths need` up to the next `;` and reads its backticked `--flag` tokens by regular expression, and finds the heading as one exact line; negative control: the same command with the test hunks applied to `34215605`'s unpatched text (state `tests`) → `FAILED (failures=2)`, the second test reading `([], [], [])` | `FAILED (errors=2)` at `34215605`, where both tests are absent (F0). With the test hunks alone it is `FAILED (failures=2)` (F2). With `fix-CR-01.patch` it is `OK` (F1). Each part is load-bearing (F3): without the `ownership_diagnosis` change, the first test and the three changed assertions fail; without the swap or without the subsection, the second test fails (§5) |

## Questions answered

1. **(a) What the phrase means.** There is one executable route, and the phrase names it without defining it. As text, the reference is dangling.

   | Candidate | Code and text it relies on | Reaches this case? |
   |---|---|---|
   | **`--integration-path`/`--integration-repair`** | **Code:** `generate_round`'s named-writer branch (`tools/round_evidence.py`, the comment "A named writer's boundary is never widened … The integration owner may instead adopt a path the writer produced outside its agent line, only one it declared with a nonempty repair reason"). It records `integration_adoption` with writer, agent, path and reason. The flags are on `collect` (5738/5750), `launch-verify` (`tools/wave_driver.py` 8629/8632) and `_add_close_options`, shared by `close` and `close-round` (8733/8736), forwarded by `collect_flags`. Pinned by `test_an_integration_repair_adopts_a_named_writer_s_path_and_names_it`. **Text:** `CHANGELOG.md` 1384–1386 (D9-A). `review-lifecycle.md`'s source 4 names `--integration-path` for the integration writer's own boundary. `implementation-report-authorship.md` lists the flags under single-pass close. `full-measurements.md:355` uses them for a boundary file. None of them says a named writer's path is adopted | **Yes** (§3 P5). It works on the committed guide, spends no extra round, and keeps the writer's provenance |
   | A replan guide whose card's Scope includes the file | The direct target-IV replan in `CLAUDE.md` and `references/review-cycle-phase-contract.py` (`HistoricalTargetIVProvenance`, finite typed provenance: one IV, one active original card, that card's sole OP source). The round-12 diagnostic's "obtain a reviewable scope correction", and the 288cd96e worker text's "use an explicit successor or admitted supplement" | Legal, but it is a new guide with its own plan admission, implementation and verification. The OP survives only through the finite provenance form. It fits "another card or layer", not a one-file remainder of a dirty card |
   | A same-guide supplement | `measurement-corrections.md` itself: "only the exact probe file at the start of the IV's Location is added … No directory, product path, sibling card or architecture change is admitted", "this narrow supplement grants none of them" | **No**, by its own text |
   | A move-mapping rule | None. `git grep -i "move map\|layout move\|rename map" -- tools references` exits 1. `outside_ownership` admits an exact path or a `dir/` prefix of the current name | **No** (P6). A moved file is simply another out-of-ownership path, handled by row 1 |
   | (found) `capture --unadmitted` with an operator act's `Adopted paths` | `implementation-report-authorship.md:235` ("a last resort under a committed, approved operator act"), `_unadmitted_writer_act`, `UNADMITTED_WRITER_SCOPE` | Only for an unadmitted launch. An ordinary admitted repair writer does not take it |

   - **Is it dangling?** Yes, as a name. It has no definition, and its two siblings ("correct scope explicitly", "the existing explicit scope route") do not define it either. The thing it most plausibly meant when written (`288cd96e`, 2026-09-21) was the integration owner's declared repair (`db486cac`). For a named writer that route became adoption on 2026-10-15.
2. **(b) Reproduction** (`test.log` §3 at `34215605`, §4 with the patch).

   | Step | 16.12.45 | With the patch |
   |---|---|---|
   | P0 sibling move | `R100 app/lib/screens/destination_screen.dart → app/lib/ui/core/ui/destination_screen.dart` | same |
   | P1 `plan-admission --cards IMPL-2` | exit 0, `"refusals":[]` | same |
   | P2 `declare … ["IMPL-2"]` | admits `['Agent 2']` | same |
   | P3 `collect --diagnose`, nothing declared | exit 1, `changed outside guide ownership: ['app/lib/l10n/stay_text.dart', 'app/lib/ui/core/ui/destination_screen.dart']`. The diagnosis says only "add `…` to Agent 2's files cell in the execution plan and to the `#### Scope` of the card whose instruction requires it" | same refusal. The diagnosis appends "; a committed guide instead: pass --integration-path … and --integration-repair …=<reason> to close or close-round" |
   | P4 `collect`, `stay_text.dart` declared only | exit 1, `… ['app/lib/ui/core/ui/destination_screen.dart']` | same |
   | P5 `collect`, both declared with reasons | exit 0. `integration_adoption` lists both, with writer `worker:B` and agent `Agent 2`. The receipt has both paths, and its cards are `['IMPL-2']` | same |
   | P6 `outside_ownership(['app/lib/screens/'], [moved])` | `['app/lib/ui/core/ui/destination_screen.dart']`: a recorded rename counts as outside | same |
   | P7 `round_close._changed_declared_scope(IMPL-2, base..head)` | `[]`: the card re-measurement rule reads Scope only | same |

   - **The verifier's scope check.** No executable check of the verifier compares the diff with Scope. `merge_collections` re-checks no ownership. `impl-verify` 2d asks in prose whether changes "land in the correct directories/modules (per "Scope of changes" in the card)", and 3e reads the report's Files changed. An adopted path therefore reaches the verifier as a recorded deviation, carried by the collection's `integration_adoption`.
   - **A layout-moved file is not in scope** (P4, P6). This matches the rule that a named writer's boundary is never widened.
3. **(c) The smallest central repair, priced.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. Each such dirty card costs a search that failed twice here. The refusal's diagnosis names an immutable-guide edit. The fallback is a replan guide or a stalled card | keeps an undefined term on the delivery family's mandatory path | refused |
   | T0: the byte-neutral swap alone | `1 1` in one file; fits the inline bound (§8) | it names the flag, but adoption of a *named* writer stays defined only in `CHANGELOG.md` | subsumed by CR-01 |
   | **CR-01: swap + a 14-line subsection off the mandatory path + the collected named writer's diagnosis suffix** | `+8 −2` code, `+15 −1` text, `+118 −3` tests. 0 B on any mandatory path | every refusal and admission unchanged (§3 = §4 apart from diagnosis text); the plan-time and integration-owner diagnoses are byte-identical | proposed |
   | T-owner: write the subsection into `review-lifecycle.md`'s four-sources paragraph instead | about +900 B on four families' mandatory paths, plus the two-pass context re-record `CLAUDE.md` requires for a gated mandatory-path change (separate commits) | puts it in the boundary's owner, but the paragraph is about the integration writer's boundary, which adoption does not widen | rejected for cost |
   | X: a new executable scope-repair route (a `--scope-repair` on `plan-admission`/`declare`, or a product-path supplement table) | about +60–100 lines, a schema and its readers | a second ownership source beside D9-A for the same job | refused (area 6; additive) |
   | M: move mapping (admit a renamed path under its old Scope prefix) | about +30 lines plus a rename reader | silently widens a named writer's boundary, against `generate_round`'s recorded rule and D9-A's "an owner label grants nothing" | refused |
   | R: always a target-IV replan | one guide, its plan admission, implementation and verification per occurrence | correct when another card or layer is needed; overpriced for a one-file remainder | kept as the stated exception inside CR-01's subsection |

   - **Why also the diagnosis.** It is what an operator reads at the moment of need. Today it names an edit the immutability guard forbids. The suffix keeps the guide-edit half, which is the right repair while the guide is editable, and names the flags beside it. This is v23 CR-01's own repair, extended to the writer class D9-A gave the same route.
4. **(d) Pinning tests** (`fix-CR-01.patch`, synthetic only).
   - **Added:**
     - `tests.test_round_evidence.RoundEvidenceTests.test_a_dirty_card_s_path_outside_its_agent_line_is_adopted_not_scoped`. One `assertEqual` over four readings: plan admission refuses nothing; with nothing declared, `collect` refuses both paths and each diagnosis names the adoption; declaring only the never-scoped file still refuses the `git mv`-moved one; declaring both yields `integration_adoption` for both.
     - `tests.test_round_evidence.RoundEvidenceTests.test_the_supplement_names_the_route_for_other_missing_paths`. The sentence's backticked flags equal `['--integration-repair']`, each one appears in `collect --help`, and the heading `### A product path outside the agent line` exists exactly once.
   - **Changed (suffix appended to the asserted `minimal_edit`):** `test_a_named_agent_keeps_the_guide_edit_diagnosis`, `test_an_ownership_refusal_carries_the_repair_that_would_admit_the_bytes` and `test_a_path_no_card_names_still_gets_an_edit_naming_the_agent_line`.
5. **(e) The consumer's route for IMPL-02's round-3 repair.**
   - **Git metadata (§2) and the brief disagree about the move.** The rename `app/lib/{screens => ui/core/ui}/destination_screen.dart` is `ef474076`, "wave 10 writer Agent 11 … step 3, ui/core [IMPL-11]". It is a sibling card's writer in round 1, not an operator commit. `da4b4a79` (D-36) changes one line of the decisions register and is titled "the evidence-only declaration round 2 needs". Its content was not read, so whether D-36 also records the move is unknown. The route is the same either way.
   - **Steps.**
     1. Optional but recommended: register one decision row (`D-37`, say) in `docs/cycle-state/review-cycle-delivery-20261128-1400-decisions-20261128-1400.md` naming both paths and why. The code needs only a nonempty reason, and the row gives that reason its provenance.
     2. Restore and preflight as round 2 did: `round_close.py resume` with the exact `2a9ee164` verification head and the ledger, then `repair-preflight`.
     3. `plan-admission` and `declare` for IMPL-02's wave need nothing new. They pass (P1, P2).
     4. In `wave_driver.py prepare`, pass `--decisions` with `{"IMPL-02": ["D-37: the remaining change also deletes stayHeaderSummaryText in app/lib/l10n/stay_text.dart and builds _buildList only on a suggestion error in app/lib/ui/core/ui/destination_screen.dart; both are outside the agent line and are adopted at collection"]}`.
     5. At that wave's `close` (or `close-round`), add `--integration-path app/lib/l10n/stay_text.dart --integration-repair "app/lib/l10n/stay_text.dart=D-37: IMPL-02 What to do 1; never in Scope" --integration-path app/lib/ui/core/ui/destination_screen.dart --integration-repair "app/lib/ui/core/ui/destination_screen.dart=D-37: IMPL-02 What to do 1; moved out of app/lib/screens/ by IMPL-11 (ef474076)"`. The wave's `collect.json` then carries both under `integration_adoption`, and `launch-verify` takes that collection as usual.
     6. List both adopted paths as deviations in the round-3 implementation report.
   - **Unverified precondition.** If an agent line of the *same* round-3 collection also owns either path (for example IMPL-11's, if it is re-dispatched), the claims check refuses two planned agents claiming one output. The guide was not read, so this was not checked.

## Readings

- **Static:** `test.log` §1. **Consumer metadata:** §2 (data). **P0/P1:** §3–§4.
- **F0/F2/F1/F3:** §5. **The effect's Read how:** §5b. See `## Expected effects`.
- **Targeted tests** (§6, on the patch; one process and a fresh `TMPDIR` per selection), all OK:
  - `tests.test_round_evidence` 233 (66 s), `tests.test_measurement_corrections` 21, `tests.test_full_measurements_contract` 17, `tests.test_skill_behaviour` 293;
  - `tests.test_runtime_execution_contract` `RuntimeExecutionContractTests` + `ReportReadingsInstructionTests` 109 (skipped=1, identical at pristine), `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10 and `tests.test_version_consistency` 32.
- **Lint** (§7, on the patch): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound:** §8. **Patch application:** §9. **Staged gate:** §10. **Tripwire:** §11.

## What was not done

- **Nothing ran against the consumer.** Access was `git log` and `git show --stat` only. IMPL-02's card, the round-2 verification and D-36 were not read.
- **No repair-context `collect` ran.** `collect --verification … --cards` first runs `repair_dispatch_context`, which needs a committed guide, verification head and ledger. The synthetic exercised `generate_round` and the CLI without them. The adoption is computed after that context check and does not depend on it, but no end-to-end repair collection was measured.
- **No real `close`, `close-round`, `launch-verify` or protected verifier ran.** No `claude` or `codex` process was started.
- **The writer's native transcript is the shipped fixture's.**
- **The whole-tree runner** was not run, as the brief requires.

## Open operator questions

1. **Should CR-01 ship through P1 under a G-64 admission, or through the full route?** It is outside the inline bound. The byte-neutral swap alone would fit, but it defines nothing.
2. **Should an adopted path join its card's re-measurement scope?** `_changed_declared_scope` reads `#### Scope` only (P7). Once IMPL-02 is verified, a later edit to an adopted file will not make a verifier re-measure it. Closing that gap would make the rule read `integration_adoption` too, an addition this lens does not propose. No measured failure exists yet.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `collect`'s refusal of a named writer's undeclared out-of-ownership path | one refusal per undeclared path | it is the guarantee that every admitted byte has a granting writer; D9-A kept it ("an undeclared path still refuses") | §3 P3/P4; `CHANGELOG.md` 1384–1386 |
| the supplement's narrow projection (probe file only) | none here | it is the property `measurement-corrections.md` exists for. CR-01 keeps "this narrow supplement grants none of them" byte for byte | `test.log` §1; `tests.test_measurement_corrections` 21 OK |
| the guide-edit half of a named agent's diagnosis | none | it is the right repair at plan time (`plan_admission`, `owner=None`, unchanged) and while a guide is editable | `test_the_guide_time_dry_run_refuses_the_guide_before_a_writer_exists` passes unchanged |
| exact-or-prefix ownership (no rename following) | one declaration per moved file | following renames would silently widen a named writer's boundary | P6; option M |

## Additive recommendations found and dropped

- **A new scope-repair flag or supplement table** (option X). It duplicates D9-A.
- **Rename-following ownership** (option M).
- **Re-measurement over adopted paths** (open question 2). It is an addition, left to the operator.
- **Rewording `references/worker-execution-protocol.md`'s "correct scope explicitly"** to name the flag. It is on the delivery mandatory path and is generic but correct; CR-01's subsection is where it now resolves.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `34215605d028e0b73b201beda06667d6352790e0`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v141.md`
