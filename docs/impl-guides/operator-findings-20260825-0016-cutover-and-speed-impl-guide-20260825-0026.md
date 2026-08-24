# Implementation Guide — cutover and speed

**Toolkit version:** 10.0.0
**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`
**Generated:** 2026-08-25 00:26:26 +0200
**Severity filter:** medium
**Start profile:** promoted
**Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`

Five findings clear the `medium` floor (three ❌ critical, two ⚠️ medium) and all five become
cards. None is proposed as a rejection and none as `landed`: no part of this work is already in
the tree, which the source report's own baseline readings establish.

## Triage notes — the subject-recurrence gate FIRED and is WAIVED

Step 1.7 of `impl-guide/SKILL.md` requires counting the cycles a card's subject has already
consumed **before** the card is written. For the subject under `#OP-02` — *a V3 candidate
optimization mechanic that is declared and never enabled* — the count is five, and all three gate
arms are exceeded:

| # | Prior cycle | What that cycle changed | What it emitted about the subject |
|---|---|---|---|
| 1 | `review-cycle-delivery-20260821-2147` (guide `review-cycle-economics-direct-multi-root-impl-guide-20260821-2147`, impl `…0742`, verify `…0835`) | review-cycle economics machinery | `outcome-review-code-review-report-v14-20260822-0944.md` names the subject |
| 2 | `review-cycle-delivery-20260822-1249` (guide `…memoization-expected-effect-impl-guide-20260822-1249`, impl `…1401`, verify `…1456`, ledger `…1512`) | the memoization candidate | `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01` — still open |
| 3 | the 1643 lineage (guide `…1703`, impl `…1233`, verify `…1442`) | the eight candidate mechanics themselves | verification **0%**, nine cards blocked; `#OP-01`–`#OP-08` — all eight still open |
| 4 | the 2348 review (2026-08-23) | reports only | `#OP-01`–`#OP-05`, `#OP-11`, `#OP-12` — all still open |
| 5 | the 1901 review (2026-08-24) | reports only | `#OP-01`–`#OP-04` — all still open |

Arms: **three or more prior cycles** → five. **Two prior cycles each emitting a fresh finding** →
cycles 2, 3, 4 and 5. **Two consecutive cycles changing only this lineage's own artifacts** →
cycles 4 and 5. Accumulated cost: 55,258 insertions across 122 files with every candidate route
still resolving to its control, one 0% verification, and roughly 22 refs of this lineage open at
emission.

**Disposition: fired, waived by prior explicit operator authorization — not passed silently.** The
operator was given this exact count and answered in advance: the engagement brief's `WHY` section
*is* this analysis, and specification decision **D3** reads verbatim *"This row is the explicit
operator authorization for the one new package."* Re-asking would stall a run the operator
authorized with full knowledge. The gate is carried into the parent cycle plan's gate table.

What makes this package different from cycles 1–5 is the acceptance condition, not the intent:
**no card may reach a terminal implemented/verified state for "candidate prepared".** Every mechanic
card ends in *default in code* or *deleted*; an honest `failed`/`blocked` carrying its measurement
is the third acceptable ending. There is no Round A.

---

### IMPL-01: Delete the ceiling's self-derivation

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-01`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — the cost gate
**Wave:** 1
**Reasoning tier:** high

#### Context
The only gate bounding per-invocation context cost derives its own bound from the measurement it
bounds, so growth can never redden it. `tests/test_skill_behaviour.py:548-550` computes
`inflated`/`refloored`/`expected_ceiling` from `current`, and line 554 compares the fixture's
`ceiling_bytes` against that derived value. Because that comparison is an **equality**, it forbids
*lowering* a ceiling as well as raising one — which is why IMPL-04 cannot legally reduce the review
and delivery ceilings until this card lands. The fixture's `on_failure` compounds it by offering
"or record a new measured_max_bytes and ceiling here with the reason" as an accepted alternative to
trimming.

#### Reading at guide time
`grep -c 'expected_ceiling = refloored' tests/test_skill_behaviour.py` — value at emission `1`.
`grep -c 'or record a new measured_max_bytes' tests/fixtures/skill-behaviour/context-budget.json` —
value at emission `1`.

#### What to do
1. In `context_remeasurement_defects`, delete the three derivation lines (548-550).
2. **The rewrite trap.** `expected_ceiling` has two uses and the module dies with `NameError` if
   either is left behind. Handle them differently, and do not follow the source finding's
   compressed hint literally for the second:
   - **Use 1**, the live-gate branch under `require_live_maximum` (551-555): delete the
     `ceiling does not follow the headroom rule` check outright. That equality *is* the
     self-derivation. Keep `current != spec["measured_max_bytes"]`, the live-maximum check and the
     handover check. The pinned-constant rule is already carried elsewhere by
     `test_every_family_has_a_recorded_ceiling` (ceiling strictly above the measured maximum) and
     `test_no_invocation_exceeds_its_family_ceiling`.
   - **Use 2**, the successor-continuity branch (567-575): compare recorded against recorded —
     the successor's `previous_ceiling_bytes` against **this record's own `previous_ceiling`**.
     Do **not** compare it against `spec["ceiling_bytes"]`. Measured: for `review` the pinned
     ceiling is 154,000 while B0/B2/B5 all record `previous_ceiling_bytes` 115,000 (delivery:
     165,000 vs 128,000), and this branch is reached only from the B0 and B2 receipts, whose
     recorded `current` is below their recorded ceiling — so today's `expected_ceiling` already
     collapses to `previous_ceiling` there. Recorded-against-recorded is byte-equivalent for the
     whole retained corpus and derives nothing. Prove that equivalence by running
     `test_retained_b0_b2_history_rejects_coordinated_predecessor_rewrite`; do not trust this note.
3. In `canonical_b5_no_trim_rationale` (596-623), delete `assert current > previous_ceiling` and
   the templated ratchet tail `ceiling: … x 1.10 = …, rounded up to … B.`, which is what forces any
   future canonical receipt onto the ratchet. Keep the transition, delta and component text.
4. In `b5_context_remeasurement_rationale_defects`, delete the Arm B future-ratchet branch
   `if current > previous_ceiling:` (749-755). **Keep** the `elif … ceiling stays` history
   assertion (756-757) — it is the only branch any recorded row reaches (`design` and `memory` are
   both unbreached), so deleting it would silently stop checking the recorded corpus.
5. The frozen `review`/`delivery` B5 rationale strings contain the ratchet sentence the generator
   will stop emitting. Update those two fixture strings to exactly what the amended generator
   produces — this is re-recording a rendering, not rewriting a measurement: every byte figure in
   them stays identical.
6. In `tests/fixtures/skill-behaviour/context-budget.json`, delete the clause
   "or record a new measured_max_bytes and ceiling here with the reason" from `on_failure`, leaving
   one failure branch: trim.

#### Scope
- Files: `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -c 'expected_ceiling = refloored' tests/test_skill_behaviour.py` prints `0`.
- [ ] `grep -c 'or record a new measured_max_bytes' tests/fixtures/skill-behaviour/context-budget.json` prints `0`.
- [ ] Lowering a family's `ceiling_bytes` no longer produces a defect from the headroom rule, while
      a ceiling at or below its family's measured maximum still fails.
- [ ] The retained B0/B2/B5 history still rejects a coordinated predecessor rewrite.
- [ ] Existing tests pass; the whole published quality block, both languages, is green.

#### Edge cases
- Lowering `review` from 154,000 to 140,000 produces no defect after this card, and produced
  `review: ceiling does not follow the headroom rule` before it.
- Setting a family's `ceiling_bytes` to its `measured_max_bytes` still fails, through
  `test_every_family_has_a_recorded_ceiling`.
- Mutating a retained B0 or B2 `previous_ceiling_bytes` still yields
  `successor receipt does not continue this receipt`.
- A B5 receipt whose `trim_action` is not `none` still yields `malformed closed B5 trim receipt`.

#### Test scenarios
- **Unit:** a budget whose `review.ceiling_bytes` is 140,000 returns no
  `ceiling does not follow the headroom rule` defect, and one whose `review.ceiling_bytes` equals
  `review.measured_max_bytes` still fails the recorded-ceiling test.
- **Integration:** `python3 -m unittest tests.test_skill_behaviour` passes, and the mutation tests
  at 2012 and 2055 still redden for the mutations they name.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-04 (lowering a ceiling is illegal before this card)

---

### IMPL-02: Delete the shadow apparatus and everything that only exists to feed it

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-01`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-02`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-03`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-04`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-05`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-06`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-07`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-08`
**Severity/Priority:** ❌ critical
**Workstream:** B — the cutover
**Wave:** 2
**Reasoning tier:** high

#### Context
Three tools and three test modules exist to compare a candidate route against its control. Eight
prospective B0 declarations were written and zero observations were ever recorded, so the apparatus
has never produced the measurement it exists to produce. Measured on disk: 16,518 lines / 657,802 B
across the six files. `tools/review_shadow_evidence.py` has exactly **one** referent in the whole
repository — a string inside `tools/optimization_shadow.py:1739` — so once that tool goes it has
none. Two further modules exist only to drive the apparatus:
`tests/role_d2_integration.py` (562 lines, deliberately not `test_`-prefixed so `discover` skips
it) imports both the deleted tool and the deleted test module, and its stated purpose — a
paired-arm comparison — has no meaning once the candidate becomes the sole route.
`tests/test_default_optimization_admission_fixtures.py` breaks at its module-level import on
line 12, which collapses collection rather than failing an assertion.

#### Reading at guide time
`for f in tools/optimization_shadow.py tools/review_shadow_evidence.py tools/node_gate_evidence.py tests/test_optimization_shadow.py tests/test_review_shadow_evidence.py tests/test_node_gate_evidence.py; do test -e "$f" && echo "$f"; done &#124; wc -l` — value at emission `6`.

#### What to do
1. Delete the six named files, plus `tests/role_d2_integration.py` and
   `tests/test_default_optimization_admission_fixtures.py`.
2. Record, per deleted test module, whether it was deleted with its tool or rewritten against
   `lifecycle_gate_dispatch` alone. Both are legal; which one you chose is not optional to report.
3. Delete in the **same commit** as the references that name them, so no run ever sees a
   module-level import of a missing file — a collapsed collection reads as
   `baseline-uncollected`, which is a non-measurement, not a red test.
4. Two docstrings claim these tools are "consumed by" others; the dependency actually runs the
   other way (`optimization_shadow` imports them). Do not preserve a module on the strength of
   a docstring.

#### Scope
- Files: `tools/optimization_shadow.py`, `tools/review_shadow_evidence.py`,
  `tools/node_gate_evidence.py`, `tests/test_optimization_shadow.py`,
  `tests/test_review_shadow_evidence.py`, `tests/test_node_gate_evidence.py`,
  `tests/role_d2_integration.py`, `tests/test_default_optimization_admission_fixtures.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] All eight files are absent; the six-file census command prints nothing.
- [ ] No module in the repository imports any of them; `unittest discover` collects with no
      `_FailedTest`.
- [ ] The report records, per deleted test module, deleted-with-its-tool or rewritten.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- `python3 -m unittest discover -s tests -t .` reports zero `unittest.loader._FailedTest` entries
  after the deletions.
- `grep -rn 'optimization_shadow\\|review_shadow_evidence\\|node_gate_evidence' --include='*.py' .`
  returns nothing outside `docs/`.
- The suite's collected test count falls by exactly the tests the deleted modules contained and by
  no others.

#### Test scenarios
- **Unit:** importing `tests` and running discovery yields no `_FailedTest`, which is the shape a
  dangling module-level import would produce.
- **Integration:** the full Python suite runs green with a test count reduced only by the deleted
  modules' own tests.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-06 (coverage differential), IMPL-03

---

### IMPL-03: Cut the five surviving routes over and delete the two that lost

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04`, `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** B — the cutover
**Wave:** 3
**Reasoning tier:** high

#### Context
Eight candidate route literals ship in code and every one still resolves to its control route. Five
must become the executed default by deleting their control; two are deleted outright on measured
evidence; one must be repaired and then enabled or deleted inside this card. `full-singleton` is
the widest control — 13 sites in `tools/probe_runner.py` and 12 in
`references/scratch_workspace.py`, several of which are prose about "no automatic fallback" rather
than route selection — so removing it is a semantic rewrite of the fallback contract, not a
find-and-replace. The ninth census literal is not a route at all: it is a
`GroupingSelection.reason` value whose sibling branches carry no `candidate-` prefix, and renaming
it alone would move the census from 9 to 8 without cutting anything over.

#### Reading at guide time
The exact census command recorded in
`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04`:
`python3 -c "import re,pathlib;v={m for p in list(pathlib.Path('references').glob('*.py'))+list(pathlib.Path('tools').glob('*.py')) for m in re.findall(chr(34)+'(candidate-[a-z0-9-]+)'+chr(34),p.read_text(encoding='utf-8',errors='replace'))};print(len(v))"` — value at emission `9`.

#### What to do
1. **Enable by deleting the control** for `candidate-role-aware-v3` (control `full-staged-v2`),
   `candidate-grouped-v3` (`full-singleton`), `candidate-extended-review-route-v3`
   (`full-extended-review-v2`), `candidate-latest-review-route-v3` (`full-latest-review-v2`) and
   `candidate-redo-review-route-v3` (`full-redo-review-v2`). The enabled behaviour becomes the only
   behaviour: delete the literal, the branch that selected it, and the prose that describes a choice
   between arms. Do not leave a renamed constant behind — a route named `candidate-…` that is now
   the default is precisely the third state this package exists to end.
2. **Delete** `candidate-memoized-v3` (measured parse CPU −5.3% against peak RSS +174%; control
   `full-no-cache-v2` survives as the sole reader route) and `candidate-node-reuse-v3`, which goes
   out with `tools/node_gate_evidence.py` in IMPL-02.
3. **`candidate-compact-transport-v3`:** repair its double-counted verification arm first, then
   **enable or delete it inside this card**. The operator's one-round exception ends with this
   package, so leaving it declared is not an available ending. Record which you chose and the
   measurement that decided it. Note it has the widest Markdown spread of the eight — six
   `SKILL.md` files plus three references — and `start-impl/SKILL.md` embeds it in a literal
   operator command line, so the decision changes a documented invocation.
4. **Rename the non-route refusal reason** `candidate-plan-invalid-before-allocation` in
   `tools/probe_runner.py` so nothing that is not a route wears the prefix, and update its three
   test assertions. Choose a name in the shape its siblings already use
   (`valid-attributable-evidence-plan`, `default-route-omitted`).
5. Retire the Node gate carry-forward with its harness (decision D6): all Node gates rerun fully.

#### Scope
- Files: `references/finding_guard.py`, `references/scratch_workspace.py`,
  `tools/lifecycle_gate_dispatch.py`, `tools/probe_runner.py`, `tools/review_route_plan.py`,
  `tools/context_packet.py`, `references/worker-execution-protocol.md`,
  `extended-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `redo-code-review/SKILL.md`,
  `references/review-areas.md`, `tests/test_lifecycle_gate_dispatch.py`,
  `tests/test_review_route_plan.py`, `tests/test_probe_runner.py`,
  `tests/test_managed_probe_entrypoint_contract.py`, `tests/test_falsifiable_card_contract.py`,
  `tests/test_finding_guard.py`, `tests/test_context_packet.py`,
  `tests/fixtures/default-optimization-admission-v3/`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The census command prints `0`.
- [ ] No control literal from the five enabled pairs survives anywhere outside `docs/`.
- [ ] The compact-transport decision is recorded as enabled or deleted, with its measurement; it is
      not left declared.
- [ ] The renamed refusal reason carries no `candidate-` prefix and its three assertions pass.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- Requesting a retired route literal is rejected, not silently aliased to the new default.
- `probe_runner`'s no-automatic-fallback contract still refuses a statically invalid plan before
  allocation, under the renamed reason.
- A route value that no longer exists produces an explicit refusal naming it, not a `KeyError`.

#### Test scenarios
- **Unit:** the census command returns `0`, and a request naming a deleted control literal is
  refused with a message naming that literal.
- **Integration:** `tests.test_lifecycle_gate_dispatch`, `tests.test_probe_runner`,
  `tests.test_review_route_plan` and `tests.test_finding_guard` all pass against the single
  surviving route per consumer.

#### Dependencies
- Blocked by: IMPL-02
- Blocks: IMPL-04, IMPL-06

---

### IMPL-04: Move the shadow contract off the mandatory path and bring the ceilings down

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05`
**Severity/Priority:** ❌ critical
**Workstream:** B — the cutover
**Wave:** 4
**Reasoning tier:** high

#### Context
The cycle that existed to reduce per-invocation context raised it: the `review` family maximum went
74,513 → 139,252 B and `delivery` 108,283 → 149,190 B, and both ceilings were re-floored while the
receipts record `trim_action: "none"`. The driver is `references/runtime-execution.md`, of which
`### V3 prospective B0 shadow contract` is 21,451 B — 39.9% of the file — on five skills' mandatory
path, specifying measurements that never ran. The relocation must be a **file-content trim into a
new conditionally-cited reference**. Reconditioning an existing citation would drop the family
maximum without any operator turn, which is the recorded evasion of the source finding and exactly
what IMPL-12's pin exists to catch.

#### Reading at guide time
The live derivation recorded in
`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05`:
`python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print({n:(max(invocation_bytes(s) for s in p['skills']),b[n]['ceiling_bytes']) for n,p in f.items() if n in ('review','delivery')})"`
— value at emission `{'review': (139252, 154000), 'delivery': (149190, 165000)}`.

#### What to do
1. Move `### V3 prospective B0 shadow contract` out of `references/runtime-execution.md` into a new
   reference cited **conditionally**, so it is read on demand and not on every invocation. Take the
   shadow-result handoff and Node-reuse paragraphs out of `references/review-lifecycle.md` with it.
   Much of this material describes apparatus IMPL-02 deletes; delete what no longer has a subject
   rather than relocating dead text.
2. Lower the `review` and `delivery` `ceiling_bytes` and re-record their `measured_max_bytes` in the
   **same commit**. This is legal only after IMPL-01.
3. `tests/test_runtime_execution_contract.py:2294` folds `v3_shadow_contract_defects()` into
   `cycle_economics_defects()`, so **every** cycle-economics test pins this fragment transitively,
   not only the fifteen direct `V3ShadowAdmissionContractTests` methods. Move those pins with the
   text.
4. Re-derive the binding family with the CLAUDE.md one-liner before and after every mandatory-path
   edit. When a file breaches, prefer moving detail off the mandatory path over recording a new
   ceiling — the fixture's `on_failure` ranks them in that order and, after IMPL-01, re-flooring is
   no longer an available second branch.

#### Scope
- Files: `references/runtime-execution.md`, `references/review-lifecycle.md`,
  `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`,
  `tests/fixtures/skill-behaviour/context-budget.json`
- New files: one new `references/` file holding the relocated shadow contract
- Dependencies: none

#### Definition of Done
- [ ] The live derivation reports `review` at or below `124,252` B and `delivery` at or below
      `134,190` B — each a fall of at least 15,000 B.
- [ ] No family's `ceiling_bytes` rises; `review` stays at or below `154,000` and `delivery` at or
      below `165,000`.
- [ ] The relocation is a file-content trim into a new conditionally-cited reference; no existing
      mandatory citation was made conditional to achieve the fall.
- [ ] The recorded fixture maxima match a live remeasure byte-exactly.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- The new reference is not on any skill's mandatory invocation path, so
  `invocation_files()` for the five affected skills does not contain it.
- `references/runtime-execution.md` remains mandatory for exactly the same five skills as before —
  the file is smaller, not reclassified.
- A relocated heading that no test pins any more is deleted rather than left orphaned.

#### Test scenarios
- **Unit:** the live derivation returns both maxima at or below their targets with neither ceiling
  raised, and `test_the_recorded_family_maximum_matches_a_live_remeasure` passes byte-exactly.
- **Integration:** `python3 -m unittest tests.test_runtime_execution_contract tests.test_skill_behaviour`
  passes with the fragment's pins following the text to its new file.

#### Dependencies
- Blocked by: IMPL-01, IMPL-03
- Blocks: IMPL-12

---

### IMPL-05: Repair the suites the deletions redden, and hold the coverage floor

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02`
**Severity/Priority:** ❌ critical
**Workstream:** B — the cutover
**Wave:** 5
**Reasoning tier:** high

#### Context
Three suites redden on IMPL-02's deletions beyond the deleted modules themselves.
`tests/test_skill_behaviour.py` holds five constants naming the deleted tools verbatim
(`NODE_CANDIDATE_TOOL_UNIT`, `NODE_CANDIDATE_RAW_UNIT`, `NODE_POLICY_OWNED_UNITS`,
`NODE_ACTOR_INSTRUCTIONS`, `NODE_IMPL_VERIFY_INSTRUCTION`) and enforces them as **byte-exact tuple
equalities** at lines 6962 and 7083 against four Markdown files. Editing the Markdown without the
constants reddens, and editing the constants without the Markdown reddens: they move together, in
one commit. Coverage is the second half. `tools/*` sits at exactly 83% against an 83% floor once the
three tools are omitted — and that figure is an **upper bound**, because
`tests/test_optimization_shadow.py` (6,368 lines) also drives four tools that survive:
`lifecycle_gate_dispatch`, `context_packet`, `probe_runner` and `review_route_plan`. Deleting it
removes their coverage too, so the real post-deletion figure is below the floor, not equal to it.

#### Reading at guide time
`source carries no expected-effect row` — this card exists to keep IMPL-02's and IMPL-03's
observables reachable, and its own evidence is the gate block.

#### What to do
1. Move the five `NODE_*` constants and the four Markdown files they pin in one commit:
   `references/review-lifecycle.md` (lines 415 and 431), `start-impl/SKILL.md:272`,
   `review-cycle/SKILL.md:156`, `impl-verify/SKILL.md:154`. Decision D6 retires the Node gate
   carry-forward, so this is deletion, not rewording.
2. Take the shadow-contract pins in `tests/test_runtime_execution_contract.py` with the text
   IMPL-04 moves, including the two literals requiring
   `python3 -m unittest -v tests.role_d2_integration` — that module no longer exists.
3. **Measure `tools/*` immediately after IMPL-02 as a differential**, not as a single number:
   record the figure before the deletions, after the deletions, and the per-file deltas for the four
   surviving tools named above. Expect a shortfall.
4. Repair any shortfall by **adding tests for the surviving tools** — size the work against all four,
   not `lifecycle_gate_dispatch` alone. Never lower a floor. Never retain a deleted module to prop up
   a number. If a CLI scores as dead code because it is exercised only through a real subprocess,
   the recorded repair is a second in-process harness, not a lower floor.

#### Scope
- Files: `tests/test_skill_behaviour.py`, `tests/test_runtime_execution_contract.py`,
  `references/review-lifecycle.md`, `start-impl/SKILL.md`, `review-cycle/SKILL.md`,
  `impl-verify/SKILL.md`, plus new or extended tests for `tools/lifecycle_gate_dispatch.py`,
  `tools/context_packet.py`, `tools/probe_runner.py`, `tools/review_route_plan.py`
- New files: test modules only, if the shortfall needs them
- Dependencies: none

#### Definition of Done
- [ ] `python3 -m coverage report --include='tools/*' --fail-under=83` exits `0`.
- [ ] The other three published floors — 91, 83, 85 — still pass.
- [ ] The report records the coverage differential: before, after, and the per-file deltas for the
      four surviving tools.
- [ ] No published floor was lowered and no deleted module was retained.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- Removing a `NODE_*` constant without its Markdown paragraph fails the tuple equality at 6962,
  and removing the paragraph without the constant fails it too.
- A coverage floor that passes only because a floor value was edited is a failure of this card even
  though the command exits 0 — the report's differential is what makes that visible.
- `unittest discover` collects no module referencing `tests.role_d2_integration`.

#### Test scenarios
- **Unit:** `node_policy_defects` returns `[]` against the amended policy text, and returns a defect
  when a constant and its paragraph disagree.
- **Integration:** the full Python suite is green and all four coverage floors pass on the same run
  that produced them.

#### Dependencies
- Blocked by: IMPL-02, IMPL-03, IMPL-04
- Blocks: nothing

---

### IMPL-06: Resolve git to the real binary at the test entry point

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — mechanical speed
**Wave:** 6
**Reasoning tier:** high

#### Context
`/usr/bin/git` on this host is Apple's 118,864-byte `xcselect` shim, and it is the only `git` on
`PATH`; the real binary is reachable only through `xcrun --find git`. Measured over 200 invocations
of `git rev-parse --git-dir`, three rounds: 45.7 ms per call through the shim against 13.9 ms
direct — 3.28×, about +31.8 ms per spawn. There are 107 literal `"git"` argv0 sites across
`tests/*.py` and roughly a dozen more in production modules, and every one resolves through `PATH`,
so a single prepend at the entry point reaches all of them, in-process and in every subprocess.
`tests/__init__.py` is the only true entry point: discovery imports it, and so does
`python3 -m unittest tests.test_X`. `references/scratch_workspace.py` already owns the safe
technique — a child-local directory holding **exactly** a `git` symlink — and its own comment
records why the whole developer `bin` must never be prepended: doing so shadowed the operator's
`python3` with Xcode's 3.9.6 and turned every documented probe into a non-measurement.

#### Reading at guide time
`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-02`: mean wall-clock seconds
of two interleaved runs of the 179-test git-heavy module pair —
`for i in 1 2; do /usr/bin/time -p python3 -m unittest tests.test_report_content_contract tests.test_lifecycle_gate_dispatch; done`
— value at emission `138.66 s` mean (124.19 s and 153.12 s, both `OK`).

#### What to do
1. Extend the existing single-`git`-symlink technique to the test entry point in
   `tests/__init__.py`. Reuse `references/scratch_workspace.py`'s resolution helper rather than
   writing a second one; it already lstats `/usr/bin/xcode-select`, bounds the subprocess, and
   verifies the candidate is a regular executable file.
2. Prepend a directory holding **only** a `git` link. Never the developer `bin`.
3. Fail soft, not closed: a host where `xcode-select` is absent or the candidate does not resolve
   must keep working on the ambient `git`. This is a speed change; it must not become a new way for
   the suite to refuse to start.
4. Leave `references/finding_guard.py:2249` `_ROLE_D2_TRUSTED_GIT_EXECUTABLE` alone — it is an
   **absolute** pin, unaffected by `PATH`, and three test modules assert it.

#### Scope
- Files: `tests/__init__.py`, and a small shared helper if the resolution is factored out
- New files: none required
- Dependencies: none

#### Definition of Done
- [ ] Inside a test run, `shutil.which("git")` resolves to the non-shim binary on a host where
      `xcrun --find git` reports one.
- [ ] On a host with no resolvable developer git, the suite still runs on the ambient `git`.
- [ ] `_ROLE_D2_TRUSTED_GIT_EXECUTABLE` is unchanged and its three assertions pass.
- [ ] The interleaved git-heavy pair is measurably faster than 138.66 s mean on a quiet machine,
      recorded with `uptime` beside it.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- The prepended directory contains exactly one entry, `git`; `shutil.which("python3")` inside a test
  run still resolves to the operator's interpreter, not Xcode's.
- A test that passes `env={"PATH": "/usr/bin"}` to a child still gets the child's own prepend, so
  managed probes are unaffected.
- Modules that skip on `shutil.which("git") is None` still find a git and do not start skipping.

#### Test scenarios
- **Unit:** after importing `tests`, `shutil.which("git")` is not `/usr/bin/git` when a developer
  git resolves, and `shutil.which("python3")` is unchanged.
- **Integration:** the git-heavy module pair passes and its mean wall clock, measured quiet, is
  below the recorded 138.66 s.

#### Dependencies
- Blocked by: IMPL-05
- Blocks: IMPL-09

---

### IMPL-07: Memoize the Markdown link parse in the goal-loop contract

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — the slowest test
**Wave:** 6
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context
One test is 98.9% of its module and the slowest single test in the suite.
`_markdown_link_destinations` (`tests/test_goal_loop_contract.py:302-311`) re-parses Markdown with
`MarkdownIt("commonmark")` on every call. Instrumented over that one test: **3,815 calls over only
279 distinct inputs** — 13.7× redundancy — re-parsing 84.7 MB of Markdown to produce 279 answers,
with 92.88 s of a 110.77 s instrumented run inside that one function. It has exactly one call site
(line 328) and its only parameter is the artifact's full text, a hashable `str`. After IMPL-02 and
IMPL-03 this is the sole surviving memoization site named by the source finding; the other two die
with their modules.

#### Reading at guide time
`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-03`: wall-clock seconds of the
suite's slowest single test on a quiet machine —
`/usr/bin/time -p python3 -m unittest tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_lcr_successor_run_plan_has_one_activated_direct_driver_package`
— value at emission `71.38 s` (`Ran 1 test`, `OK`). **Re-measured at guide time: 86.66 s** — the
corpus has grown since emission; the command is unchanged and still runs. Treat 86.66 s as the
baseline this card must beat, and record both.

#### What to do
1. Memoize `_markdown_link_destinations` on its single `str` argument. A process-local dict or
   `functools.lru_cache` is sufficient; this is a test-support helper, not a shipped cache.
2. Every assertion must remain byte-identical. The returned `set` is mutable and would now be
   shared — the one call site only unions it into a fresh set, but return a defensive copy or a
   `frozenset`-backed value rather than relying on that.
3. Do not widen the change to other parsers; this card owns one function.

#### Scope
- Files: `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The named test runs in under `60` s standalone on a quiet machine, recorded with `uptime`
      beside it and both baselines (71.38 s recorded, 86.66 s re-measured) stated.
- [ ] `python3 -m unittest tests.test_goal_loop_contract` passes with the same test count.
- [ ] Mutating the returned value at the call site cannot corrupt a later call's result.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- Two different artifacts with identical text yield the same destinations — correct, and the reason
  the cache is keyed on text rather than path.
- Mutating the returned set does not change what a subsequent call for the same text returns.
- The module's other 29 tests keep their outcomes; only wall clock moves.

#### Test scenarios
- **Unit:** calling the helper twice with equal text returns equal destinations, and mutating the
  first result does not alter the second.
- **Integration:** the named test passes in under 60 s quiet, and the module's assertions are
  unchanged.

#### Dependencies
- Blocked by: IMPL-05
- Blocks: IMPL-09

---

### IMPL-08: Collapse the context-packet git fan-out

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03`, `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — git fan-out
**Wave:** 6
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context
One run of `tests/test_context_packet.py` spawns 2,950 git processes.
`_validate_repository_and_commit` (`tools/context_packet.py:181-198`) accounts for four of them per
call and is called from seven production sites, so it runs roughly 260 times per test run — about
780 processes, 26.4% of the total. One `rev-parse` naming three revisions replaces all four:
`git rev-parse --show-toplevel <sha>^{commit} HEAD` returns three lines **in argv order** (verified,
including a reversed-argument control), and a bad commit exits 128 so the existing blocking refusal
still fires — which makes the separate `cat-file -e` existence probe genuinely redundant. Scope is
`tools/context_packet.py` only: decision D8 and the source finding both record
`references/finding_guard.py` as out of scope on the operator's decision, taken on a corrected
~1.5 s-per-run figure.

#### Reading at guide time
The counting recipe recorded in `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md#OP-01`:
create a directory holding only an executable `git` that appends one line to a log and then
`exec`s the binary `xcrun --find git` reports; put that directory first on `PATH`; run
`/usr/bin/time -p python3 -m unittest tests.test_context_packet`; report the log's line count and
the reported `real` seconds. Value at emission: `2,950` git processes; 71.77 s real;
`Ran 56 tests`, `OK`.

#### What to do
1. Replace the four spawns with one `rev-parse` naming `--show-toplevel`, `<commit>^{commit}` and
   `HEAD`, in that order — `--show-toplevel` must stay first for the parse to remain positional.
2. Keep all three comparisons in Python against the three parsed lines, so every refusal string
   survives verbatim. `tests/test_context_packet.py:1517` asserts on the HEAD message.
3. Consider the adjacent `_blob_at` pair (`cat-file -t` then `cat-file -p`, two per path, 470 + 463
   processes). If you batch it, reuse the existing idiom at
   `tests/test_report_content_contract.py:528` (`git … cat-file --batch`) rather than inventing one;
   if you do not, say so — the card's target is the process count, and the 4→1 collapse alone may
   not reach it.
4. Do not change what any call validates or which failures it refuses, and do not batch across a
   boundary where a per-call refusal is the contract.
5. Leave `references/finding_guard.py` untouched.

#### Scope
- Files: `tools/context_packet.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The counting recipe reports at most `1,000` git processes for one run of
      `tests.test_context_packet`.
- [ ] Every refusal message is byte-identical to before, including the HEAD-precondition message.
- [ ] `references/finding_guard.py` is unmodified.
- [ ] `python3 -m unittest tests.test_context_packet` passes with the same test count.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- A commit that does not exist still refuses with the same message, via the non-zero exit status.
- A root that is not the repository top level still refuses naming the top level it found.
- A checkout whose HEAD is not the expected base still refuses naming both SHAs.

#### Test scenarios
- **Unit:** a non-existent commit, a non-top-level root and a HEAD mismatch each raise
  `PacketRefused` with their existing messages.
- **Integration:** the counting recipe reports at most 1,000 processes and `Ran 56 tests`, `OK`.

#### Dependencies
- Blocked by: IMPL-05
- Blocks: IMPL-09

---

### IMPL-09: Run the published Python gate concurrently, in all four copies

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — the gate block
**Wave:** 7
**Reasoning tier:** high

#### Context
The published Python gate takes 2,162 s recorded, and the whole block is mirrored in four places
that are contract-bound to agree. `read_gate_blocks` asserts **exactly one** ```bash fence
containing `coverage run` per doc, so a second fence is an assertion error rather than a diff;
`test_every_documented_gate_block_copy_is_identical` compares the three fence bodies by set
cardinality, so all three move together; and
`test_ci_runs_the_coverage_commands_the_docs_publish` requires every `run: python -m coverage …`
line in the workflow, with only the interpreter name normalised, to appear in CLAUDE.md's fence.
This card is **gated on A-02**: the four coverage floors must first be measured under the concurrent
runner, on the post-cutover tree, before the docs flip.

#### Reading at guide time
`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-01`: wall-clock seconds of the
published Python gate command on a quiet machine with all four coverage floors still reported —
`/usr/bin/time -p python3 -m coverage run --branch -m unittest discover -s tests -t .` — value at
emission `2,162 s` (measured at `1172a18`, Node 22 on PATH, `Ran 1750 tests`, `OK`).
The gate-block observable is `grep -l 'concurrent' CLAUDE.md AGENTS.md README.md .github/workflows/tests.yml &#124; wc -l`
— value at emission `0`; refine the token to the exact invocation at implementation.

#### What to do
1. Add a one-process-per-module concurrent runner and prove it produces combinable coverage data —
   `coverage` parallel-mode plus `combine` is the obvious route; whatever you choose must let all
   four floors be reported from one combined dataset.
2. **A-02 first:** measure all four floors under the concurrent runner, on the post-cutover tree,
   and record the numbers. Only then flip the docs.
3. Flip `CLAUDE.md`, `AGENTS.md`, `README.md` and `.github/workflows/tests.yml` in the **same
   commit** as `test_every_documented_gate_block_copy_is_identical` and
   `test_ci_runs_the_coverage_commands_the_docs_publish`. The invocation must live inside the single
   existing bash fence in each doc.
4. Keep Node 22 the stated precondition; the concurrent runner does not change that.
5. Report the gate's wall clock on a quiet machine with `uptime` beside it, at the commit it was
   taken.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`,
  `tests/test_version_consistency.py`
- New files: the concurrent runner script
- Dependencies: none

#### Definition of Done
- [ ] The concurrent invocation appears in all four copies; the three docs stay byte-identical and
      each still has exactly one `coverage run` bash fence.
- [ ] All four coverage floors — 91, 83, 83, 85 — are reported and pass under the concurrent runner,
      measured **before** the docs flip.
- [ ] The published Python gate runs in under `1,700` s on a quiet machine and is green, with
      `uptime` recorded beside it.
- [ ] `test_every_documented_gate_block_copy_is_identical` and
      `test_ci_runs_the_coverage_commands_the_docs_publish` both pass.

#### Edge cases
- Adding a second `coverage run` bash fence to any of the three docs raises the
  `expected exactly one gate fence` assertion rather than producing a diff.
- Changing a floor in one doc and not the others reddens the identity test.
- A workflow command absent from CLAUDE.md's fence reddens the CI-binding test.
- A concurrent run that loses coverage data reports a floor below its true value, so the floors are
  measured from the combined dataset, not from one worker.

#### Test scenarios
- **Unit:** `read_gate_blocks` returns one distinct fence body across the three docs, and every
  workflow coverage command appears in CLAUDE.md's fence after interpreter normalisation.
- **Integration:** the published gate runs green in under 1,700 s quiet with all four floors
  reported from the combined dataset.

#### Dependencies
- Blocked by: IMPL-06, IMPL-07, IMPL-08
- Blocks: nothing

---

### IMPL-10: Make a terminal BLOCKED reach the operator, in words they can act on

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-04`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-04`, `docs/audits/operator-findings-20260824-1727-guide-me-self-containment.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** G — the operator surface
**Wave:** 7
**Reasoning tier:** high

#### Context
A blocked cycle is a file, and nothing directs the operator to open it. Seven of nine tracked
ledgers record `BLOCKED` and **none** names an operator-facing step; `guide-me`, whose stated
purpose is to walk the operator through pending gates with their consequences, is named by exactly
one `SKILL.md` — its own. Measured in a second repository: a cycle stopped correctly with an exact
next action and then absorbed 49 sessions and zero commits over three days, because the machinery
was right every time and the operator did not know he was the blocker. `review-cycle/SKILL.md` is at
exactly 33,000 / 33,000 B, so anything added there is paid for in the same file.

#### Reading at guide time
`docs/audits/operator-findings-20260824-1727-guide-me-self-containment.md#OP-01`:
`python3 -c "import pathlib;t=pathlib.Path('guide-me/SKILL.md').read_text(encoding='utf-8');k=('defined in the block','exact path, ref or command','operator can open','expanded to what it says');print(sum(t.count(x) for x in k))"`
— value at emission `0`.
`docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-04`:
`python3 -c "import pathlib;L=list(pathlib.Path('docs/impl-guides').glob('*ledger*.md'));b=[p for p in L if 'BLOCKED' in p.read_text(encoding='utf-8',errors='replace')];print(sum(1 for p in b if 'guide-me' in p.read_text(encoding='utf-8',errors='replace')),'of',len(b))"`
— value at emission `0 of 7`, restricted post-boundary to `0 of 0` and therefore vacuous at emission.

#### What to do
1. In `review-cycle/SKILL.md`, require a terminal `BLOCKED` to end the driven turn by **producing
   the guide-me walkthrough in the reply** — the exact question, why it cannot be answered without
   the operator, and one row per option with what that option costs — and to copy it into the
   ledger naming `guide-me` by path.
2. Pay for it in the same file. Measured trims that lose no rule: two runs at lines 136-143 are
   duplicated verbatim from `impl-verify/SKILL.md` (~730 B, replaceable by a ~110 B routing
   sentence naming that owner); the Node paragraph at 153-157 (390 B) which decision D6 deletes
   anyway; and the frozen "Cycle A … attempt 7/12" worked example at 117-121 (383 B), whose counter
   cannot stay true indefinitely. About 1,600 B is available; you need far less.
3. In `guide-me/SKILL.md` (8,091 B, far below its family maximum) add the intelligibility rule
   beside the existing blank-cell sentence, at the end of the paragraph ending line 103: every
   subject a block names is defined in the block, in the operator's vocabulary, or given as an exact
   path, ref or command the operator can open; a session-internal identifier is expanded to what it
   says.
4. Respect `guide-me`'s own constraint that it mints no artifact — the walkthrough is a reply, and
   the ledger copy is written by whoever owns the ledger.
5. **Honest labelling.** Routing repairs the measured failure — omission, 0 of 7, one-skill
   isolation. Intelligibility is judged by the operator reading a real walkthrough, and no substring
   count proves it. Say so in the report rather than presenting the keyword count as proof.

#### Scope
- Files: `review-cycle/SKILL.md`, `guide-me/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The `guide-me` keyword command returns a non-zero count.
- [ ] Every blocked ledger written after the promotion commit `2e5e687` names `guide-me` by path
      and carries the question, why it cannot be answered here, and one row per option with its cost.
- [ ] `review-cycle/SKILL.md` is at or below 33,000 B and `python3 tools/skill_payload_budget.py`
      exits 0.
- [ ] No mandatory-path family ceiling rises; re-derive with the CLAUDE.md one-liner before and
      after.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- Adding the routing sentence without an offsetting trim pushes `review-cycle/SKILL.md` past 33,000
  B and fails the payload budget.
- A blocked ledger written after the boundary that omits `guide-me` fails the post-boundary command.
- Ledgers written before the boundary are immutable and stay outside the rule.
- The trim removes duplication, not a rule: every rule deleted from `review-cycle/SKILL.md` is
  still stated by the owner the routing sentence names.

#### Test scenarios
- **Unit:** the keyword count over `guide-me/SKILL.md` is greater than zero, and the payload budget
  reports `review-cycle/SKILL.md` at or below 33,000 B.
- **Integration:** a post-boundary blocked ledger satisfies the post-boundary command, and the
  contract test covering it is present and green.

#### Dependencies
- Blocked by: IMPL-05
- Blocks: nothing

---

### IMPL-11: Make a cost receipt state its number

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-05`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-02`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** H — telemetry
**Wave:** 7
**Reasoning tier:** high

#### Context
The one operator-facing cost field is mandatory, is checked, and is empty in every artifact carrying
it. The assertion at `tests/test_report_content_contract.py:9525-9535` passes because it opens the
four `SKILL.md` **templates** that define the row, never a report that carries one — the exact shape
CLAUDE.md already warns about. The measured consequence: the round's first implementation report
named, by exact path, the fixture in which a 74,513 → 104,490 B regression had been committed twenty
minutes earlier, and declined to read it. Note the raw census now reads `15 of 16`, not `15 of 15`:
the sixteenth carrier is the finding report itself, which quotes both strings while describing the
rule — which is why the post-boundary restriction is load-bearing rather than cosmetic, and why a
whole-file substring sweep is the wrong shape to inherit.

#### Reading at guide time
`docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-02`:
`python3 -c "import pathlib;r=[p for p in pathlib.Path('docs').rglob('*.md') if '**Cost vector:**' in p.read_text(encoding='utf-8',errors='replace')];print(sum(1 for p in r if 'prompt/context byte' not in p.read_text(encoding='utf-8',errors='replace')),'of',len(r))"`
— value at emission `15 of 15`, restricted post-boundary to `0 of 0` and therefore vacuous at
emission. Re-measured unrestricted at guide time: `15 of 16`.

#### What to do
1. Add one sentence to `references/review-lifecycle.md`, in `## Durable evidence and compact
   projection` after the paragraph ending line 111: a local count is discharged by its number, never
   by naming the file that holds it.
2. Add one sentence to `references/runtime-execution.md`: a declared-but-unrun shadow records
   `failed`. Keep the mandatory delta net-zero or negative, measured with the CLAUDE.md budget
   one-liner. Label it honestly — after IMPL-03 there are no candidates left to declare, so this
   rule is **dormant by design**, not evidence of enforcement.
3. Replace the template-reading assertion with one **over the report corpus**. Copy the shape
   `NamedModelInReportsTests` already uses in the same file: derive the subject set from
   `tracked_markdown_records()`, narrow by report-role name **and** by carrying a real `Cost vector`
   bullet, and ancestry-gate at the promotion commit `2e5e687` so the immutable pre-boundary corpus
   is excluded by derivation rather than by a path list.
4. Exclude `docs/impl-guides/d2-fixtures/` explicitly — it holds a fixture named like a report and
   would otherwise deadlock the sweep.
5. Use floors, not equalities, for the derived subject counts, and make any waiver
   **self-invalidating** so it fails the day its row becomes compliant.
6. Resolve C-01 as the scope split accepted in D5: one clarifying sentence in
   `references/runtime-execution.md` stating that the tier-degradation clause governs
   implementation-wave mapping while the `BLOCKED` clause governs protected verdict admission. Land
   it at net-negative mandatory delta.

#### Scope
- Files: `references/review-lifecycle.md`, `references/runtime-execution.md`,
  `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The post-boundary restricted command reports `0` violators.
- [ ] The new assertion opens the report corpus, not a `SKILL.md` template, and is ancestry-gated at
      `2e5e687`.
- [ ] The scope-split sentence exists in `references/runtime-execution.md`.
- [ ] Mandatory-path delta for both references is net-zero or negative, measured with the one-liner.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- A post-boundary implementation report whose `Cost vector` names a file instead of a number fails
  the new assertion.
- A pre-boundary report is outside the subject set by ancestry derivation, not by being listed.
- `docs/impl-guides/d2-fixtures/role-valid-impl-report-20990101-0000.md` is excluded and does not
  deadlock the sweep.
- Emptying the exception mapping, lowering a floor, or moving the boundary commit each redden the
  guard rather than defanging it.

#### Test scenarios
- **Unit:** a synthetic post-boundary report whose `Cost vector` omits the byte value produces a
  defect, and one stating a number does not.
- **Integration:** the post-boundary command reports `0 of N` and the corpus assertion is green
  with the round's own reports staged.

#### Dependencies
- Blocked by: IMPL-05
- Blocks: nothing

---

### IMPL-12: Pin the reference classification the relocation could otherwise evade

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-01`, `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02`
**Severity/Priority:** ❌ critical
**Workstream:** I — the pin
**Wave:** 8
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context
OP-01's own text records its known evasion: reclassifying a mandatory reference as conditional drops
a family maximum without any operator turn. That is exactly the move IMPL-04 must **not** make, and
nothing currently prevents it. The pin is a membership-shape assertion, installed **after** IMPL-04's
relocation so it pins the post-cutover classification rather than the pre-cutover one. A file-content
trim into a new conditional reference keeps the pin green; reconditioning an existing citation
reddens it — that distinction is the pin's entire purpose.

#### Reading at guide time
`source carries no expected-effect row` — the pin is the structural half of OP-01, whose two
expected-effect observables are read by IMPL-01.

#### What to do
1. Assert membership shape, not byte counts: that `runtime-execution.md` is in
   `mandatory_references(...)` for each of the five skills where it is mandatory — `impl-guide`,
   `impl-verify`, `outcome-review`, `redo-code-review`, `start-impl` — and the same for
   `review-lifecycle.md`.
2. Derive the skill set rather than writing a literal count, per the repository's rule that a number
   in an assertion over computed subjects is a regression smell.
3. Install after IMPL-04, so the pinned classification is the post-relocation one.

#### Scope
- Files: `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Membership-shape assertions exist for `runtime-execution.md` across the five named skills and
      for `review-lifecycle.md`, and are green.
- [ ] Making any of those citations conditional reddens the pin.
- [ ] No literal skill count appears in the assertion; the subject set is derived.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- Reconditioning `runtime-execution.md` for one of the five skills reddens the pin.
- Moving content out of the file while keeping it mandatory leaves the pin green — the pin is about
  classification, not size.
- Adding a sixth skill that reads it mandatorily does not redden the pin, because the subject set is
  derived from the live classification.

#### Test scenarios
- **Unit:** the pin passes on the delivered tree, and a fixture in which one of the five citations
  is conditional produces a failure naming that skill.
- **Integration:** `python3 -m unittest tests.test_skill_behaviour` passes with the pin installed.

#### Dependencies
- Blocked by: IMPL-04
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Conditionally-cited on-demand reference for the V3 shadow contract | IMPL-04 | a new `references/` file | IMPL-04, IMPL-12 |
| Concurrent one-process-per-module gate runner with combined coverage | IMPL-09 | new runner script + all four gate-block copies | IMPL-09 |
| Report-corpus assertion for a metadata row, ancestry-gated at the promotion commit | IMPL-11 | `tests/test_report_content_contract.py` | IMPL-11 |
| Non-shim git resolution at the test entry point | IMPL-06 | `tests/__init__.py` | every test that spawns git |

**Note:** cards that CREATE patterns are implemented BEFORE cards that USE them. IMPL-04 precedes
IMPL-12 for exactly this reason: the pin must pin the post-relocation classification.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
The resolved launch call carries **per-agent model and reasoning-effort selectors**, so distinct
tier/profile pairs run as separate agents inside the same guide execution wave and create no
tier-only wave boundary; waves below are ordered by file ownership and dependencies alone. Each
agent owns exactly the files listed for it; no path is owned by two agents in the same wave. All
waves remain inside this guide's initial `/start-impl` attempt; no wave alone consumes or increments
`delivery_round`. That attempt's fresh verify completes round 1; a dirty exact repair starts round 2.

Waves 1-5 are one workstream on purpose. `tests/test_skill_behaviour.py`,
`references/runtime-execution.md` and `references/review-lifecycle.md` are each touched by three or
four different pieces of this work, and the four Markdown files pinned by byte-exact tuple
equalities must move in the same commit as their constants. Parallelising them would mean two agents
owning one path, which the plan forbids; the serialization is the dependency graph, not caution.

### Guide execution wave 1 — the cost gate
- **Agent 1 — Workstream A: the cost gate** — IMPL-01 — files: `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: M — reasoning: high

### Guide execution wave 2 — deletion (after wave 1)
- **Agent 1 — Workstream B: the cutover** — IMPL-02 — files: the six shadow files, `tests/role_d2_integration.py`, `tests/test_default_optimization_admission_fixtures.py` — complexity: M — reasoning: high

### Guide execution wave 3 — route cutover (after wave 2)
- **Agent 1 — Workstream B: the cutover** — IMPL-03 — files: `references/finding_guard.py`, `references/scratch_workspace.py`, `tools/*`, the route-naming SKILL/reference files and their tests — complexity: XL — reasoning: high

### Guide execution wave 4 — relocation and ceilings (after wave 3)
- **Agent 1 — Workstream B: the cutover** — IMPL-04 — files: `references/runtime-execution.md`, `references/review-lifecycle.md`, the new reference, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: L — reasoning: high

### Guide execution wave 5 — reddening suites and coverage (after wave 4)
- **Agent 1 — Workstream B: the cutover** — IMPL-05 — files: `tests/test_skill_behaviour.py`, `tests/test_runtime_execution_contract.py`, `references/review-lifecycle.md`, `start-impl/SKILL.md`, `review-cycle/SKILL.md`, `impl-verify/SKILL.md`, new tests for the four surviving tools — complexity: L — reasoning: high

### Guide execution wave 6 — measured speed (parallel; after wave 5)
- **Agent 2 — Workstream C: git resolution** — IMPL-06 — files: `tests/__init__.py` — complexity: M — reasoning: high
- **Agent 3 — Workstream D: the slowest test** — IMPL-07 — files: `tests/test_goal_loop_contract.py` — complexity: S — reasoning: standard — starting profile: promoted
- **Agent 4 — Workstream E: git fan-out** — IMPL-08 — files: `tools/context_packet.py` — complexity: S — reasoning: standard — starting profile: promoted

### Guide execution wave 7 — gate block and the operator surface (parallel; after wave 6)
- **Agent 5 — Workstream F: the gate block** — IMPL-09 — files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`, `tests/test_version_consistency.py`, the new runner — complexity: L — reasoning: high
- **Agent 6 — Workstream G: the operator surface** — IMPL-10 — files: `review-cycle/SKILL.md`, `guide-me/SKILL.md` — complexity: M — reasoning: high
- **Agent 7 — Workstream H: telemetry** — IMPL-11 — files: `references/review-lifecycle.md`, `references/runtime-execution.md`, `tests/test_report_content_contract.py` — complexity: L — reasoning: high

### Guide execution wave 8 — the pin (after wave 7)
- **Agent 8 — Workstream I: the pin** — IMPL-12 — files: `tests/test_skill_behaviour.py` — complexity: S — reasoning: standard — starting profile: promoted

### Guide execution wave 9 (sequential) — integration
- Run the whole published quality block in **both** languages — the two suites read each other's
  files, and a round boundary that gates on one language commits the other language's breakage.
  Re-measure every promoted finding's observable with its exact `Read how`, record before and after,
  take the timing measurements on a quiet machine with `uptime` beside them, and commit.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 1 | IMPL-01 | M | high | default | none |
| 2 | 1 | IMPL-02 | M | high | default | wave 1 |
| 3 | 1 | IMPL-03 | XL | high | default | wave 2 |
| 4 | 1 | IMPL-04 | L | high | default | wave 3 |
| 5 | 1 | IMPL-05 | L | high | default | wave 4 |
| 6 | 3 | IMPL-06, IMPL-07, IMPL-08 | M/S/S | high, standard, standard | default, promoted, promoted | wave 5 |
| 7 | 3 | IMPL-09, IMPL-10, IMPL-11 | L/M/L | high | default | wave 6 |
| 8 | 1 | IMPL-12 | S | standard | promoted | wave 7 |
| 9 | 1 sequential | integration | L | high | default | wave 8 |

## Handoff

- Source: `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`
- Scope: `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-01`, `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02`, `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03`, `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-04`, `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-05`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-01`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-02`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-03`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-04`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-05`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-06`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-07`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-08`, `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-01`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-02`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-03`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05`, `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md#OP-01`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-01`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-02`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-03`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-04`, `docs/audits/operator-findings-20260824-1727-guide-me-self-containment.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
