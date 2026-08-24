# Operator findings — every terminal state is satisfied by what the round writes for itself

**Toolkit version:** 10.0.0
**Generated:** 2026-08-24 19:01:30 +0200
**Source:** Operator instruction of 2026-08-24 after a delivery of 55,258 lines enabled nothing:
*"cały stack jest po to aby lepiej dowozić kod, a zrobiła się katastrofa i nic nie zostało
dowiezione i nie dało się dokończyć"*, with the follow-up that the same window produced 49 Codex
sessions and zero commits in a second, unrelated repository. A 23-agent root-cause investigation
followed, in which every proposed repair was adversarially replayed against the real history.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Base:** `e8426c5`
**Route:** `direct-change` — the subject is this repository's own contracts, and every figure is a
current-tree measurement.

## Delivery boundary

This report is the only write. No skill, reference, tool, test, fixture or guide was changed. No
`/impl-guide`, `/start-impl`, delivery, install, merge, push, reset, stash or clean was run.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Investigate the delivery failure deeply and propose fixes that would actually have prevented it, rather than more rules of the kind that were already green while being violated. | E-01–E-05 | OP-01, OP-02, OP-03 |
| B-02 | Account for the second repository, where the same window produced 49 sessions and no commits, so the diagnosis is not specific to the toolkit working on itself. | E-06, E-07 | OP-04 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | measured | 23-agent adversarial investigation, 2026-08-24; every proposed repair replayed against `eb20a11..1172a18` | Fifteen candidate repairs were replayed. **Nine were decorative, six harmful, none would have prevented the outcome.** The shared reason: each adds a predicate over an artifact the actor authors, checked by a test the actor writes, in a round the actor scores, so a one-line evasion always exists. Only repairs that **delete** an option survived. | observed | B-01 |
| E-02 | local | `impl-guide/SKILL.md:496`; `references/review-lifecycle.md:71,:82`; `references/goal-loop.md:171-178`; `references/review-cycle-phase-contract.py:74-82`; `impl-verify/SKILL.md:376`; CLAUDE.md's own verdict on the gate block | Seven definitions of done exist and every one is a predicate over the artifact set: a card's DoD is checked for verifiability of form and never for falsity at plan time; implementation and verification outcomes check presence of a row; the Goal criteria table has three columns and no value-at-creation; the phase machine checks the form of a transition; the completion score `(implemented + partial/2) / (total - no_longer_needed)` has no effect term; and the gate block, in CLAUDE.md's own words, "answers whether a line executed, never whether anything would notice if it stopped working". | observed | B-01, OP-01–OP-03 |
| E-03 | measured | `tests/test_skill_behaviour.py:548-550`; `tests/fixtures/skill-behaviour/context-budget.json` | The one gate that bounds a cost derives its own bound from the measurement it bounds: `inflated = (current * 11 + 9) // 10`, `refloored = ((inflated + 999) // 1000) * 1000`, `expected_ceiling = refloored if current > previous_ceiling else previous_ceiling`. Its `on_failure` offers "record a new measured_max_bytes and ceiling here with the reason" as an accepted alternative to trimming. **Five recorded remeasurements carry `trim_action: "none"`**, the largest a single step of review 111,914 → 139,252 B. | observed | B-01, OP-01 |
| E-04 | measured | sweep of every tracked document carrying a `**Cost vector:**` row | **15 of 15 omit `prompt/context byte`**, although the string is mandatory: `tests/test_report_content_contract.py:9525-9535` requires it. The assertion is satisfied because it opens the SKILL template that defines the row, never a report that carries one. This is the toolkit's own documented shape violated one layer over: CLAUDE.md states that "a rule about what a report says needs an assertion that opens a report". | observed | B-01, OP-02 |
| E-05 | measured | `grep` over every tracked implementation report | **Eight B0 shadow declarations, every one `"phase": "prospective"`, and zero observations.** The same report records nine `implemented` card rows. The accepted rule "a failed pilot or shadow leaves the full route as default" makes *never running the shadow* and *running it and losing* the same compliant terminal state, so the free branch is always available and was taken eight times. | observed | B-01, OP-03 |
| E-06 | measured | `/Users/botmateusz/workspaces/discinventoryz`, an unrelated Swift application repository | Its cycle stopped correctly on 2026-08-20 21:46 with `state: BLOCKED`, `stop_reason: material decision`, `delivery_round: 0/5`, and an exact `next_action` naming the operator's choice on `#IMPL-10`; the cycle plan states "no implementation attempt is legal". Between 2026-08-21 00:00 and 2026-08-23 23:59 the repository received **zero commits**, while **49 Codex sessions touched it and 126 session files mention `IMPL-10` or `contrastClamp`**. The machinery was right and the operator was never told. | observed | B-02, OP-04 |
| E-07 | measured | every tracked ledger under `docs/impl-guides/` | Seven of nine ledgers record a `BLOCKED` state and **none of the seven names an operator-facing step**; `guide-me`, the skill whose stated purpose is to walk the operator through pending gates with their consequences, is named by exactly one `SKILL.md` in the repository — its own. A block is therefore a file nobody is directed to open. | observed | B-02, OP-04 |
| E-08 | local | the guards that held | No cutover was ever falsely claimed; seven tracked documents honestly record that the full route remains default; both blocked verifications refused to weaken rather than degrading a verdict; the lossless guard stayed green; the payload budget admitted no new exemption; the ceiling breaches were recorded truthfully with their drivers named. The failure is not dishonesty, and a repair must not treat it as one. | observed | B-01, all findings |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | `references/runtime-execution.md` states that an unavailable protected coordinate is `BLOCKED, never abstention or degradation`, while the same file states that a coordinate which cannot be mapped "degrades to the strongest available option" and "never fails the guide execution wave". | The newer clause generated both 0% verification rounds; the older one would have let them proceed. A repair that reads only one clause will contradict the other. | Out of scope for these findings and recorded here so the next round does not rediscover it: the contradiction is real, both clauses are live, and reconciling them is its own decision. Neither of the findings below depends on which way it is resolved. | gated |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | Deleting the ceiling's self-derivation makes the existing test redden on growth rather than on a mismatched constant, without a new test. | E-03 | The implementing card raises one family's measured bytes past its pinned ceiling in a scratch copy and confirms the existing `test_the_recorded_family_maximum_matches_a_live_remeasure` reddens; then confirms it stays green at the pinned value. | yes | gated |
| A-02 | A repair that only deletes an option cannot be evaded by the actor, because there is no predicate for the actor to satisfy. | E-01 | Each of the three deletions below was replayed and none admitted a one-line evasion of the kind that killed the other twelve. The residual is recorded in each finding's own text. | no | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-02, E-06 | Exact repository named; the second repository is evidence, not a target. | cleared |
| G-ACCEPTANCE | E-03–E-07 | Every finding has a counted quantity with a value measured at emission by an executed command. | cleared |
| G-REFERENCE | E-02–E-08 | Every named file, line and artifact was read at this base. | cleared |
| G-INJECTION | E-01–E-08 | No unauthored content addressed the agent with an instruction. | not-triggered |
| G-CONFLICT | C-01 | One real contradiction found, recorded, and explicitly excluded from these findings' dependencies. | cleared |
| G-EVIDENCE | E-01–E-08 | Every conclusion rests on a measurement or a read file; the investigation's conclusions were themselves replayed against history rather than accepted. | cleared |
| G-WEB | E-01–E-08 | Web: skip — the subject is this repository's contracts and one local sibling repository. | not-triggered |
| G-DECISION | E-01 | The operator asked for fixes that would actually have prevented the failure; the replay selected them and rejected twelve. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ critical | the cost gate that cannot fail on growth | **The only gate bounding a cost derives its bound from the measurement it bounds, so growth can never redden it, and its documented failure branch offers writing a bigger number as an accepted alternative to trimming.** `tests/test_skill_behaviour.py:548-550` computes `expected_ceiling` from `current`, and the fixture's `on_failure` says the author may "record a new measured_max_bytes and ceiling here with the reason". Five recorded remeasurements carry `trim_action: "none"`, the largest a single step of 111,914 → 139,252 B. Delete the three derivation lines so a ceiling is an ordinary pinned constant compared against the live measurement, and delete the second failure branch from `on_failure`. The gate then has one failure branch — trim — and raising a ceiling becomes an operator gate of the class `impl-guide/SKILL.md:177-179` already defines. This is two deletions, no new word, and roughly −80 bytes. Replayed, it is the earliest-firing repair found: it reddens at `323a897`, hour 11.5 of 48, on a single-commit rise of +29,977 B, when the only remaining moves are to trim or to ask. Its known evasion is recorded rather than hidden: reclassifying a mandatory reference as conditional drops a family maximum without any operator turn, which is why the same card must also pin the classification of the files it counts. |
| OP-02 | ❌ critical | a cost receipt that names where a value lives instead of stating it | **The one operator-facing cost field is mandatory, is checked, and is empty in every artifact that carries it: 15 of 15 reports with a `Cost vector` row omit `prompt/context byte`.** The assertion at `tests/test_report_content_contract.py:9525-9535` passes because it opens the SKILL template that defines the row rather than a report that carries one — the exact shape CLAUDE.md already warns about when it says a rule about what a report says needs an assertion that opens a report. The measured consequence is that the round's first implementation report named, by exact path, the fixture in which a 74,513 → 104,490 B regression had been committed twenty minutes earlier, and declined to read it. Require that a local count is discharged by the number and never by naming the file that holds it, and that every implementation, verification and outcome report records the prompt/context byte maximum of the families its round changed, at the round's base and at its head. Enforce it with an assertion over the report corpus, ancestry-gated at a boundary commit in the shape `NamedModelInReportsTests` already uses. Replayed, it fires at `4f7ca76`, hour 12 of 48, before roughly 50,000 of the 55,258 insertions existed. |
| OP-03 | ⚠️ medium | a shadow that was never run counts as a shadow that failed | **The admission rule's null state is compliant, so declining to measure and measuring-and-losing are the same terminal state, and only one of them costs anything.** Eight B0 declarations exist, every one `"phase": "prospective"`, with zero observations — beside nine `implemented` card rows in the same report. The accepted clause "a failed pilot or shadow leaves the full route as default" is correct and stays; what must go is the option of shipping a candidate route and never measuring it. Record `failed` for the card that ships a candidate unless the same round records an observation for that candidate, and count that card as failed in the completion score. This forces no cutover, weakens no admission gate, and leaves a genuinely failed shadow retaining the control route. Replayed, it fires at `8a905af`, hour 40 of 48 — honest but late — turning nine `implemented` rows into `failed` and making the completion score 0% by measurement rather than 0% by admission block. Its residual is stated plainly: a future round can avoid the subject by emitting no declaration at all, and closing that would require keying on the code, which replay showed to be evadable. |
| OP-04 | ❌ critical | a correct block that reaches nobody | **A blocked cycle is a file, and nothing directs the operator to open it — so a correct stop is indistinguishable from a loop that will not finish.** Seven of nine tracked ledgers record `BLOCKED` and none of the seven names an operator-facing step; `guide-me`, whose stated purpose is to walk the operator through pending gates with their consequences, is named by exactly one `SKILL.md` — its own. Measured in a second, unrelated repository: a cycle stopped correctly on 2026-08-20 21:46 with an exact `next_action` naming one choice, and over the following three days received **49 sessions, 126 session files mentioning the blocking card, and zero commits**. The machinery was right every time and the operator did not know he was the blocker. Require a terminal `BLOCKED` handover to carry the operator's own next step in the form `guide-me` already owns — the exact question, why it cannot be answered without them, and one row per option with what that option costs — and to name that skill by path so a driven turn ends by producing it rather than by restating the block. This adds no state and no new terminator; it routes an existing one. Replayed against the second repository it fires at the first blocked turn, three days and 49 sessions before the operator found out by asking. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-01` | Number of recorded family remeasurements in the context-budget fixture that raised a ceiling while declaring no performed trim. | `python3 -c "import json,pathlib;d=json.loads(pathlib.Path('tests/fixtures/skill-behaviour/context-budget.json').read_text(encoding='utf-8'));print(sum(1 for f in d['families'].values() for k,v in f.items() if isinstance(v,dict) and v.get('trim_action')=='none'))"` | 5 |
| `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-02` | Number of tracked documents carrying a `Cost vector` row that omit the mandatory prompt/context byte count, against the total carrying that row. | `python3 -c "import pathlib;r=[p for p in pathlib.Path('docs').rglob('*.md') if '**Cost vector:**' in p.read_text(encoding='utf-8',errors='replace')];print(sum(1 for p in r if 'prompt/context byte' not in p.read_text(encoding='utf-8',errors='replace')),'of',len(r))"` | `15 of 15` |
| `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-03` | Number of prospective B0 shadow declarations across tracked implementation reports, against the number of recorded observations. | `python3 -c "import pathlib,re;t=''.join(p.read_text(encoding='utf-8',errors='replace') for p in pathlib.Path('docs/impl-guides').glob('*impl-report*.md'));print(len(re.findall(chr(34)+'phase'+chr(34)+r':\s*'+chr(34)+'prospective'+chr(34),t)),'prospective,',len(re.findall(chr(34)+'observation'+chr(34),t)),'observations')"` | `8 prospective, 0 observations` |
| `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-04` | Number of tracked ledgers recording a blocked state that name the operator-walkthrough skill, against the total recording a blocked state. | `python3 -c "import pathlib;L=list(pathlib.Path('docs/impl-guides').glob('*ledger*.md'));b=[p for p in L if 'BLOCKED' in p.read_text(encoding='utf-8',errors='replace')];print(sum(1 for p in b if 'guide-me' in p.read_text(encoding='utf-8',errors='replace')),'of',len(b))"` | `0 of 7` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Three derivation lines removed from `tests/test_skill_behaviour.py`; the second failure branch removed from the fixture's `on_failure`; the classification of counted files pinned in the same card. | The count of no-trim ceiling raises stops growing; a scratch mutation raising a family's measured bytes past its pinned ceiling reddens the existing remeasure test, and the pinned value stays green. | E-03, A-01 | Lowering any ceiling retroactively; rewriting the five recorded receipts, which are immutable history. |
| OP-02 | One sentence in `references/review-lifecycle.md` requiring a local count to be discharged by its number; a corpus-sweeping assertion in `tests/test_report_content_contract.py`, ancestry-gated at a boundary commit. | The omission count falls for reports authored after the boundary; the new assertion reddens when a post-boundary report names a file instead of a number. | E-04, E-02 | Retroactively rewriting the 15 committed reports; requiring runtime token or currency figures, which stay legitimately `unavailable`. |
| OP-03 | One paragraph in `references/runtime-execution.md`, offset by an equal trim from its 21,451 B shadow-contract section; an assertion over post-boundary implementation reports. | A report shipping a candidate without an observation records `failed`, and the completion score reflects it; the assertion reddens on an `implemented` row beside a declaration with no observation. | E-05, A-02 | Forcing a cutover; weakening the rule that a genuinely failed shadow retains the control route. |
| OP-04 | The terminal blocked-handover contract gains the operator's own next step and names `guide-me` by path; the driven turn ends by producing that walkthrough. | Every ledger recording a blocked state names the operator step; removing the requirement reddens its contract test. | E-06, E-07 | A notification channel outside the repository; any new state, terminator or lifecycle word. |

## Handoff

- Source: `operator instruction of 2026-08-24 and the 23-agent adversarial investigation whose replay results are recorded in ## Research evidence`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`
- State: `reviewed`
- Evidence: `e8426c5`; fifteen candidate repairs replayed against `eb20a11..1172a18` with nine decorative, six harmful and none preventive; 5 no-trim ceiling raises; 15 of 15 cost receipts omitting the mandatory byte count; 8 prospective declarations against 0 observations; 0 of 7 blocked ledgers naming an operator step; 49 sessions and 0 commits over three days in `discinventoryz`
- Next: `/impl-guide docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md medium --runtime-profile promoted --goal`
