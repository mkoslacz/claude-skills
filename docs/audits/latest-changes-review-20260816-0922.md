# Latest Changes Review — autonomous Review Cycle and runtime profiles

**Toolkit version:** 8.1.1

**Scope:** current unstaged working-tree changes against `57125581c47b5ec790fa95d218dc0a257503e7f3` (`release: ship v8.1.1`)

**Diff size:** 22 files changed, +1,957/-321 lines

**Areas reviewed:** 1, 4, 7, 9, 10, 16–24

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| LCR-01 | ❌ crit. | `references/review-cycle-phase-contract.py:2204` | `accept_full_reaudit()` checks the supplied iteration and then commits the caller's `snapshot`, but it never proves that `snapshot.left` and `snapshot.entered` are the deltas from the machine's actual prior `pointers.global_open_set`. A caller can derive an otherwise valid-looking snapshot from a forged `previous_open`, hide or retain out-of-scope refs as legacy, and bypass the scope gate. A live probe with stored `O(n-1)=∅`, forged `previous_open={outside OP}`, and current `{fresh CR, outside OP}` was accepted into `implement`; the outside OP remained globally open but was absent from `entered`. | Before any mutation or gate, validate `snapshot.left == stored_open - snapshot.open_set` and `snapshot.entered == snapshot.open_set - stored_open`. Centralize the invariant for `record_iteration()` and `accept_full_reaudit()`, preserve atomicity on rejection, and add adversarial forged-previous tests. |
| LCR-02 | ❌ crit. | `references/review-cycle-phase-contract.py:2331` | Same-subject recurrence completeness is caller-optional. The method rigorously validates each supplied `PriorOpenRecurrenceLink`, but it cannot detect a required link that the caller omits. With an honestly derived snapshot, one still-open v8 CR, a fresh same-subject v9 CR whose accounting reports `prior_cycle_count=1`, empty links, and fresh-only card sources, the oracle accepted `implement`; the chain could then reach `success` while the prior CR remained globally open and outside the target set. | Make the required prior recurrence set authoritative and exhaustive: derive or receive a typed same-subject classification for every open prior ref, require exact link coverage, and require linked sources on the new guide. Reject omissions before mutation and add an end-to-end omission test that cannot reach success with a prior recurrence still open. |
| LCR-03 | ❌ crit. | `references/runtime-execution.md:138` | `promoted` is declared runtime-neutral for every `standard` card, but the Claude row exposes unordered alternatives (`Sonnet 5 xhigh` or `Opus 5 medium`) and no Claude default → promoted → retry ladder. The prose later says Opus medium is a latency alternative, not a failure promotion, while generic failure handling sends both an unresolved default and promoted card to `high`. The adapter therefore has no deterministic Claude meaning for the new flag. | Either scope `promoted` explicitly to Codex, or define and test a complete Claude default → promoted → sole-retry ladder. Keep Claude economy/standard behavior unchanged unless the table explicitly says otherwise. |
| LCR-04 | ❌ crit. | `impl-guide/SKILL.md:267` | The guide does not serialize its global start profile. Resume says to read the guide's severity and start profile, and the Goal doc says its profile is copied from the first guide, but guide metadata lists only Source/Generated/Severity/Goal doc. The optional card field records only promoted `standard` cards, so a promoted guide containing only `high`/`economy` cards is indistinguishable from default and later replans cannot preserve the requested profile. | Add mandatory guide-level `**Start profile:** default | promoted`, validate it against the Goal doc, and test promoted guides with zero standard cards plus resume/replan preservation. |
| LCR-05 | ⚠️ med. | `impl-guide/SKILL.md:63` | Pause/resume after an in-loop IV/EFF/full replan can lose the stable Goal package. In-loop guides intentionally omit `--goal`, ordinary guides omit `**Goal doc:**`, and the immutable parent cycle plan predates the future guide. The resolver accepts only current-guide metadata or one parent plan naming both current guide and goal doc, so a second-generation verification report can have no legal resolution path even though an uninterrupted loop works. Existing August artifacts exhibit exactly this shape. | Carry stable Goal-doc, first-guide, and parent-cycle identity on every in-loop guide and its reports without regenerating BCs or a second Goal package. Add dirty, IV, EFF, and full second-generation resume tests. |
| LCR-06 | ⚠️ med. | `review-cycle/SKILL.md:84` | The persisted `full` procedure says target closing re-audit findings enter through `/impl-guide {fresh report}`. The later cycle-plan row correctly uses `/impl-guide {fresh report} {floor}{PROFILE}`. Both are described as executable, so following the earlier route silently resets the severity floor and a requested promoted start. | Make every full re-audit invocation carry the resolved floor and profile suffix, and test every normative invocation rather than only the table row. |
| LCR-07 | ⚠️ med. | `tests/contract_support.py:102` | The shared model-name matcher deliberately omits `sol` because it uses substring matching and would otherwise match `resolve`. The current change makes Sol the only Codex `high` model. A card can therefore leak the vendor name `Sol` through the neutrality sweep, while a valid implementation report saying a tier resolved to Sol is classified as naming no model. | Replace the substring tuple with one shared token/word-boundary matcher that includes Sol. Test both directions: reject Sol in planner/card text and accept Sol as a named model in execution evidence without matching `resolve`. |
| LCR-08 | ⚠️ med. | `tests/test_review_cycle_phase_contract.py:4569` | The only next-version rejection test passes the exact current v8 report, so the production condition short-circuits on report equality. Removing the separate `version == current + 1` guard would leave the suite green and admit v8 → v10. | Add a fresh-path v8 → v10 test that expects the next-immutable-version `EvidenceViolation` and proves all state remains unchanged. |
| LCR-09 | ⚠️ med. | `references/review-cycle-phase-contract.py:2264` | New full-re-audit `RECURRENCE` and `STALL` terminal branches are not executed by full-re-audit tests, and most negative recurrence-link guards (wrong/non-open prior, subject mismatch, duplicate link, unlinked prior source) have no direct coverage. Generic `record_iteration()` coverage does not prove this separate mutation/gate path. | Add full-re-audit gate tests that assert the exact blocked reason and committed triggering snapshot, plus a fresh-machine table for every invalid link case with atomic corrected retry. |
| LCR-10 | 💡 low | `tests/test_skill_behaviour.py:438` | Routing metrics classify any non-ASCII character as Polish. Two English briefs containing typographic punctuation count as Polish, so the recorded 18 is self-consistent with the test but the corpus contains 16 Polish briefs. English punctuation can also satisfy the per-family Polish coverage check. | Add explicit `language: pl | en` fixture metadata and derive both the count and family coverage from it; include an English em-dash negative case. |
| LCR-11 | 💡 low | `tests/fixtures/skill-behaviour/context-budget.json:5` | The live maximum is correct at 94,758 B, but both remeasurement explanations say delivery grew by 344 B. The baseline was 93,709 B, so the actual mandatory-path delta is 1,049 B: `runtime-execution.md` +983 B and `impl-verify/SKILL.md` +66 B. The test checks the final total, not the provenance arithmetic. | Correct both explanations to +1,049 B with the exact split, and make remeasurement evidence structured or otherwise assert its delta against the previous recorded maximum. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-01` | full re-audit rejects a snapshot whose delta is not derived from stored `O(n-1)` | add and run `test_full_reaudit_rejects_snapshot_whose_delta_does_not_match_stored_open_set` | Test absent; direct probe returned `phase=implement` and retained an outside OP outside `entered` |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-02` | every same-subject open prior CR is exhaustively linked and planned | add and run `test_full_reaudit_rejects_omitted_same_subject_prior_open_recurrence` | Test absent; direct probe accepted the fresh-only guide and retained the prior CR outside target scope |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-03` | Claude has a documented, ordered standard default/promoted/retry matrix | `sed -n '138,165p' references/runtime-execution.md` | Claude row has alternatives but no promoted rung; only GPT has an ordered ladder |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-04` | every emitted guide records one global start profile, including guides with no standard cards | inspect the metadata template in `impl-guide/SKILL.md`, then run a promoted/no-standard-cards fixture | Metadata field absent; only an optional card-level promoted field exists |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-05` | a second-generation verification resume resolves the original immutable Goal package | add and run `test_second_generation_verification_resume_resolves_original_goal_package` | Test absent; existing later guide/report lineage carries no Goal doc or first-guide pointer |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-06` | every full re-audit replan preserves floor and profile | add and run `test_every_full_reaudit_replan_preserves_floor_and_profile` | Early procedure invocation omits both; cycle-plan row includes both |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-07` | one shared matcher detects `Sol` but not the `sol` inside `resolve` | add a two-direction matcher unit test | `VENDOR_MODEL_NAMES` omits `sol`; report helper returns false for Sol evidence |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-08` | a fresh v10 report is rejected directly after v8 | add and run a v8 → v10 full-re-audit test | No such test; current rejection case reuses the exact v8 path |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-09` | every full-re-audit terminator and invalid recurrence-link branch is executed and atomic | run branch coverage for `accept_full_reaudit()` after adding the gate/link matrix | Current focused coverage leaves the named guard branches unexecuted |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-10` | recorded Polish count and family coverage use explicit language identity | `rg -c '"language":' tests/fixtures/skill-behaviour/routing-briefs.json` | 0; non-ASCII heuristic records 18 while 16 briefs contain Polish content |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-11` | context-budget rationale delta equals the recorded maximum delta | compare 93,709 → 94,758 and component file sizes | Rationale says +344 B; measured delta is +1,049 B (+983/+66) |

## Pattern Deviations

| # | CLAUDE.md / shared-contract convention | Documented convention | Actual implementation | File:Line |
|---|---|---|---|---|
| 1 | Runtime-neutral execution | A `standard/promoted` card starts one calibrated rung above the runtime's default. | The GPT table defines that rung; the Claude table does not. | `references/runtime-execution.md:46`, `references/runtime-execution.md:138` |
| 2 | Goal package is stable across the bounded loop | Resume reuses one immutable Goal doc and condition through replans. | A later ordinary guide carries no stable Goal identity and may be unresolvable after pause. | `impl-guide/SKILL.md:63`, `impl-guide/SKILL.md:267` |
| 3 | One global open-set ledger | Every transition derives `left(n)` and `entered(n)` from the preceding observation. | Full re-audit trusts caller-supplied deltas instead of binding them to stored state. | `references/review-cycle-phase-contract.py:2204` |

## Quality-gate evidence

- `python3 -m unittest discover -s tests -t .`: 822 tests passed in 294.608 s.
- Focused Review Cycle/runtime contract suite: 205 tests passed in 6.947 s.
- Independent test-surface pass: 311 focused tests passed; `python3 tools/skill_payload_budget.py` and `git diff --check` passed.
- Two in-memory probes independently reproduced the forged-snapshot admission and omitted-recurrence success path.
- Green tests do not clear the findings above: the missing adversarial, Claude-profile, resume, and matcher cases are the point of LCR-01–LCR-09.

## Summary

The change successfully turns Review Cycle from a plan emitter into a bounded executor on its happy path, preserves Codex's intended Luna-default → Terra-promoted → Sol-high ladder, and keeps Claude economy/default rows present. It is not yet safe to treat the autonomous `full` path or runtime-neutral promoted profile as complete: two phase-machine inputs can bypass the intended global lifecycle accounting, Claude's promoted rung is undefined, and the requested profile is not durably serialized for resume.

❌ **Needs fixes before autonomous Review Cycle rollout** — 11 findings: 4 critical, 5 medium, 2 low.

## Handoff
- Source: `unstaged working tree against 57125581c47b5ec790fa95d218dc0a257503e7f3`
- Scope: `LCR-01`, `LCR-02`, `LCR-03`, `LCR-04`, `LCR-05`, `LCR-06`, `LCR-07`, `LCR-08`, `LCR-09`, `LCR-10`, `LCR-11`
- State: `reviewed`
- Evidence: `57125581c47b5ec790fa95d218dc0a257503e7f3; 822 full-suite tests passed; 205 focused tests passed; two direct phase-oracle probes reproduced critical failures`
- Next: `/impl-guide docs/audits/latest-changes-review-20260816-0922.md`
