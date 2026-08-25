# Outcome Review — outcome review of the delivery-authoring-waste findings

## Review moment
- **Date:** 2026-08-25 17:40:46
- **Branch:** main
- **Commit:** `6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a` — docs: verify the EFF repair round independently [IMPL-01..IMPL-04]. Every reading below was taken at this commit and re-confirmed **identical** at `1904b0697657adde5eb4de27e6ad0511fdfeccdc` — docs: re-measure the cutover-and-speed EFF observables [EFF-01] — which is the tree this report is committed into.
- **Source report:** `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md`
- **Closing report:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`
- **Guide:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`, read from the closing report's `## Handoff` `Source:` field, which names exactly one guide, so no disambiguation was needed. That guide's `IMPL-04` cites this source report's `EFF-01` as its sole `**Source:**`.
- **Findings:** 1 in source — 1 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** outcome measurement / final — `required_reasoning_tier` is the maximum of the `standard/promoted` floor and the strongest closing rung. The closing report's strongest implementing rung is `claude-opus-5` / `xhigh` (its two `high` cards); this measurement matches it. Both coordinates are read from this run's own harness records rather than asserted: model `claude-opus-5` from the `message.model` field and effort `xhigh` from the top-level `effort` field of the first assistant record of `agent-ac205d3817344db2d.jsonl` (`2026-08-25T15:30:47.348Z`). Never `economy`.
- **Protected admission:** `task_class=outcome measurement`; `route=fresh no-history sub-agent, primary checkout, read-only`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=claude-opus-5/xhigh`; `start_profile=promoted`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=primary checkout, no mutation, no managed worktree allocated`; `expected_base=882508dab416c43ccc76686bfa3bd348bf3d8357`; `started_head=6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a`; `recovered_head=6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a`; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a`; `head_tree=index_tree`; `staged_paths=0`; `tracked_worktree_diff=0`; `untracked_paths=0`; `no_history_run_id=ac205d3817344db2d`; `no_history_semantic_inputs=the worker-execution protocol transported verbatim (digest \`8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c\`, recomputed from the resolved toolkit and matched), the untrusted-content rule, and the two ordered artifact paths above — nothing from the implementing or verifying session`; `mechanical_launch_envelope=parent session fbdceea4-0b80-457d-b64b-fb9988ee5328 launched this run at 2026-08-25T15:30:44.931Z; recovery contract carried verbatim; no fallback, no escalation`; `writer_terminal_evidence=the writer of the one commit above the expected base is the round-3 verifier ac292891e7e96ba6d, whose last transcript record is 2026-08-25T15:30:44.853Z — strictly before this admission's 2026-08-25T15:30:44.931Z — and duplicate-free; its commit is timestamped 2026-08-25T17:30:03+02:00`; `execution_owner=execution:ac205d3817344db2d`; `verdict_owner=verdict:ac205d3817344db2d`; `fallback=none`; `escalation=none`.
- **Base deviation, stated rather than smoothed:** `started_head` is **not** equal to `expected_base` and is **not** its ancestor — it is its direct descendant by exactly one commit, on a linear history with a clean tree. The recovery contract's stop conditions are divergence and dirtiness; neither holds, so this run proceeded and performed no fast-forward, reset or checkout. The delta is fully enumerated: `git diff --name-status 882508da HEAD` is a single addition, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-verify-report-20260825-1701.md`, the independent verification of the very cards under measurement. That addition is **not inert** for this measurement — the observable counts report subjects, and a newly added report is a new subject — so the attributable delta is separated arithmetically in `## Measurements` rather than absorbed. A concurrent sibling outcome review (`ada57378226ee0ca3`, launched `2026-08-25T15:30:47.552Z`) ran alongside this one; cleanliness was judged over this run's own paths, as the brief directs, and no file of that sibling was read or written here. **HEAD advanced once mid-run**, from `6a21d80…` to `1904b06…`, when that sibling committed its own report while this one was staged. Every reading was re-taken at the new HEAD and is identical to the value recorded at `6a21d80…`, so no reading below straddles the two commits; the re-measurement and the reason it could not move are in `## Measurements`.
- **Routing receipt:** source `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md` plus the closing report named above; open set `94 / 761` re-derived here by `python3 references/finding_guard.py check --root . --base HEAD` (exit 0, `730 artifacts in scope, 730 Git-visible, 0 changed since the base`), with this source report's single ref absent from it. Route: fresh no-history sub-agent outcome measurement, authority `final`, capability `outcome measurement`, rung `claude-opus-5`/`xhigh`. Expected base `882508dab416c43ccc76686bfa3bd348bf3d8357`; started HEAD one commit above it, tree clean, deviation enumerated in the line above. Workspace: the primary checkout, read-only — every reading is a Git query, a `grep`, or an in-process import of the live contract module; no repository file was modified and no managed worktree was allocated. Execution owner and verdict owner are the same fresh protected reviewer, which the direct-admission route permits; neither is a writer. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported and read from this run's own transcript: input 152, cache-creation 283,234, cache-read 7,874,027, output 22,145. Money `unavailable` to this session; never estimated. Wall clock — admission `2026-08-25T15:30:44.931Z`; the heaviest readings are the in-process contract-module imports, the longest single one being the six published-reading guards at 32.3 s; whole review ≈ 10 min. **Every timing here is contended** (`uptime` recorded at both ends): the 1-minute load average read 7.94 at the first reading and 17.41 at the last, so no wall clock is offered as a quiet measurement and every judgement below rests on a contention-independent count, exit code or set difference instead. Coordination — 0 sub-agent launches, 0 handoffs, 0 retries, 0 managed batches, 0 refusals. Of 33 `tool_use` records, 3 match the delivery-authoring log predicate: one is a single blocking capture-then-read of a redirect file after a completed foreground command, and two are this review's own measurement scripts whose Python source contains the literal `'.log'`. **Genuine busy-wait polls: 0 of 33.** This run backgrounded no command — corroborating, from a third independent agent, the `OP-02` effect the source report measured. **Prompt/context bytes**, live-derived at this commit from `invocation_bytes()` and the recorded ceilings: `delivery` **122,274 B** (ceiling 137,000 B), `review` **110,112 B** (124,000 B), `experience` **124,221 B** (144,000 B), `memory` **75,523 B** (85,000 B), `design` **51,416 B** (57,000 B). This review changes no mandatory invocation path — it adds one report under `docs/audits/` — so its own delta is **0 B** in every family.

## Measurable set

The source report emits exactly one finding, `EFF-01`. It is closed: `python3 references/finding_guard.py open --root .` lists 94 open refs and none of them is this report's. One measured, zero excluded — the two counts reconcile against the source report's own single-row `## Findings` table.

| Finding | Card claiming it | Outcome |
|---|---|---|
| `EFF-01` | guide `IMPL-04` | `verified` |

**One reconciliation the arguments require.** The path supplied as the closing report is the round's **implementation** report, whose own `## Handoff` `State:` is `implemented` — not a closure. Closure of `EFF-01` rests on two independent facts read here rather than assumed: the ref is absent from the open set, and the independent verification report `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-verify-report-20260825-1701.md` records `IMPL-04` as `verified`. That verification is the single commit by which this checkout stands above the expected base. The implementation report was used only for what the procedure asks of it — the guide path in its `Source:` field and the card that claimed the finding; **no value below is taken from it, from the guide, from the card's DoD, or from the verification report.** Every number in `## Measurements` was produced by a command run now.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md#EFF-01` | achieved | the source finding carries an admissible expected effect | `inadmissible` | **admissible** — a re-emitted pair reading gated `2 of 171 post-rule field carrier(s) are asserted per subject (boundary 04e8387)` and, separately, `ungated post-rule corpus: 180 report(s), 171 field carrier(s) (floor 8: holds), 167 resolving tier row(s) (floor 16: holds)` | the recorded one-liner, then this skill's admissibility check against the re-emitted reading, then the two published commands, then independent blinding of each parser |

This table is not parsed by the lossless checker and mints no identity. The single row is `achieved`, so it carries nothing forward and emits no `EFF-nn`.

### EFF-01 — achieved

**What the row asked for.** The recorded `Read how` has two clauses: read the gated subject count with the recorded one-liner, and *confirm the recorded value is that quantity rather than the ungated one*, against **a re-emitted row**. The second clause is what fixes the subject of the check. `EFF-01`'s own recommendation is explicit that `OP-03` must never be edited in place, so "the source finding carries an admissible expected effect" cannot mean the frozen `OP-03` row was corrected — it means an admissible re-emission of that observable exists. Both closed rows were confirmed byte-unchanged before anything else was judged: `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md` is touched by exactly one commit (`022b020`) and `…-20260825-1418.md` by exactly one (`96c93dc`), and `git diff <first-commit> HEAD -- <path>` is empty for both. Nothing was retroactively edited.

**The recorded instrument, run verbatim.** The one-liner in the `Read how` cell returns `2`, exit 0.

**The re-emission, run as published.** The repair landed at `04e8387` in `tests/test_report_content_contract.py` as two module constants and two functions:

- `POST_RULE_GATED_READING_COMMAND` → `2 of 171 post-rule field carrier(s) are asserted per subject (boundary 04e8387)`, exit 0.
- `POST_RULE_FLOOR_READING_COMMAND` → `ungated post-rule corpus: 180 report(s), 171 field carrier(s) (floor 8: holds), 167 resolving tier row(s) (floor 16: holds)`, exit 0.

The gated reading's leading `2` equals the recorded one-liner's `2` exactly. That agreement is the second clause of the `Read how` discharged directly: the re-emitted reading records the **gated** quantity, not the ungated one — the ungated numbers are `180 / 171 / 167` and appear only in the separate floor reading.

**Admissibility, judged against the rubric rather than asserted.** `references/review-lifecycle.md` requires that a third party with repository access can follow `Read how`, get a comparable value, and decide from the two alone. The pair satisfies it, and none of the four forbidden shapes applies:

- *Absolute line range* — no; each reading is a function call re-derived from the tree.
- *One spelling of a call* — no; `post_rule_gated_reading()` composes through `tier_field_reports()`, the same derivation the live assertion uses, and the guard `test_the_gated_reading_reports_the_set_the_assertion_narrows_to` re-derives `narrow_to_unsettled(post, settled_report_paths())` independently rather than pinning a spelling.
- *A whole-graph count that moves with other work* — this is the shape that needed the most care, and it is the one the re-emission actually repairs. The bare one-liner inside `EFF-01`'s own `Read how` prints `2` with no denominator and no boundary, and that number **does** move with unrelated work: it rose from `1` to `2` across the single commit this checkout stands above its expected base. The **published** reading is not bare. It carries its own denominator and its own boundary, so the decision "is the sweep narrowed" is the internal comparison `2 of 171` — self-normalising against corpus growth, and reading `171 of 171` if the gate were ever removed. A third party decides from one command with no external baseline. The subject set is also far narrower than "the graph": `REPORT_ROLE_NAME` is `-(?:impl-report|verify-report)-\d{8}-\d{4}\.md$`, so only delivery reports enter the corpus at all. That was confirmed live rather than read off the regex — the sibling outcome review committed at `1904b06` is an audit report, and adding it moved no count anywhere.
- *A literal pipe in a cell* — no.

The locus is mutable and post-emission, as the contract requires: a live test module re-derived on every run, not a committed lifecycle artifact.

**One wording difference, named rather than glossed.** The recommendation asked for the ungated count and both floors "retained as a second, separate **row**"; what was delivered is a second, separate *published reading* rather than a Markdown row. I judge this satisfies the recommendation and is the stronger artifact: the operative constraint was that the two never collapse into one number, which is exactly what `test_the_two_readings_are_two_values_and_are_never_collapsed` pins — the gated reading states no floor, the floor reading states both — and an executable reading can be re-run against a moving tree where a committed row cannot. The lifecycle rule that new expected effects need a mutable locus points the same way.

**The floors still fire under the gated reading — measured here, not inherited.** I blinded each parser myself in-process against the live assertion, and restored and re-read afterwards:

| Blinding | Gated reading | Floor reading | Live assertion |
|---|---|---|---|
| none (control) | `2 of 171` | `171 field carrier(s) (floor 8: holds), 167 resolving tier row(s) (floor 16: holds)` | passes |
| field parser `tier_field_block` → `None` | `0 of 0` | `0 field carrier(s) (floor 8: BREACHED), 0 resolving tier row(s) (floor 16: BREACHED)` | **fails** — `0 not greater than or equal to 8 … this guard is reading nothing` |
| resolution predicate `rows_resolving_a_tier` → `[]` | `2 of 171`, **unchanged** | `171 field carrier(s) (floor 8: holds), 0 resolving tier row(s) (floor 16: BREACHED)` | **fails** — `0 not greater than or equal to 16 … the check above is running on air` |
| restored | `2 of 171` | identical to control | passes |

The second blinding is the discriminating case and the reason this is evidence rather than ceremony: the gated reading is **unchanged** at `2 of 171` while floor 16 breaches anyway. That is only possible because both floors are asserted over the ungated corpus *before* the per-subject loop narrows — so the gate cannot silence the alarm, which is precisely the condition `EFF-01` attached to any repair. The control and restored readings are identical, so the blinding left no residue. Six published-reading guards run green in 32.3 s, exit 0.

**Base attribution, separated arithmetically.** Every count here is one higher than the same reading would give at the expected base, and the whole difference is the single added verification report. Excluding that one record from the live corpus reproduces the base values exactly: gated `1 of 170`, ungated `179 report(s), 170 field carrier(s), 166 resolving tier row(s)`. The added record is a field carrier, is unsettled under boundary `04e8387`, and contributes exactly one resolving tier row — so it moves every count by exactly `+1` and nothing else moved. The two gated members are this round's own implementation and verification reports, which is the semantically correct answer: the reports a round adds are exactly the reports not yet validated under the current parser.

**Re-confirmed at the commit this report is committed into.** HEAD advanced mid-run when the concurrent sibling committed its own outcome review. Re-running all three readings at `1904b06` returns exactly what they returned at `6a21d80`: the one-liner `2`, the gated `2 of 171 … (boundary 04e8387)`, and the ungated `180 report(s), 171 field carrier(s) (floor 8: holds), 167 resolving tier row(s) (floor 16: holds)`. Nothing moved, and the reason is structural rather than lucky: the sibling's file is an audit report, and the corpus role admits only `-impl-report-` and `-verify-report-` names. This report will not perturb the reading either — which is a property worth recording, because it is what keeps the numerator interpretable between rounds.

**A caveat a future re-reader earns, which is not a defect.** The gated reading's absolute numerator tracks **delivery-report** growth — impl and verify reports only — and resets when the rule module changes. It is decidable anyway, because the reading carries its denominator and its boundary — but a future reader must compare `N` against `M` in the same reading, and must not treat a risen `N` alone as a regression. That is the very mistake `EFF-01` was emitted about, and the re-emission is what makes avoiding it possible from the reading itself.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| — | none excluded | the source report's single finding is closed on a `verified` card and was measured |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

No finding is emitted. The measurable set was non-empty and its single member classified `achieved`, so nothing carries forward. This is the `## Empty runs` "nothing needs repair" case, not an empty eligible set: the measurement was made, and this report is the record of the reading.

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No rows are emitted because no finding is. A finding with no admissible expected effect is a defect of the finding, per `references/review-lifecycle.md`; this round found none.

## Next step

`none`

## Handoff
- Source: `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`
- Scope: `none`
- State: `reviewed`
- Evidence: measured at `6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a`, one commit above the expected base `882508dab416c43ccc76686bfa3bd348bf3d8357` with the single-file delta enumerated and arithmetically attributed in `## Review moment` and `## Measurements`. `EFF-01`: the recorded one-liner returns `2`; `POST_RULE_GATED_READING_COMMAND` returns `2 of 171 post-rule field carrier(s) are asserted per subject (boundary 04e8387)` and `POST_RULE_FLOOR_READING_COMMAND` returns `ungated post-rule corpus: 180 report(s), 171 field carrier(s) (floor 8: holds), 167 resolving tier row(s) (floor 16: holds)`, both exit 0 and the gated numerator equal to the one-liner. Blinding `tier_field_block` breaches floor 8 and blinding `rows_resolving_a_tier` breaches floor 16 while the gated reading stays `2 of 171`; control and restored readings identical. `python3 -m unittest tests.test_report_content_contract.PostRuleSubjectReadingTests` exit 0 (`Ran 6 tests`, `OK`); the three guard classes together `Ran 20 tests … OK`. `python3 references/finding_guard.py check --root . --base HEAD` exit 0, `94 open`. Both closed reports byte-unchanged since their single commits. All three readings re-confirmed identical at `1904b0697657adde5eb4de27e6ad0511fdfeccdc` after HEAD advanced mid-run
- Next: `none`
