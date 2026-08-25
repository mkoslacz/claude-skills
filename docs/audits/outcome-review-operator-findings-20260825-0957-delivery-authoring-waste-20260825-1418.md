# Outcome Review — operator findings, delivery authoring waste

## Review moment
- **Date:** 2026-08-25 14:18:49
- **Branch:** main
- **Commit:** `729f30136ee4d5e9ca063059219f9f340c941a1e` — docs: measure the cutover-and-speed effects [EFF-01..EFF-03]
- **Source report:** `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-verify-report-20260825-1325.md`
- **Guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`, read from the closing report's `## Handoff` `Source:` field. That field names one guide and one implementation report, so no disambiguation was needed. The guide's own `**Source:**` header names this source report as one of its two inputs, and its cards `IMPL-03`, `IMPL-04` and `IMPL-05` each cite exactly one of this report's three findings.
- **Findings:** 3 in source — 3 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** outcome measurement / final — `required_reasoning_tier` is the maximum of the `standard/promoted` floor and the strongest closing rung. The closing report resolved `claude-opus-5` / `xhigh`; this measurement matches it. Both coordinates are read from this run's own harness records rather than asserted: model `claude-opus-5` from the `message.model` field and effort `xhigh` from the top-level `effort` field of the first assistant record of `agent-a8afa25be8c3cbac3.jsonl` (`2026-08-25T12:08:59.218Z`). Never `economy`.
- **Protected admission:** `task_class=outcome measurement`; `route=fresh no-history sub-agent, primary checkout, read-only`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=claude-opus-5/xhigh`; `start_profile=promoted`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=primary checkout, no mutation, no managed probe`; `expected_base=7fa7553f1cac520a6ef53aafe6f2c84295acf418`; `started_head=729f30136ee4d5e9ca063059219f9f340c941a1e`; `recovered_head=729f30136ee4d5e9ca063059219f9f340c941a1e`; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=729f30136ee4d5e9ca063059219f9f340c941a1e`; `head_tree=index_tree=17622fe0ed8d3bab93b8d67c798df7db403cafbc`; `staged_paths=0`; `tracked_worktree_diff=0`; `untracked_paths=0`; `no_history_run_id=a8afa25be8c3cbac3`; `no_history_semantic_inputs=the worker-execution protocol transported verbatim (digest \`8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c\`, recomputed from the resolved toolkit and matched), the untrusted-content rule, and the two ordered artifact paths above — nothing from the implementing or verifying session`; `mechanical_launch_envelope=parent session fbdceea4-0b80-457d-b64b-fb9988ee5328 launched this run at 2026-08-25T12:08:56.533Z; recovery contract carried verbatim; no fallback, no escalation`; `writer_terminal_evidence=the writer producing the expected base is the round-2 verifier a460aec6bc514d967, terminal \`complete\` at 2026-08-25T11:43:33.066Z, strictly before this admission and duplicate-free; the one commit above that base was written by the sibling outcome reviewer a2d833aa260b4b3af, terminal \`complete\` at 2026-08-25T12:08:56.478Z, also strictly before this admission`; `execution_owner=execution:a8afa25be8c3cbac3`; `verdict_owner=verdict:a8afa25be8c3cbac3`; `fallback=none`; `escalation=none`.
- **Base deviation, stated rather than smoothed:** `started_head` is **not** equal to `expected_base` and is **not** its ancestor — it is its direct descendant by exactly one commit, on a linear history with a clean tree. The recovery contract's stop conditions are divergence and dirtiness; neither holds, so this run proceeded, and it performed no fast-forward, reset or checkout. The delta is fully enumerated: `git diff --stat 7fa7553 HEAD` is `1 file changed, 170 insertions(+)`, the single added file being `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`, the sibling outcome review of a **different** source report. That addition is not inert for `OP-03`, whose observable counts tracked Markdown, so `OP-03` is measured at both commits below and the attributable delta is separated rather than absorbed.
- **Routing receipt:** source `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md` plus the closing report named above; open set `97 / 760` re-derived here by `python3 references/finding_guard.py check --root . --base HEAD`, with none of this source report's three refs in it. Route: fresh no-history sub-agent outcome measurement, authority `final`, capability `outcome measurement`, rung `claude-opus-5`/`xhigh`. Expected base `7fa7553f1cac520a6ef53aafe6f2c84295acf418`; started HEAD one commit above it, tree clean, deviation enumerated in the line above. Workspace: the primary checkout, read-only — every reading is a Git query, a `grep`, or an in-process import of a test module, no repository file was modified and no managed probe was allocated. Execution owner and verdict owner are the same fresh protected reviewer, which the direct-admission route permits; neither is a writer. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported token and spend totals are `unavailable` to this session; retained local counts: 50 `tool_use` records at the time of the transcript reading, of which 3 matched the `OP-02` log-read predicate (6.0%) and **all three are false positives of that predicate**, being this review's own measurement scripts whose source text contains the literal `.log`. The genuine log-poll count for this run is **0 of 50**, and this run backgrounded no command. Wall clock — admission `2026-08-25T12:08:56.533Z`; no reading here took longer than a few seconds, the heaviest being the two in-process corpus imports; whole review ≈ 12 min. **Every timing here is contended** (`uptime` recorded at both ends): the 1-minute load average read 22.73 at the first reading and 18.28 at the last, so no wall clock is offered as a quiet measurement and every judgement below rests on a contention-independent count instead. Coordination — 0 sub-agent launches, 0 handoffs, 0 retries, 0 managed probe batches, 0 refusals. **Prompt/context bytes**, live-derived at this commit from `invocation_bytes()` and the recorded ceilings: `delivery` **122,274 B** (ceiling 137,000 B), `review` **110,112 B** (124,000 B), `experience` **124,221 B** (144,000 B), `memory` **75,523 B** (85,000 B), `design` **51,416 B** (57,000 B). This review changes no mandatory invocation path — it adds one report under `docs/audits/` — so its own delta is **0 B** in every family.

## Measurable set

All three of the source report's findings are closed: none of `OP-01`, `OP-02` or `OP-03` appears in
`python3 references/finding_guard.py open --root .`, which lists 97 open refs and none from this
report. Three measured, zero excluded — the two counts reconcile against the source report's own
three-row `## Findings` table.

The cards that claimed them, with the outcome the closing report gave each:

| Finding | Card claiming it | Outcome in the closing report |
|---|---|---|
| `OP-01` | IV guide `IMPL-03` | `verified` |
| `OP-02` | IV guide `IMPL-04` | `verified` |
| `OP-03` | IV guide `IMPL-05` | `verified` |

No card is `partial`, `failed`, `blocked` or `not checked`, and the source report carries no
`## Finding decisions`, so nothing is excluded on any of the named grounds.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-01` | achieved | statements of the `—` green-control form in the two delivery skills | `0` in both | `1` in both — `impl-verify/SKILL.md:1`, `start-impl/SKILL.md:1` | `grep -c 'green control' impl-verify/SKILL.md start-impl/SKILL.md` |
| `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-02` | achieved | share of a launched delivery agent's tool calls that only re-read a log, and the median gap between them | `267 of 406` = 65%, median gap `4.6 s` | like-for-like post-fix verifier `21 of 102` = **20.6%**, median gap **`69.3 s`** | parse the agent's own transcript, count `tool_use` records whose Bash command matches a read of a `*.log`, divide by all `tool_use` records, take the inter-arrival median |
| `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-03` | C | records the corpus helper sweeps, against the post-rule subjects one rule asserts over and the reports a round adds | `837` swept, `176` asserted, for `1` new report | recorded commands read `842` swept and `178` asserted — **both higher**; the quantity the observable names reads **`2`** | the two recorded `python3 -c` one-liners, plus this skill's admissibility check |

This table is not parsed by the lossless checker and mints no identity. `OP-03` is the only row
carrying forward, as `EFF-01` below; `OP-01` and `OP-02` are `achieved` and carry nothing.

### OP-01 — achieved

The recorded command, run verbatim at this commit, returns `impl-verify/SKILL.md:1` and
`start-impl/SKILL.md:1` against an emission of `0` in both. The count is not the whole reading, so
both matches were opened and read: each is a statement of the `—` form, placed in the probe-table
caption beside the rules that were already there, which is exactly where the finding asked for it.

`impl-verify/SKILL.md:413-414` reads: "A declared green control writes `—` alone: an empty set has
no members to name, and a count is not one." `start-impl/SKILL.md:381-383` reads: "A declared green
control writes `—` in `Reddened`, alone: the set difference is empty, so there are no test names to
list, and a cell adding prose or a count beside the marker is read as neither a named member nor an
empty set, and fails."

Both sit immediately after the sentence forbidding the spec's `predicted_reddened_tests` in that
cell, so an author reading the caption for the column rules now reaches the `—` rule in the same
pass. The two independent actors the finding recorded — the orchestrator writing `PROBE-02` and the
cutover round's fresh verifier — each failed by writing prose into the cell; both spellings they
produced are now explicitly named as failures by the `start-impl` sentence.

### OP-02 — achieved

This is the row measurable only on an agent launched after the fix, and this review is one.

**The predicate was validated against the emission before anything was compared.** The emission
subject is `agent-ad25e9504f33872af.jsonl`, the pre-fix cutover verifier: it ran
`2026-08-25T06:49:47.766Z` → `07:55:15.316Z` UTC, finishing two minutes before the source report's
`09:57:59 +0200` stamp, and its brief is a worker-protocol launch of the same shape. Run over that
transcript's **complete** record set this review's parser reads `329 of 466` = 70.6%, median gap
4.7 s — not the recorded `267 of 406`. Truncating to the first 406 `tool_use` records reconciles it:
in that window the parser reads **272 of 406** with a median gap of **4.6 s**, the emission's median
exactly, and 236 gaps under 10 s against the emission's 231. The recorded `267` falls at total index
401. So the emission was a mid-run reading of a still-running agent, and this parser agrees with the
emission author's to within 5 records out of 272 with an identical median. The same check on the
closing report's own quoted reading is consistent in the same direction: that report recorded
`15 of 87` "at the time of the transcript reading" and a 69.3 s median, while the complete
transcript reads `21 of 102` with a median of **69.3 s** — identical median, larger counts.

**Post-fix corpus.** `IMPL-04` landed at `79df9c1`, `2026-08-25T12:32:07+02:00` = `10:32:07Z`.
Exactly three launched agents exist after that instant, and the boundary is clean — the newest
pre-fix agent launched at `10:21:07Z`:

| Agent | Role | Launched (UTC) | Log reads / tool calls | Share | Median gap | Gaps under 10 s |
|---|---|---|---|---|---|---|
| `ad25e9504f33872af` | pre-fix fresh verifier (**emission subject**) | 06:49:47 | 329 / 466 | 70.6% | 4.7 s | 293 |
| — same, truncated to the emission's 406-call window | — | — | 272 / 406 | 67.0% | **4.6 s** | 236 |
| `a460aec6bc514d967` | **post-fix fresh verifier** (like-for-like) | 11:00:56 | **21 / 102** | **20.6%** | **69.3 s** | **2** |
| `a2d833aa260b4b3af` | post-fix outcome reviewer | 11:45:17 | 4 / 71 | 5.6% | 57.2 s | 1 |
| `a8afa25be8c3cbac3` | post-fix outcome reviewer (**this run**) | 12:08:56 | 3 / 50 → **0 genuine** | **0%** | none | 0 |

The like-for-like comparator is `a460aec6bc514d967`: it is the only post-fix agent in the same role
as the emission subject — a fresh verifier of the same guide family — and it ran a comparable
workload, the full published gate block in both languages plus a managed probe batch. Against the
emission its share fell from 65% to **20.6%** and its median inter-arrival gap rose from **4.6 s to
69.3 s**, a 15x increase; gaps under 10 s fell from 231 to 2. A rising median gap is the signature
the fix predicts: a blocking `until` loop returns once when the job completes, where a busy-wait
returns every few seconds.

**Median gap is the reading relied on, and share is corroboration.** The host is contended and the
two other post-fix agents are weaker evidence because an outcome reviewer runs no multi-minute gate
and so has little to wait for — their low shares are consistent but near-vacuous. The median gap is
contention-independent in the right direction: host load lengthens a child's runtime, which under a
busy-wait produces *more* polls at the same tight cadence, not a longer gap. The emission itself
recorded this, noting the polling "scales with how slow the host is". So contention cannot
manufacture a 4.6 s → 69.3 s move; only a changed waiting strategy can.

**This run's own transcript, and a caveat the predicate earns.** Of 50 `tool_use` records, 3 match
the recorded predicate — and all 3 are false positives: they are this review's own measurement
scripts, whose Python source contains the literal `re.compile(r'\.log\b')`. Each was opened and
confirmed. This run backgrounded no command and polled no log, so its genuine figure is `0 of 50`.
The caveat is a property of the recorded `Read how`, which says "matches a read of a `*.log`" and in
practice matches any Bash command whose text merely mentions one. It is not enough to make the row
inadmissible — on both the emission subject and the post-fix verifier the matches are genuine polls,
as the 4.6 s cadence and the 69.3 s cadence respectively confirm — but a future re-reader measuring a
transcript that *discusses* logs will over-count, and should confirm matches as this review did.

One further imprecision, also not disqualifying: the recorded path
`~/.claude/projects/<slug>/subagents/workflows/<runId>/agent-*.jsonl` omits a `<sessionId>` segment
that is present on disk, where the real layout is
`~/.claude/projects/<slug>/<sessionId>/subagents/workflows/<runId>/agent-*.jsonl`. A glob resolves it
and the reading was obtained, so the row was read as written in every respect that changes the value.

The mechanism is present in both delivery skills, read here as supporting evidence rather than as the
observable: `impl-verify/SKILL.md:191-192` — "Background a run past the foreground bound; **block
once** — an `until` loop on a done marker — not repeated log reads: a poll is a model turn" — and
`start-impl/SKILL.md:197`, which names the 4-second cadence explicitly and says it "spends the
agent's budget, not the machine's". Neither file leaves an unqualified instruction to poll.

### OP-03 — class C, with the substance landed

The two recorded commands still run and still return numbers, so this is not `not read`. Run
verbatim at this commit they return **`842`** swept and **`178`** asserted, against an emission of
`837` and `176`. **Both moved up.** A third party following the rubric — comparing `Read how` output
to `Value at emission` and deciding from those two alone — would conclude the effect did not land and
that the sweep got slightly worse.

That conclusion would be wrong, and the reason is that the round's own change moved what the second
command points at. `tracked_report_corpus(TIER_RULE_COMMIT)` returns the **ungated** post-rule
corpus. The fix did not shrink that set and was never going to: it added a gate *on top* of it,
`narrow_to_unsettled(post, settled_report_paths())`, and deliberately left the ungated set in place
because the two floors read it. Composing the gate exactly as the live assertion at
`tests/test_report_content_contract.py:1088` does, the number the finding's own Observable prose
names — "the post-rule subjects one rule asserts over" — reads:

- boundary `rule_module_boundary()` → `f45951736a685be5909ddd0821efd50cb84cc631`
- `settled_report_paths()` → 566 records
- ungated subjects carrying the tier field → **169**
- **subjects the per-subject loop actually asserts over → `2`**

The two survivors are this round's own implementation and verification reports, which is the correct
answer: the reports the round added are exactly the reports not yet validated under the current
parser. So the delivered effect is **176 asserted → 2 asserted**, and the finding's constraint that
"any repair must keep the floors load-bearing" is satisfied — both floors are asserted before the
narrowing, over 169 reports and 165 tier rows against floors of 8 and 16.

**Base attribution.** The `+5` and `+2` in the recorded readings are report growth, not regression,
and the one commit this run sits above its expected base accounts for exactly one of each: tracked
`*.md` reads **837** at the emission base `74491b6` (reproducing the emission figure exactly), **841**
at the expected base `7fa7553`, and **842** at this HEAD.

The defect is therefore the finding's, not the implementation's: the `Read how` reads a quantity the
fix is designed to leave alone, while the `Observable` prose names a quantity the `Read how` never
traverses. Run as written it produces a **false negative** — the mirror image of the false positive
`references/review-lifecycle.md` already forbids for an absolute line range, and indistinguishable
from a real regression. This is the third instance of this shape in a single round; the sibling
outcome review committed at this HEAD recorded the other two as its own `EFF-01` and `EFF-03`.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| — | none excluded | all three source findings are closed on `verified` cards and all three were measured |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-03` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | The expected effect is inadmissible after the change it measures. Its `Read how` reads `tracked_report_corpus(TIER_RULE_COMMIT)`, the **ungated** corpus, while its `Observable` names "the post-rule subjects one rule asserts over" — and the fix added a gate the command never traverses. Run verbatim it returns `842` and `178` against `837` and `176`, so the recorded procedure reports the effect as regressed while the quantity it names moved `176` → `2`. A false negative indistinguishable from a real regression. The implementation is not at fault and the card met its DoD. | Re-emit the observable against the gated set, composed as the live assertion composes it — `len(narrow_to_unsettled(post, settled_report_paths()))` — with the ungated count and both floors retained as a second, separate row so the parser-drift alarm stays visible. Alternatively record an operator `rejected` decision row against the re-emission. Never edit `OP-03` in place. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md#EFF-01` | the source finding carries an admissible expected effect | re-run this skill's admissibility check against a re-emitted row, reading the gated subject count with `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_report_content_contract as C;p,_=C.tracked_report_corpus(C.TIER_RULE_COMMIT);post=[(r,C.tier_rows(C.tier_field_block(t))) for r,t in p if C.tier_field_block(t) is not None];print(len(C.narrow_to_unsettled(post,C.settled_report_paths())))"` and confirming the recorded value is that quantity rather than the ungated one | inadmissible |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md`

## Handoff
- Source: `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-verify-report-20260825-1325.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: measured at `729f30136ee4d5e9ca063059219f9f340c941a1e`, one commit above the expected base `7fa7553f1cac520a6ef53aafe6f2c84295acf418` with the single-file delta enumerated in `## Review moment`. `OP-01`: `grep -c 'green control' impl-verify/SKILL.md start-impl/SKILL.md` → `1` in both, up from `0`, both matches opened and confirmed to be the `—` form in the probe-table caption. `OP-02`: transcript parse of `agent-a460aec6bc514d967.jsonl` → `21 of 102` = 20.6%, median gap `69.3 s`, 2 gaps under 10 s, against an emission of `267 of 406` = 65% at a `4.6 s` median; the parser was validated first by reproducing the emission's median exactly (`272 of 406`, median `4.6 s`) on the emission subject `agent-ad25e9504f33872af.jsonl` truncated to the emission's own 406-call window. `OP-03`: the two recorded one-liners → `842` and `178`, both above emission, while the gated subject set the live assertion reads is `2`, and both floors remain asserted over the ungated 169 reports and 165 tier rows.
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md`
