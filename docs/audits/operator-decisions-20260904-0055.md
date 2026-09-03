*plumbrule v12.0.1*

# Operator decisions — merged-review-v6 wave 4, the ledger of record

**Generated:** 2026-09-04 00:55 CEST
**Toolkit version:** 12.0.1
**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-22`, `#IMPL-23`, `#IMPL-24`, `#IMPL-27`, `#IMPL-28`, `#IMPL-29`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

This round's **single** decisions report of record. It is created once, by `IMPL-22`, and the other
five cards extend it; a second file for the same round would be the defect this one exists to avoid.

Three findings close `landed`. All three were fixed by direct commits no card planned, which is the
one shape `landed` exists for: `rejected` would say the operator declined work that was in fact
done, and `discharged` needs two card refs a cardless repair has none of. Every one of the three
mandatory tail cells is measured rather than recalled — each `Delivery commit` was read from Git and
proven with `git cat-file -e`, and each `Read how` was run verbatim from the repository root
immediately before this report was committed, with its exact output pasted into `Value at decision`.
Each `Read how` is deliberately **not** the finding's own reader: a closure that re-runs the reader
the finding already published proves only that the same measurement still returns the same thing,
while a second, independent observable would still move if the first were gamed.

Nothing below drops planned work. All three refs were checked against the open set derived at
`5f8e597950f7dd275e2d274f749d9b787c01de72` and each read `unplanned … no guide`.

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-01` | landed | Mateusz Koślacz, author of the delivery commit | The report corpus was re-derived from Git on every call — a `git log --diff-filter=A` history walk at 42 call sites against only 14 declared `*_RULE_COMMIT` boundaries, so the same walk produced at most 14 distinct answers dozens of times per run. `paths_added_before` is now split into an uncached derivation and an `lru_cache`d wrapper keyed on `(boundary, subtree, root, HEAD)`, an exact key rather than a guess at freshness: the function reads history and only history, so its answer is a pure function of those four, and any commit, amend, rebase or checkout misses the cache. No assertion was removed and the pre-boundary sweep — asserted as a floor precisely to prove the readers still fire on the legacy corpus — is untouched. The commit also records the honest negative result: the module total barely moved (240 tests in 393.6 s on an idle host against 864/1,508/1,711 s under contention), so corpus derivation was **not** the dominant cost and most of what looked like sweep cost was host contention. | The memo's hit rate falls — a run in which `_paths_added_at_head` records more misses than the module has distinct boundaries means the key stopped matching, most likely because a caller began passing a different `root` or the module gained boundaries faster than call sites. At that point the answer is fewer boundaries, not a wider key. | `e8beaf898595b865287fb85639d801a4c7be5c59` | `python3 -c "import sys,pathlib;sys.path.insert(0,'.');import tests.test_report_content_contract as m;s=pathlib.Path('tests/test_report_content_contract.py').read_text();m.paths_added_before('cc3ca4d');m.paths_added_before('cc3ca4d');i=m._paths_added_at_head.cache_info();print({'lru_cache_decorators':s.count('functools.lru_cache'),'hits':i.hits,'misses':i.misses})"` — run from the repository root | `{'lru_cache_decorators': 5, 'hits': 1, 'misses': 1}` |
| `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-02` | landed | Mateusz Koślacz, author of the delivery commit | The finding's own `Next` admitted two outcomes: make the later passes read the earlier result, or record the duplication as deliberate with its justification. The second was taken, and the reason is recorded beside the invocation that pays for it in `tools/lifecycle_gate_dispatch.py`. Reuse here is **forbidden**, not merely unattractive: `references/protected-delivery-evidence.md` `## Whole-block evidence reuse` closes with the exact exception this gate is — each verifier stages only its own report and independently runs that report's derived reader — and the same section reruns a block on any live or time-sensitive input, which the Git index this gate reads is. The three passes also do not share a subject: the author's self-check reads the report while it is still editable and usually unstaged, the staged-role gate reads the exact stage-0 blob (the only state in which a staged-but-uncommitted report is visible at all), and the whole-tree gate runs over a tree after integration that this gate never saw. What was cut is the cost of a pass, not the number of passes. | A tree state can be proven identical across all three passes without reading the index — the recorded justification rests on the fact that it cannot. Also revisit if the per-artifact gate stops being proportional to the staged artifact, which is the separate repair filed as `docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md#OP-01`. | `e8beaf898595b865287fb85639d801a4c7be5c59` | `python3 -c "import pathlib;d=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();print({'op02_reason_recorded':'OP-02, decided as' in d,'names_the_finding':'operator-findings-20260903-1355-report-sweep-cost.md#OP-02' in d,'cites_the_prohibition':'Whole-block evidence reuse' in d,'report_reader_invocations':d.count('tests.test_report_content_contract')})"` — run from the repository root | `{'op02_reason_recorded': True, 'names_the_finding': True, 'cites_the_prohibition': True, 'report_reader_invocations': 1}` |
| `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01` | landed | Mateusz Koślacz, whose recorded decision is that adding capability outranks holding this budget | All five context families sat below their own recorded `headroom_rule_fraction` — `delivery` 4.5%, `memory` 5.0%, `experience` 7.1%, `review` 7.3%, `design` 9.8% — so the budget had stopped measuring drift and started rationing capability; a family's whole remaining headroom was under a third of one cycle's growth. Four were raised at the delivery commit by a derivation the finding records: live maximum + 3 × that cycle's measured mandatory-path growth on that family, rounded up to the next 1,000 B. `design` grew 0 B that cycle, so nothing justified raising it: it kept its ceiling and its acknowledgement, which is the guard continuing to work rather than an oversight. What the raise never did was tell the fixture: `headroom_rule` went on stating `ceiling = measured_max * 1.10` as an **equality**, which said those four ceilings were wrong. `IMPL-24` restates the rule as the floor it always was and names both derivations that have ever set a ceiling here, and `headroom_rule_defects` reads it — nothing read the old one, which is why a mid-round raise diverging from the published rule by 6,000 to 74,000 B shipped green. The cost is recorded rather than hidden: the 10% rule was sized to stop a structural rewrite of +3.0 to +15.4 kB and force a deliberate re-measure, and at these ceilings that signal fires later. | The `headroom_rule_fraction` guard fires on every family at once again. That is the same condition that produced this raise, and a third application of the same formula would turn an escape hatch into the routine; the answer at that point is trim-first extraction on the shared references that drive four of the five families, not a wider ceiling. | `3d8e8bf41315e982275491d0a9783c9a8934fe39` | `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import load_fixture,headroom_rule_defects,headroom_rule_floor;b=load_fixture('context-budget.json');f=b['headroom_rule_fraction'];print({'rule_is_a_floor':b['headroom_rule'].startswith('ceiling >= measured_max'),'defects':headroom_rule_defects(b),'clearance_over_floor':{n:p['ceiling_bytes']-headroom_rule_floor(p['measured_max_bytes'],f) for n,p in b['families'].items()}})"` — run from the repository root | `{'rule_is_a_floor': True, 'defects': [], 'clearance_over_floor': {'review': 55000, 'delivery': 69000, 'experience': 5000, 'design': 0, 'memory': 23000}}` |

## Records that are not finding decisions

These four close nothing and propose no decision word. Each is a statement of record a later reader
needs and no existing artifact carries; none of them may be read as closing a finding, and each says
what it does not close.

### The guide head between the two `merged-review-v5` guides — `IMPL-23`

`docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md` is **the head**. It was committed at
`ffab26f` after `dc65288` added `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, and
it carries 76 `### IMPL-` headings against the older guide's 75. The `-1818` round ran the older of
the two, so the delivered tree carries two near-identical half-megabyte guides for one body of work
and the newer one is entirely unexecuted.

The head names **one** guide, and this record names one. The extra card `IMPL-86` — the only
critical, not-attempted row in the whole open set — executes from **its own guide**,
`…-1905.md#IMPL-86`, and is not re-planned, re-minted or folded into the `merged-review-v6` lineage:
its guide root is `…-1905.md`, and the direct-replan provenance form does not admit a retro-graft.
Executing it leaves that guide's other 75 cards untouched and still open.

**What this record does not say.** It does not say `IMPL-86` has been executed. Measured at
`5f8e597950f7dd275e2d274f749d9b787c01de72`, the open set still lists
`docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01` as
`not attempted`, planned as `…-1905.md#IMPL-86`, and no commit in this chapter's history names that
card. `IMPL-23`'s first DoD bullet — that the reader returns `0` critical not-attempted rows — is
therefore **not met**, and it is not a bullet this workstream can meet: the work is a card of another
guide, owned by wave 1. No `rejected` row is written for that `OP-01`, because a refusal would
contradict a card the operator has decided will execute.

### `IMPL-72`'s prohibitions were overtaken — `IMPL-27`

`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72` carried two explicit
prohibitions, and the delivered tree violates both: four `ceiling_bytes` moved where its DoD required
zero, and the same diff changed all five `latest_remeasurement_rationale` strings and the top-level
`on_failure`.

The card is reconciled with the tree rather than the tree with the card. The ceilings were raised
deliberately, by the operator decision closed `landed` above at `3d8e8bf`, so `IMPL-72`'s
zero-ceilings-moved prohibition was **overtaken by a later decision**, not broken by its
implementer. Its DoD is re-derived against the post-raise fixture: what `IMPL-72` can still be held
to is that the flow-speed receipt is the live receipt for every family, that each family's recorded
maximum equals a live re-measure, and that no receipt derives a ceiling in either direction — all
three of which hold at `23ecfdf`.

**What this record does not say.** It does not close `IMPL-72` `verified`. A card cannot be verified
while two of its own DoD bullets are false, and recording that a prohibition was overtaken is not
the same as satisfying it. Re-deriving the DoD moved no ceiling.

### The `learn-project` context budget — `IMPL-28`

`tests/test_project_context_contract.py`'s budget for `invocation_bytes("learn-project")` was
re-recorded from `60_292` to `68_000` B, and this is the derivation, the round and the decision that
number never had. The `60,292 B` it replaces entered at `4bf8248` as a bare literal with no
derivation, no recorded round and no measurement beside it.

The breach was not `learn-project`'s doing: `learn-project/SKILL.md` is byte-identical to base
`4836089`, and the whole 3,130 B of growth is three shared references it reads on its mandatory path
and does not own — `references/memory-schema.md` +1,247 B,
`references/quality-feedback-loop.md` +1,104 B, `references/baseline-allowlist.md` +779 B — every
byte of it rule text this round's own cards were commissioned to add. Trimming was ranked first and
is unavailable for exactly that reason. Conditioning one of the three citations was ranked second and
rejected as a lie about the invocation: `learn-project` really does read all three unconditionally,
and the fixture's own `what_is_measured` records that an over-count is the useful error direction for
a budget.

So the number is re-recorded under this repository's own published rule rather than by eye.
`headroom_rule`: `ceiling >= measured_max * (1 + headroom_rule_fraction)`, rounded up to the next
1,000 B. Measured 61,110 B at `5f8e597950f7dd275e2d274f749d9b787c01de72`; 61,110 × 1.10 = 67,221.0,
rounded up to **68,000 B**. `learn-project` belongs to no context family, so this line is the only
budget it has; the derivation is recorded beside the constant so the next reader does not face
another bare literal.

**What this record does not say.** It does not authorise raising the number again the same way. A
second application would make the escape hatch the routine, and the next answer is trim-first
extraction on the three shared references.

### `IMPL-9`'s DoD bullet 4 was false before its card started — `IMPL-29`

`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9`'s fourth Definition-of-Done
bullet required that `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`
"is still listed by `python3 references/finding_guard.py open --root .` after this card". That ref
was closed `verified` by `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1` —
which names it as its own `**Source:**` — before this guide's base commit. The condition was
therefore false at every moment of the round, and no reading of it could have been evidence of
anything. The implementation report's `## Probe results` declared "No probe owed … a text-and-open-set
assertion read by `finding_guard.py open`", which is a reason not to probe rather than a reading, so
the open set was never actually read for this bullet.

**The admissible replacement** is the text half alone: nothing in the section restates or implements
that finding's probe-batch baseline rule. That half is checkable at any commit and is what the bullet
was really guarding; the open-set half added no information once the ref had closed.

The `-1818` guide is committed and immutable, so nothing is edited in place. The general obligation
is recorded where a future guide reads it instead: `references/review-lifecycle.md`
`### Deriving still-open work` now states that a DoD bullet asserting a ref **stays open** is checked
against the open set derived at the guide's own base commit, that `impl-guide` must not emit one, and
that the bullet shape asserting a ref **closes** is unaffected.
`tests/test_falsifiable_card_contract.py`'s `open_set_dod_defects` refuses a DoD bullet naming an
already-closed ref, by name, and its `OpenSetDoDBulletTests` asserts the sentence, admits the
open-ref and the closes-shape cases, and reddens when the sentence is removed.

## Handoff
- Source: `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#{OP-01,OP-02}`, `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01`
- Scope: `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#{OP-01,OP-02}`, `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01`
- State: `decided`
- Evidence: `e8beaf898595b865287fb85639d801a4c7be5c59` and `3d8e8bf41315e982275491d0a9783c9a8934fe39` both resolve under `git cat-file -e`, were read from Git rather than typed, and are the commits that did the work each row closes. All three `Read how` cells were run verbatim from the repository root at `23ecfdfd89e71cbe41c60dd8085ce0f64b5017d4` immediately before this report was committed, and their exact stdout is what each `Value at decision` carries. The three refs read `unplanned … no guide` in the open set derived at `5f8e597950f7dd275e2d274f749d9b787c01de72`, so no `landed` row here drops planned work. `tests.test_skill_behaviour` is 261 tests OK with zero skips at that commit, and `tests.test_project_context_contract` — red at the wave base with `61110 not less than 60292` — is 23 tests OK.
- Next: `/guide-me` on `docs/audits/operator-findings-20260904-0055-open-operator-decisions.md`, whose three questions are the operator-side work this round could not do for itself. `IMPL-86` still executes from `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md`, and until it does the open set keeps one critical not-attempted row.
