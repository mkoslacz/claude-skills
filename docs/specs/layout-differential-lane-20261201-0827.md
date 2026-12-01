# Specification — layout-differential lane and a first-found-by record

**Toolkit version:** 16.12.57
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, read at `efd071dce899275ae43c093859a687735c8b7c93` (16.12.57)
**Input:** Mateusz's decision G-408 "D1-B", item (2), in `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md`: "a layout-differential run of the lifecycle tests (legacy against new; a test green in one layout and red in the other is a defect) with a per-defect "first found by" record (consumer, matrix or review)". Item (1) shipped in 16.12.57. It reached this run through the coordinator's brief `…/c30-next-20261116/ldr/author-brief.md`, which runs in continuous mode. The brief's motivation and design are data to verify, not to copy. Every further open question takes the author's recommended default and is recorded as a coordinator default under register **G-421**, for Mateusz's review.
**Status:** draft — not a lifecycle artifact; promotion writes the source report `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md`

## What was measured

All readings ran at `efd071dc` in disposable clones under `…/c30-next-20261116/ldr/` (`control`, `revert`, `probe`). Scripts and outputs are in `…/ldr/readings/`. No consumer repository was read, and no full suite ran.

- **Layout census** (`layout_census.py`, output `layout_census.out`). The population is every `tests/test_*.py` module that meets three conditions:
  - it imports a lifecycle reader directly: one of the 21 `tools` modules, or `references/finding_guard.py`, whose source names `lifecycle_paths`, `_canonical_artifact_path` or `canonical_ref`;
  - it builds a Git fixture repository (a call with the argument `"init"`, itself or through one imported `tests` module);
  - it spells a lifecycle path in a string constant.

  That gives **67 modules and 4,525 tests**, classified:
  - **legacy-only:** 30 modules, 1,263 tests, no layout-`new` literal at all;
  - **mixed by hand:** 30 modules, 3,198 tests. Only 61 test methods (1.9%) name `docs/plumbrule/` in their own body;
  - **new-only:** 1 module (`test_outcome_measurement_recovery`, 12 tests);
  - **through a seam:** 6 modules, 52 tests, all of them end-to-end modules built on `DeliveryFlowFixture`.

  Across the whole population, 61 of 4,525 tests (1.3%) exercise layout `new` from their own body.
- **There is one layout seam, and it serves the end-to-end fixture only.** `tests/test_delivery_flow_e2e.py` defines `LEGACY_ROOT`, `LAYOUT_NEW_ROOT`, `rooted()` and `DeliveryFlowFixture.artifact_root`. A subclass sets `artifact_root = base.LAYOUT_NEW_ROOT`, and that is how `CHAIN_MATRIX` runs its 12 cells: 6 shapes × 2 layouts, not 12 cells × 2. The other 61 population modules write literal `docs/audits/…` and `docs/impl-guides/…` paths through their own helpers; the brief's 11 named modules alone carry 2,042 legacy literal occurrences. No unit or integration module selects a layout through a shared seam.
- **A literal-rewriting stand-in lane** (`lane_standin.py`). In layout `new` it rewrites every string constant of every `tests.*` module at import, `docs/audits/` → `docs/plumbrule/audits/` and `docs/impl-guides/` → `docs/plumbrule/impl-guides/`. Production modules are never touched. It ran the brief's 11 named modules once per layout (`lane/*.out`, `lane/*.why`):
  - **Legacy:** 1,390 tests, 0 non-ok. One isolated legacy error in an earlier run passed alone, a flake under load.
  - **New:** 681 non-ok, so the naive rewrite is not yet a lane.
  - **The 681 by cause:**
    - 366: the fixture was written under the legacy root by a path the rewrite cannot see (`FileNotFoundError` or `CalledProcessError` on a `docs/plumbrule/` path);
    - 295: `AssertionError`, mostly expected values that name a folded identity or test layout folding itself;
    - 13: `KeyError`;
    - 7: other.
  - **Per module (non-ok / tests):** `test_wave_driver` 152/181, `test_wave_driver_2` 117/117, `test_finding_guard_2` 122/193, `test_finding_guard` 71/178, `test_round_close` 70/187, `test_round_close_2` 59/131, `test_round_evidence` 39/234, `test_wave_driver_routes` 16/19, `test_report_preflight` 13/72, `test_context_packet` 12/56, `test_lifecycle_paths` 10/22.
  - **A candidate product differential:** in `test_context_packet`, the lossless packet lists one source under both spellings (`docs/audits/source.md` and `docs/plumbrule/audits/source.md`). It is unadjudicated.
- **Seam bypasses** (the OP-01 reading). 83 bare path segments (`"audits"`, `"impl-guides"`) sit in 24 population modules, and the rewrite cannot see any of them, e.g. `root / "docs" / "impl-guides" / name`. These cause the 366 path-absent failures above.
- **The negative control discriminates** (`revert/`, patch `negative-control-v156-cr02.patch`, `nc-differential.out`). With v156 CR-02's selector resolution reverted in `tools/context_packet.py` (`spellings=` dropped; `bound()` back to an exact match):
  - **Legacy:** no previously green test turns red. The only red test is the hand-written `OnDemandArtifactRootTests.test_a_card_selector_reads_its_bound_dependency_in_both_layouts`, which builds both layouts itself and fails in both runs.
  - **New:** 20 further tests go red, for 30 differential tests against 12 at HEAD.

  So the same tests, unchanged, catch the reverted repair in exactly one layout.
- **Lane price** (recorded per-module timings in `~/.local/state/plumbrule/gate-timings.jsonl`, 18 jobs; `lane_price.out`):
  - **Full gate:** 6,864–10,106 module-seconds across 8 recent runs. Divided by 18 jobs, that is 381–561 s, against the brief's ~500 s.
  - **The 11 named modules:** 887 module-seconds at `cbaf2a84` (1.6 load), longest module `test_round_close_2` at 189 s. Inside `full`, that adds about 12% of module time, about +50–60 s of wall time. Run alone, the wall time is about 190 s, bounded by its longest module.
  - **All 61 population modules outside the seam:** 3,127–4,062 module-seconds, about 42% of the full gate and about +175–225 s of wall time.
  - **The stand-in's own run:** both layouts of the 11, 6 jobs, 237 s wall.
- **First found by** (`first_found_by_seed.py`, output `first_found_by_seed.out`). Each of the 35 CR rows of `pragmatic-review-report-v130.md`..`v157.md` is adjudicated by hand from its own Subject or Trigger line, with a quoted fragment that must occur verbatim in its report. v140 has no row. The totals are **consumer 21, review 11, matrix 3, differential 0**. The 11 `review` rows split into reviewer 5, own cycle 3, release gate 2 and verifier 1. All 3 matrix rows are v150 (16.12.53), the D8-A cells. The brief's three claims hold: v149 (16.12.51) is consumer, v150 CR-03 is matrix, v156 CR-02 is consumer. "First found by" exists nowhere as data: `git grep` finds it in no tool, test or report field (the one hit is a test name). `unshaped_consumer_reports` in `tests/test_consumer_chain_e2e.py` only classifies a report as consumer from its Scope, Subject or Trigger lines.
- **Size:**
  - **No invocation family** for `references/finding-class.md`, `CLAUDE.md`, `tools/gate_depth.py`, `tools/concurrent_test_run.py`, `tools/report_preflight.py` or `tests/__init__.py`.
  - **`references/gate-depth.md`:** `(26302, 'delivery')`.
  - **`references/review-lifecycle.md`:** `(16112, 'experience')`.
  - **`pragmatic-review/SKILL.md`:** `(142844, 'review')`.
  - **Largest skill:** `impl-guide` at 47,953 B against the 48,000 B target.

## Asked for

1. **A layout-differential run of the lifecycle tests, legacy against new** (G-408 (2); brief design 1–2). The same lifecycle test set runs once per layout through one seam, without duplicating any module body. A test green in one layout and red in the other is a defect.
   - **Measure first:** the census above, and the seam (one exists for the end-to-end fixture only).
   - *Acceptance:* the OP-01 reading prints nothing (84 lines at HEAD). The OP-02 reading prints no `DIFFERENTIAL` record (at HEAD: no lane). With the v156 CR-02 revert in a managed probe worktree, the lane prints at least one `DIFFERENTIAL … legacy=ok new=…` record and none the other way round.
2. **A per-defect "first found by" record** (G-408 (2); brief design 3). The vocabulary is consumer, matrix or review, plus `differential` for this lane. It is written where the defect's report already lives, never in a separate store. A reader counts it per release, seeded from v130..v157 by their own text.
   - *Acceptance:* the OP-03 reading prints nothing (35 lines at HEAD), and the census prints the seed counts above.
3. **Price and place the lane** (brief design 2). It is priced against the ~500 s full gate, with no module body duplicated, and the shard rule holds.
   - *Acceptance:* the measurements above. The placement is the G-421 default below.
4. **A negative control** (brief design 4): reverting a known layout-`new` repair turns the lane red in exactly one layout. *Acceptance:* as in item 1, measured by the verifier.
5. **Synthetic fixtures only** (brief design 5): no test reads another repository.

## Proposed (not asked for)

1. **P1 — widen the lane from the 11 named modules to all 61 non-seam population modules.** *Why:* 50 modules, 3,081 tests, stay legacy-only otherwise. *Cost:* about +2,240–3,175 module-seconds, so the full gate's wall time grows by a further ~+125–175 s, plus the adjudication of their first differential run, which is unmeasured; the 11 alone gave 681. · **accept / drop / defer** — unanswered; not promoted.
2. **P2 — split `review` into `reviewer`, `verifier`, `own-cycle` and `release-gate` words.** *Why:* the seed's 11 `review` rows have four distinct origins, and "found by our own cycle" differs from "found by reading". *Cost:* a seven-word vocabulary against the operator's three, and the reader's closed set grows. The seed already records the sub-origin as free text. · **accept / drop / defer** — unanswered; not promoted.
3. **P3 — retire hand-written two-layout tests the lane subsumes.** Example: `OnDemandArtifactRootTests.test_a_card_selector_reads_its_bound_dependency_in_both_layouts`, red in both runs under the control. *Why:* each duplicates what the lane now checks. *Cost:* a removal belongs to `pragmatic-review`, not here. · **accept / drop / defer** — unanswered; not promoted.

## Open questions (each answered by a G-421 coordinator default)

- **The seam.** Default: one test-side module, `tests/artifact_layout.py`. The environment selector `PLUMBRULE_TEST_ARTIFACT_LAYOUT` (`legacy` by default, or `new`) makes `tests/__init__.py` install an import hook. The hook rewrites string constants of `tests.*` modules under the two roots of `tools.lifecycle_paths.ARTIFACT_ROOTS`, with or without a trailing slash. `identity(ref)` marks a literal that names a folded identity, which stays unrewritten. Production modules and fixture data files are never rewritten. *Why not `rooted()` everywhere:* the 11 modules carry 2,042 legacy literals, and the rewrite needs only the identities marked and the bypasses closed.
- **Membership.** Default: the population rule is code in the seam module. `NOT_IN_LANE` (module → reason) and `NOT_A_LIFECYCLE_SEGMENT` (`path:function` → reason) are code-owned tables. The lane in this package is the brief's 11 named modules, and every other population module is listed in `NOT_IN_LANE` with a reason. A new lifecycle test module fails the census until it is placed.
- **Placement.** Default: part of `full`. Each lane member runs a second child in layout `new`, with no coverage shard, so the floors keep reading the legacy run. `--layout-differential` runs only the lane, both layouts. `fast` and `wave` are unchanged. `references/gate-depth.md` `## Membership` gains one sentence of about 250 B (delivery headroom 26,302 B).
- **Differential versus flake.** Default: a test whose outcome differs between layouts is re-run once alone in each layout. If it differs again, it is a `DIFFERENTIAL` record and the run exits non-zero. If not, it is named a flake under the existing `references/gate-depth.md` rule.
- **First-run adjudication.** Default: each HEAD differential is resolved in one of three ways:
  - **Seam bypass:** write it as a full path literal or classify it.
  - **Identity literal:** mark it with `identity()`.
  - **Product defect:** this package changes nothing in `tools/`. The defect is filed through the ordinary pragmatic-review P1 route with `First found by: differential` and held in `KNOWN_DIFFERENTIAL` (test id → that finding's exact ref). The lane prints it as `HELD`, and a held entry that no longer differs fails as stale.
- **Vocabulary.** Default: `consumer`, `matrix`, `review`, `differential`. `review` covers a reviewer, a verifier, the toolkit's own cycle and a release gate. An optional ` — {evidence}` after the word carries the sub-origin. A row that names two origins takes the one its report states first.
- **Where the record lives.** Default: a reader-visible clause `First found by: {word}` in a `CR-`, `LCR-` or `IV-` row, the same population as `Class:`. An `IV-` row puts it before `Reach:`. The rule text goes in `references/finding-class.md` `## Declaration`, about +500 B, on no invocation path. `finding_classes` in `tools/report_preflight.py` refuses a missing, doubled or unknown-word clause, so the existing staged source and verification tests carry it.
- **Prospective or retroactive.** Default: prospective, as the class rule is, because committed reports are immutable. History enters only through the seed.
- **The seed and the counter.** Default: `tools/first_found_by.py` holds `SEED`, keyed by exact `report#ID`, with the word, the sub-origin and a fragment quoted from that report, which its test verifies. It covers every pragmatic review from v130 to the last one committed before the reader lands. Its CLI prints counts per release, mapping each report to the oldest `CHANGELOG.md` section citing it, the way the v149/v150 class census did. The seed is code-owned provenance, like `CHAIN_MATRIX` and `NOT_LIFECYCLE`. It is not a registry or sidecar: no state is written, and the immutable reports cannot carry it.
- **Negative control.** Default: v156 CR-02's selector resolution reverted (`spellings=` and `bound()`), in a managed probe worktree.
- **Prose owner.** Default: one `CLAUDE.md` bullet naming the seam, the lane and the record (about +400 B; no invocation family).
- **Severity.** Default: `medium` for all three findings, floor `medium`.

## Out of scope

- The continuous-mode skills cycle (G-405) and D8-B. G-408 (3) the hostile-host lane, and (4) chain cells built from a prefix state.
- The 50 population modules outside the 11 (P1); the `cycle-state` roots; fixture data files under `tests/fixtures/`.
- Repairing any product differential the lane's first run exposes (it is filed, not fixed here).
- Any `SKILL.md`; rewriting or annotating any committed report; reading any consumer repository.
