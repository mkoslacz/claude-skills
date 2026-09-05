# R11-measurement-cards — repair wave 3

- **Worktree:** `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_0facf9fa-e46-1`
- **Branch:** `worktree-wf_0facf9fa-e46-1`
- **Base / final HEAD:** `ce703557f6d142b9678315ae1e88bb32d864f2f1`
  (`fix: correct the mandated-delivery-round figures for their own siblings' bytes [integrator]`)
- **Protocol digest checked:** `6fd63521267bdbe200cae6a17a6f247cfd70d93ce79d5376533c9d20dd89b05b`
  (differed at spawn HEAD `ad535d7`; fast-forwarded to `ce70355` first, then re-checked — matched)
- **Cards:** `IMPL-26`, `IMPL-42`, `IMPL-50`, `IMPL-72`
- **Repository changes made:** **none.** `git status --porcelain` empty; no commit beyond the base.

## Outcome in one line

Every bullet the verification recorded unmet for these four cards is a **stale literal or a
prohibition overtaken by a landed operator decision**, and the substantive half of `IMPL-42` —
the only one of the four that had real implementable work left — **was already landed and repaired
by the integrator at my own base commit `ce70355`**. Forcing any of the four green would have meant
deleting delivered sibling work or lowering a ceiling below its own live maximum. I proved each with
a measurement and changed nothing.

## Every number here was re-derived at `ce70355`, not carried

Live re-measure with the fixture's own helpers (`invocation_bytes()` over `families.json`):

| family | live maximum | recorded `measured_max_bytes` | recorded skill | ceiling |
|---|---|---|---|---|
| review | 144,350 (`redo-code-review`) | 144,350 | `redo-code-review` | 214,000 |
| delivery | 169,069 (`start-impl`) | 169,069 | `start-impl` | 255,000 |
| experience | 134,722 (`conversion-review`) | 134,722 | `conversion-review` | 154,000 |
| design | 51,416 (`design-prototype`) | 51,416 | `design-prototype` | 57,000 |
| memory | 90,363 (`vault-review`) | 90,363 | `vault-review` | 123,000 |

`IMPL-72`'s source `Read how`, re-run verbatim at `ce70355`: `[]`.

`IMPL-42`'s card `Read how`, re-run verbatim at `ce70355`, exit 0: `(4, 608002, 303528, 255000)`.
The fixture's `mandated_delivery_round` records `chain_length 4`, `mandatory_path_bytes 608002`,
`distinct_bytes 303528` — equal to the reader's first three elements, and equal to
`mandated_delivery_round()`'s live derivation.

Every `flow_speed_remeasurement.current_measured_max_bytes` equals its family's live maximum, and
every `component_deltas` map sums to its `delta_bytes` (checked by hand: review 28,522;
delivery 41,478 including the −4,771 hand-over term; experience 9,866; memory 14,168; design 0).

Commits named below were read from git and each resolves (`git log -1 --format='%H %s'`):
`1e60b2bee90e9e2076fd96d5dc21539f2aa23ba1`, `18ede8501051bc4cf1333aa3988a125d5ec6338d`,
`3d8e8bf41315e982275491d0a9783c9a8934fe39`, `86969a2fed8d4dbc4393bc958174ccda9fea29f0`,
`710ceca994d0dc6306545db5d4f757a35794c357`.

---

## IMPL-26 — Give `review-cycle` a derived scheduling step

**Verification's unmet bullet:** #4 — "`python3 tools/skill_payload_budget.py` exits 0 and
`TARGET_EXEMPTIONS` is unchanged — `review-cycle/SKILL.md` remains at or below 33,000 B."
Measured 33,017 B at the delivered tree.

**Re-measured at `ce70355`:**

- `python3 tools/skill_payload_budget.py` → **exit 0**, `review-cycle 33254 B ok`, no non-exempt
  skill over target.
- `TARGET_EXEMPTIONS` **unchanged**: `git diff` of `86969a2:tools/skill_payload_budget.py` against
  the live file changes `TARGET_BYTES = 33_000` → `37_000` plus its derivation comment, and touches
  the exemptions dict nowhere. One entry, `design-prototype`, still 43,942 B — still above 37,000,
  so it is not stale.
- `review-cycle/SKILL.md` = **33,254 B**, i.e. 254 B above the bullet's literal.
- Verbatim card reader → `['## Scheduling the next invocations']` (value at emission `[]`). MET.
- `python3 -m unittest tests.test_review_cycle_change_brief_contract` → `Ran 40 tests`, `OK`.
- The three scheduling reasons are present and distinct: `review-cycle/SKILL.md:190-191` plus
  `references/review-cycle-scheduling.md:65-67` (one table row per reason) and `:74-76`
  (a worked three-row schedule carrying all three).

**Why the literal is stale, and why the card is not its cause.** Byte counts read from git:

| tree | `review-cycle/SKILL.md` |
|---|---|
| `86969a2` (guide-time HEAD) | 32,972 B |
| `1e60b2b~1` (immediately before the card) | 32,968 B |
| `1e60b2b` (**the card's own commit**) | **32,964 B** |
| `ce70355` (my base) | 33,254 B |

The card *shrank* the file by 4 B, which is exactly what its own edge case demanded
("byte count after this card is not greater than before it"). Every byte above 33,000 was added by
four later sibling commits, none of them this card:
`d9cd03f [IMPL-36]`, `71c5911 [IMPL-43]`, `c964fbb` (restore two rule phrases earlier cards
compressed away) and `bd95d03 [IMPL-7..IMPL-10]`.

**The 33,000 B literal is superseded by a landed operator decision.**
`docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01` measured that the
33,000 B target was dropping planned work — four delivery skills within 13 B of it, four implemented
cards reverted for size alone — and named *this card by ID* as a second-order casualty ("`IMPL-26`
(`remains only` → `is only`, which pulled a contradiction regex's 80-character window onto the
negated sentence it requires)"). The decision is closed `landed` in
`docs/audits/operator-decisions-20260903-0839.md` line 18, delivered at
`18ede8501051bc4cf1333aa3988a125d5ec6338d`, target raised to **37,000 B** by the repository's own
recorded rule.

**Why I changed nothing.** Trimming 254 B out of `review-cycle/SKILL.md` would delete delivered
`IMPL-36`/`IMPL-43` work, or re-compress the two rule phrases `c964fbb` restored — which is the
precise harm `OP-01` was filed to stop and which it records as already having broken guards three
times this round. The bullet's *intent* — the card must not fund its own heading by growing the file
or by buying an exemption — is satisfied at the card's own commit and still satisfied at `ce70355`.

**Disposition:** superseded literal, proved, unchanged.

---

## IMPL-42 — Replace the context budget's rationale with the mandated round's reading

**Verification's unmet bullets:** #1, #2 (the fixture half never landed — `b75bee0` touched only
`tests/test_skill_behaviour.py`), #3 inert (the guard self-skipped), and #4's ceiling half
(recorded 255,000, DoD names 137,000).

**Re-measured at `ce70355` — bullets 1, 2 and 3 are now MET, landed by an earlier repair wave and
corrected by the integrator at my own base commit:**

1. `what_is_measured` no longer contains "nobody invokes three skills at once". It now reads
   "The ceiling applies per invocation, not to the family sum. It is not that a round reads only one
   skill: `review-cycle`'s `### delivery` chain mandates impl-guide -> start-impl -> impl-verify ->
   outcome-review, and those four are forced into separate sessions, so a delivery round's mandatory
   reading is a real, larger figure. It is recorded under `mandated_delivery_round` …". **MET.**
2. The top-level `mandated_delivery_round` key exists and carries `chain`, `chain_length: 4`,
   `mandatory_path_bytes: 608002`, `distinct_bytes: 303528` and a `no_ceiling_applies` paragraph
   that states in words that no ceiling applies and that no test may turn it into one. **MET.**
3. The guard is **live, not skipped**: `python3 -m unittest tests.test_skill_behaviour` →
   `Ran 261 tests`, `OK` — **zero skips**, where the verification measured `OK (skipped=1)` and the
   skip *was* this guard. **MET, and measured red under mutation (below).**
4. `test_every_family_has_a_recorded_ceiling`, `test_no_invocation_exceeds_its_family_ceiling` and
   `test_the_recorded_family_maximum_matches_a_live_remeasure` all pass. The
   `families.delivery.ceiling_bytes is still 137000` half is **superseded**: it is 255,000 B, moved
   by `3d8e8bf41315e982275491d0a9783c9a8934fe39` under
   `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01`, closed
   `landed` in `docs/audits/operator-decisions-20260904-0055.md` line 31. The card's own step 4
   ("Add no ceiling, no enforcement and no new gate") means the ceiling was never this card's to
   hold; the figure appeared in its DoD as a fact about the tree, and the tree moved by decision.
5. `B0_CONTEXT_REMEASUREMENT_HISTORY` untouched — `test_retained_b0_b2_history_rejects_coordinated_predecessor_rewrite`
   and its siblings are green in the 261-test run.

**Disposition:** substantive half already landed and repaired at base; ceiling literal superseded;
unchanged by me.

---

## IMPL-50 — Stop loading the whole session index, check its freshness first

**Verification's unmet bullet:** #6's "no ceiling rises" clause — the `memory` ceiling went
85,000 → 94,000 (`bba79df`) → 123,000 (`3d8e8bf`), and the verifier attributed the first move to
this card, whose step 1 grows `brain-memory/SKILL.md`.

**Re-measured at `ce70355`:**

- `python3 tools/skill_payload_budget.py` → **exit 0**. ✔
- `memory` family maximum matches a live re-measure: recorded 90,363 B, live 90,363 B
  (`vault-review`). ✔
- `python3 -m unittest tests.test_memory_curate_terminal_gate` → `Ran 17 tests`, `OK`. ✔
- Content bullets 1–5 still hold at this tree: `brain-memory/SKILL.md` carries
  "Never load `AI/Sessions/__index.md` whole" (1 hit), "gap of 25 notes or more" (**exactly 1** hit,
  the once-stated threshold), "Supersession is read in both directions" (1 hit); `memory-curate/SKILL.md`
  carries "The deterministic refresh is separately runnable" (1 hit). ✔

**The "no ceiling rises" clause is both superseded and no longer formally available.**
The raise is the landed operator decision `3d8e8bf` /
`operator-findings-20260903-1121#OP-01` / `operator-decisions-20260904-0055.md` line 31, whose
recorded ground is that "adding capability outranks holding this budget" — the memory family had
5.0% headroom against a 10% rule.

I measured what restoring the old ceiling would actually do (mutation **M4** below): setting
`memory.ceiling_bytes` back to 85,000 reddens **7 tests**, including
`test_no_invocation_exceeds_its_family_ceiling` — because the live memory maximum is 90,363 B, i.e.
**above** the pre-raise ceiling. The bullet cannot be satisfied by lowering the ceiling; it could
only be satisfied by deleting the card's own delivered `brain-memory/SKILL.md` content. The
fixture's own `on_failure` text forbids the first move by name: "A ceiling is a pinned constant, not
a knob this test derives: moving one is an operator decision argued and recorded outside a red run,
never a way to make the red run green."

**Disposition:** overtaken prohibition, proved by measurement, unchanged.

---

## IMPL-72 — Re-record the four drifted context-budget maxima

**Verification's unmet bullets:** #4 ("No `ceiling_bytes` value differs from `HEAD`" — four moved)
and #5 (the diff-shape clause — `latest_remeasurement_rationale` and `on_failure` also changed).

**These two prohibitions were explicitly reconciled by the operator before I ran.**
`docs/audits/operator-decisions-20260904-0055.md`, section "`IMPL-72`'s prohibitions were overtaken
— `IMPL-27`": "The ceilings were raised deliberately, by the operator decision closed `landed` above
at `3d8e8bf`, so `IMPL-72`'s zero-ceilings-moved prohibition was **overtaken by a later decision**,
not broken by its implementer. Its DoD is re-derived against the post-raise fixture: what `IMPL-72`
can still be held to is that the flow-speed receipt is the live receipt for every family, that each
family's recorded maximum equals a live re-measure, and that no receipt derives a ceiling in either
direction." That record also states it does **not** close the card `verified`.

**I re-measured all three re-derived holdings at `ce70355` rather than carrying the decision's
`23ecfdf` reading:**

1. *The flow-speed receipt is the live receipt for every family* — each family's
   `flow_speed_remeasurement.current_measured_max_bytes` equals its `measured_max_bytes` equals its
   live `invocation_bytes()` maximum (table above), and
   `test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family` is green and measured
   falsifiable (M3, M6). ✔
2. *Each family's recorded maximum equals a live re-measure* — the source `Read how` prints `[]`. ✔
3. *No receipt derives a ceiling in either direction* — `test_a_receipt_does_not_pin_its_family_ceiling`
   green, and measured falsifiable (M3, M6). `headroom_rule` is stated as a **floor**
   (`ceiling >= measured_max * (1 + fraction)`), and `test_restating_the_rule_as_an_equality_reddens_the_reader`
   is green and reddens under M4. ✔

`design` remains untouched at 51,416 B with its zero-delta receipt, exactly as the card required.

**Disposition:** overtaken prohibitions with an explicit operator reconciliation; the three
re-derived holdings re-measured green at my base; unchanged.

---

## Measured falsifiability — mutation, run, restore

Every row below was applied to the shipped fixture in this worktree, measured by running
`python3 -m unittest tests.test_skill_behaviour.ContextCostTests`, then restored and verified
**byte-identical by SHA-256** against a pre-mutation copy
(`9021d7dcbfc8286113e063645b04aa5f148628029cd39f033923e24fb5e66093`). No prediction is recorded as a
measurement.

Baseline, unmutated: `Ran 43 tests`, `OK`, exit 0, reddened set empty.

| # | Product mutation (`tests/fixtures/skill-behaviour/context-budget.json`) | Measured reddened set | Restored byte-identical |
|---|---|---|---|
| M1 | `mandated_delivery_round.mandatory_path_bytes` 608002 → 469910 (the emission-era figure) | `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` (`FAILED (failures=1)`) | yes |
| M2 | `no_ceiling_applies`: blanked **only its first sentence**, leaving the rest | **none — `OK`, exit 0** (see below) | yes |
| M2b | `no_ceiling_applies`: **whole value** → three spaces | `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` (`failures=1`) | yes |
| M3 | `review.measured_max_bytes` 144350 → 115828 (pre-drift figure) | `test_the_recorded_family_maximum_matches_a_live_remeasure`, `test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`, `test_a_receipt_does_not_pin_its_family_ceiling` (`failures=7`) | yes |
| M4 | `memory.ceiling_bytes` 123000 → 85000 (the pre-raise ceiling `IMPL-50` bullet 6 would need) | `test_no_invocation_exceeds_its_family_ceiling`, `test_every_ceiling_clears_the_floor_its_own_headroom_rule_states`, `test_a_family_below_the_headroom_rule_carries_a_recorded_acknowledgement`, `test_a_lowered_ceiling_is_legal_but_one_at_the_maximum_is_not`, `test_every_family_has_a_recorded_ceiling`, `test_restating_the_rule_as_an_equality_reddens_the_reader`, `test_the_fixture_provenance_resolves_and_tracks_its_own_ceilings` (`failures=6, errors=1`) | yes |
| M5 | `mandated_delivery_round.chain_length` 4 → 3 | `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` (`failures=1`) | yes |
| M6 | `memory.flow_speed_remeasurement.component_deltas["vault-review/SKILL.md"]` 3055 → 3056 without moving `delta_bytes` | `test_a_receipt_does_not_pin_its_family_ceiling`, `test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic` (`failures=6`) | yes |

**M2 is a green control and is recorded as one, not hidden.** It is my own mutation that was wrong,
not a hole in the guard: I replaced only the opening sentence of `no_ceiling_applies` and left 500
further characters behind, so the value never became blank and the guard correctly stayed silent.
M2b applies the mutation the bullet actually describes — the whole value blanked — and it reddens.
The verification's probe `P42-3` predicted this redden against a *synthetic inserted* record; M2b is
the first measurement of it against the **shipped** record, which is what bullet 3 needed once the
guard stopped skipping.

## Checks run (each once, at `ce70355`)

| Command | Result |
|---|---|
| `python3 -m unittest tests.test_skill_behaviour` | exit 0, `Ran 261 tests in 12.331s`, `OK` (no skips) |
| `python3 -m unittest tests.test_memory_curate_terminal_gate` | exit 0, `Ran 17 tests`, `OK` |
| `python3 -m unittest tests.test_review_cycle_change_brief_contract` | exit 0, `Ran 40 tests`, `OK` |
| `python3 tools/skill_payload_budget.py` | exit 0 |
| `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` | run once per mutation state above; unmutated baseline `Ran 43 tests`, `OK` |

Not run, per the brief: `tools/concurrent_test_run.py` and the coverage floors.
Known-red at base and untouched: `tests.test_report_content_contract`,
`tests.test_gate_reader_scope_contract` — operator decisions, no baseline widened.

## Deviations from plan

1. **No repository change and therefore no new commit.** The workstream was framed as re-recording a
   fixture over bytes earlier waves moved. That re-record had already landed and been corrected by
   the integrator at my own base commit `ce70355`, and the four cards' remaining unmet bullets are
   all superseded literals or overtaken prohibitions. Final HEAD is the base,
   `ce703557f6d142b9678315ae1e88bb32d864f2f1`; `git status --porcelain` is empty.
2. **The digest check failed at spawn and was recovered as the brief directs.** Spawn HEAD was
   `ad535d725f7b1cf7d554490ba93410717676c511`, a clean ancestor; `git merge --ff-only ce70355`
   fast-forwarded, and the protocol digest then matched. No reset, no force, no fetch.
3. **A green control is recorded rather than dropped (M2).** The bar for this round is a measured
   reddened set, so a mutation that reddened nothing is reported as what it is, with the corrected
   mutation (M2b) beside it.
