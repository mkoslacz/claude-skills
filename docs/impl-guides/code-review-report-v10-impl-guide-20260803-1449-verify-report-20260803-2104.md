# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-03 21:04:34
- **Branch:** main
- **Commit:** `215988a` — docs: independent verification of the 1740 and 1741 rounds [IV-01]
- **Impl guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-impl-report-20260803-1531.md`
- **Source reports:** `docs/audits/operator-findings-20260803-1448.md` (OP-01)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.8.0

**Session independence.** Fresh session; no implementation context carried in. Every verdict rests on
the tree at `215988a`, on a re-run gate, or on a measurement this session executed — never on the
implementation report's own claim.

**Scope note.** The implementation report is shared by four guides and 35 cards. This verification
covers the single card of the guide named in the argument (`IMPL-32`) and reads that report for that
card only. The other 34 cards are out of scope here and their absence from this report is not
evidence about them.

**Concurrency constraint.** A sibling verification was running in this same working directory. Per
the round's own rule that a probe belongs to whoever integrates it, this session executed **no**
revert or mutation probe and modified no file. Every probe that would settle a claim is specified
verbatim under `## Probes specified for the integrator`, with its predicted reddened set and count.
Gates run: `python3 -m unittest discover -s tests -t .` (read-only) and
`python3 tools/skill_payload_budget.py` (read-only). `ruff`, `mypy` and `finding_guard.py check`
were deliberately not run — the first two write caches into a tree another agent was reading, and
the third is the integrator's gate over a tree carrying other agents' in-flight untracked reports.
The card changes Markdown only, so neither omission bears on its DoD.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 6 |
| DoD points met | 6 (100%) |
| Tests required | 1 (one integration check; the card mandates no automated test) |
| Tests existing | 1 (100%) — the worked check, recorded in the impl report |
| Tests passing | 232 / 232 (whole suite; none of them touches this card's subject) |
| Branch coverage (changed files) | N/A — the card changes Markdown only |
| Mutation score (changed files) | N/A — no mutation tool configured |
| New findings (holistic audit) | 3 (0 critical, 2 medium, 1 low) |

## Completion score: 100%

(1 × 1.0 + 0 × 0.5) / (1 − 0) × 100 = 100%. The three findings below are holistic; none of them is a
DoD gap of this card.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md#IMPL-32` | verified | `cc3ca4d`; `references/runtime-execution.md:32-43,60-61,69-72,205-208` and `start-impl/SKILL.md:66-72,307` read on the tree at `215988a` (both files byte-unchanged since `cc3ca4d` — `git log cc3ca4d..HEAD -- references/runtime-execution.md start-impl/SKILL.md` is empty); worked check present in the impl report and independently re-derived against the shipped calibration table; `python3 tools/skill_payload_budget.py` exit 0, delivery family 65,983 B vs 71,000 B ceiling |

---

## Per-card verification

### IMPL-32 — A tier resolves to a model and an effort, both per card ✅

**Status:** Implemented. Both coordinates now resolve per card in the adapter, the inherited case is
a stated pre-launch check with a defined outcome, the record obligation names model, effort and
provenance, and the worked check is in the impl report. All six DoD points are met on the tree.

**Provenance check.** `references/runtime-execution.md` and `start-impl/SKILL.md` have no commits
between `cc3ca4d` and `HEAD`, so the text verified here is exactly the text the card landed. The
guide itself is committed at `9a73b83`; the impl report at `41eb391`.

**DoD checklist:**

- [x] **Step 2 states that both coordinates resolve per card, and the Claude Code and Codex rows now
      mean the same thing** — `references/runtime-execution.md:32-34`: "A tier resolves to **two
      coordinates — a model and an effort — and both resolve per card**". The three-column table
      (which previously ended in "If no selector exists → run at the session's own setting") is
      replaced by a two-column "Where both coordinates are applied" table at `:37-41`; the Claude
      Code row now reads "per-agent model and reasoning-effort parameters" and the Codex row
      "per-agent model and reasoning-effort selectors" — the asymmetry OP-01 named is gone. The
      dropped third column is replaced by `:43` "A coordinate the chosen call cannot carry falls to
      the rules below, never to silence." The symmetry is restated as a rule at `:60-61`.
- [x] **The inherited-effort case is a stated pre-launch check with a defined outcome** — `:69-72`,
      "**One session-wide effort is a constraint to check, not a default to accept.** Before
      launching, confirm its single value can express every tier in the round … When it cannot, name
      which cards resolve off-table and to what". Mirrored as an orchestrator instruction at
      `start-impl/SKILL.md:70-72`.
- [x] **The per-agent record carries model, effort, and per-agent-or-inherited** —
      `references/runtime-execution.md:205-208` ("resolved to a **named model and a named effort**,
      and whether that effort was per-agent or inherited — never the word 'inherited' alone"; plus
      "any card that resolved off-table"), and `start-impl/SKILL.md:307`'s
      `**Reasoning tier applied:**` template field carries the same three elements.
- [x] **A worked check against the shipped calibration table is in the impl report** — impl report
      `:69-75`. Re-derived independently against `references/runtime-execution.md:90-94`: `economy`
      first-listed is Haiku 4.5, which the table itself marks "no `effort` parameter; sending one
      errors"; `high` first-listed is Opus 5 at `xhigh`. A single session value of `xhigh` therefore
      had to satisfy the `high` row alone, which is why it worked — the report's own "yes, but only
      by luck" is accurate. Its counterfactual is also correct: `economy`'s alternate is Sonnet 5 at
      `low`, which with `high` at `xhigh` needs two values at once, and in the GPT-5.6 column `high`
      (`Sol at xhigh`/`max`) and `standard` (`Sol at high`) are the same model at two efforts. Both
      combinations are named and the expressibility question is answered, as the DoD requires.
- [x] **No tool, API or vendor name introduced into the adapter; the "enumerate at run time" rule not
      weakened into a carried list** — `tests/test_lightweight_contract.py:763` sweeps every entry of
      `VENDOR_MODEL_NAMES` outside the dated advisory section and passes; the rule
      "Enumerate the accepted values at run time; do not carry a list in this file" survives at
      `:47`. The diff removed a name-adjacent parenthetical rather than adding one: the calibration
      bullet's "(e.g. an agent API whose launch call accepts only a model name)" is gone.
- [x] **Payload budget green; delivery family under its ceiling** — `python3
      tools/skill_payload_budget.py` exit 0, `start-impl` 22,027 B against the 30,000 B target;
      delivery family `measured_max_bytes` 65,983 vs `ceiling_bytes` 71,000 in
      `tests/fixtures/skill-behaviour/context-budget.json`.

**Tests:**

- Integration: ✅ 1/1 — the worked check exists and its arithmetic is independently correct.
- Unit: N/A — the card mandates none. **But nothing guards the landed text either**; see IV-02.
- E2E: N/A.

**Edge cases:**

- ✅ **A model that rejects `effort` must not acquire one** — `references/runtime-execution.md:67-68`,
  "one that rejects `effort` never acquires an implied value from this rule"; `start-impl/SKILL.md:61`
  keeps "never send `effort` to a model that rejects it", which
  `tests/test_lightweight_contract.py:805` asserts. No contradiction with IMPL-28.
- ⚠️ **A round with a single tier needs no check and must not be made to write one** — the adapter
  carries the exemption ("a single-tier round needs no check", `:70`). `start-impl/SKILL.md`'s
  restatement of the same check at `:70-72` **omits it**. `git ls-files -z -- '*.md' | xargs -0
  grep -ln "single-tier round needs no check"` returns 1 file; the same grep for
  `"can express every tier in the round"` returns 2. See IV-01. Not scored as a DoD gap: the
  authoritative home is correct and `start-impl:55` mandatorily routes the reader to it, so the
  exemption stays reachable and the divergence's cost is an unnecessary sentence, not a wrong
  resolution.
- ✅ **"Cannot express every tier" is not a hard failure** — `:71-72`, "running off-table is an
  outcome the orchestrator states, not a failure that stops the round"; `start-impl` likewise says
  what to state, never that the round stops.

**Architecture:** ✅ Changes landed in exactly the two files the card's Scope names, and nowhere else
in the round's diff for this card.

**Notes.** The guide's Round-5 integration check for this card — "Confirm the effort rule is stated
once and cited where used, and that the Claude Code and Codex rows of Step 2's table describe the
same resolution" — does not appear in the impl report's `## Integration checks required by the plan`
table. The only tier row there ("Three homes of the tier rule agree") carries evidence scoped to the
`max()` wording. I performed both halves of the missing check independently: the table halves agree
(DoD 1 above); the "stated once" half does not hold (IV-01).

---

## Holistic audit

### Consistency across cards — ⚠️

IMPL-32 shared an agent, a round and two files with IMPL-25, IMPL-28, IMPL-29 and IMPL-30. Within
that bundle the two rules received opposite treatments in the same file: IMPL-30 **removed**
`start-impl`'s restatement of the uplift rule and replaced it with a citation
("A mixed bundle the plan knowingly kept resolves per `references/runtime-execution.md` Step 2",
`start-impl/SKILL.md:82-83`), while IMPL-32 **added** a second home of the effort rule to the same
file with no citation between the copies. The two copies already differ. That is IV-01.

No conflict with IMPL-28: the inherited-effort bullet the card had to avoid contradicting is intact
and the effort-rejecting-model exclusion is stated in both files.

### Regressions — ✅

`python3 -m unittest discover -s tests -t .` → 232 tests, OK. `python3 tools/skill_payload_budget.py`
→ exit 0. Neither of the card's two files has changed since `cc3ca4d`, so nothing in the later 5.8.0
round regressed the text.

### Missed aspects — ⚠️

OP-01's stated purpose is that the effort coordinate stop being invisible. IMPL-32 achieves that on
the implementation path. It does not reach the verification path: after this card, "a tier" means
two coordinates, so the adapter's rule that "a verification card resolves at a tier at least as
strong as the tier the card it verifies was implemented at" is now a two-coordinate comparison — and
`impl-verify/SKILL.md`'s report template has no field for either coordinate (`grep -c "Reasoning
tier" impl-verify/SKILL.md` → 0). The implementation report's own Warnings section already names
`impl-verify`'s template as the third home candidate for the record list. That is IV-03. It is
recorded as a gap, not as a defect of this card, whose Scope names two other files.

### Implementation cleanliness — ✅

No debug text, no commented-out prose, no TODO left in either file. The change is documented in
CLAUDE.md's Lifecycle/Current-state notes and in the context-budget fixture's rationale
("runtime-execution.md +3,295 B (the tier rule now resolves a model and an effort per card)").

### Quality metrics — N/A

The card touches Markdown only; there is no coverage or mutation surface. Coverage floors were not
re-measured here because nothing in the card's scope is executable.

### Security & performance of new code — N/A

No executable change.

### Guard adversariality — ❌

This is the axis the round's own history makes load-bearing, and it is where the card is weakest.
Round 3 added five tier statements to `references/runtime-execution.md` Step 2. Three carry a
wording assertion in `tests/test_lightweight_contract.py`: the kept-bundle resolution
(`test_the_adapter_owns_the_kept_bundle_resolution`), the verification-tier floor
(`test_the_adapter_states_the_verification_tier_floor`), and the one-home rule for `max()`
(`test_the_uplift_rule_has_exactly_one_home`, derived from the invariant and sweeping every tracked
active instruction file). The two that IMPL-32 added carry none. An exhaustive search of `tests/`
for every distinctive phrase the card landed — `coordinate`, `both resolve`, `per-agent effort`,
`constraint to check`, `off-table`, `named effort`, `resolution decision`, `never to silence` —
returns zero assertions; the only hits anywhere under `tests/` are one unrelated code comment and a
free-text rationale string inside `context-budget.json`. Nothing can go red if the rule is deleted.
That is IV-02, and Probe 1 settles it.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Duplicated rule / divergence | ⚠️ med. | IMPL-32 | `start-impl/SKILL.md:66-72`, `references/runtime-execution.md:60-72` | The per-agent-effort rule and the session-wide-effort pre-launch check are each stated in full in two files with no citation between them, and the copies have **already diverged**: the adapter exempts a single-tier round from the check ("a single-tier round needs no check"), `start-impl`'s copy does not — which contradicts the card's own edge case that such a round "must not be made to write one". Measured: `grep -ln "can express every tier in the round"` → 2 tracked non-`docs/` files; `grep -ln "single-tier round needs no check"` → 1. The same round, same agent and same file gave the uplift rule the opposite treatment (IMPL-30 replaced `start-impl`'s restatement with a Step-2 citation), and the guide's own Round-5 check "the effort rule is stated once and cited where used" is absent from the impl report's integration-checks table. | Reduce `start-impl/SKILL.md:66-72` to the orchestrator's *action* ("state your own resolved model and effort before launching; run the pre-launch check") plus a citation to `references/runtime-execution.md` Step 2, exactly as its neighbouring paragraph already does for the mixed bundle — or, if the restatement is deliberate, carry the single-tier exemption in it. Then extend the invariant-derived sweep so a second home of the effort rule reddens the suite the way a third home of `max()` does. |
| IV-02 | Unguarded rule | ⚠️ med. | IMPL-32 | `references/runtime-execution.md:32-43,60-61,69-72`; `tests/test_lightweight_contract.py` | Every sentence IMPL-32 landed can be deleted with the whole suite staying green. `RuntimeExecutionContractTests` pins the verification-tier floor, the kept-bundle resolution, the dated calibration table and vendor-neutrality by exact wording, and `test_every_declared_runtime_gets_a_tier_mapping` only requires that each runtime label appear in *some* table row — so even reverting Step 2's table to its pre-card three-column form ("If no selector exists → run at the session's own setting") reddens nothing. The card mandated no automated test, so this is not a DoD gap; it is the standing risk in a file two agents edited in two rounds of a single round-set. | Add an invariant-derived assertion in `tests/test_lightweight_contract.py`'s `RuntimeExecutionContractTests`: Step 2 states that a tier resolves to two coordinates that both resolve per card; every runtime row of its table names a per-agent effort as well as a per-agent model (derive the row set from `RUNTIME_LABELS`, not from a literal list); and the session-wide-effort check states both its single-tier exemption and its off-table outcome. Settle non-vacuity with Probes 1–3 before accepting it. |
| IV-03 | Contract gap | 💡 low | holistic | `impl-verify/SKILL.md:161` (report template metadata) | IMPL-32 redefines "a tier" as two coordinates that resolve per card, which turns the adapter's rule that a verification card runs "at a tier at least as strong as the tier the card it verifies was implemented at" into a two-coordinate comparison. The implementation report is now required to record both coordinates and their provenance; the verification report has no field for either (`grep -c "Reasoning tier" impl-verify/SKILL.md` → 0), so the comparison the rule prescribes cannot be made from the two artifacts and survives only as self-assertion in prose — the exact failure `operator-findings-20260803-1435.md#OP-02` measured against the 1357 verify report. | Add a `**Reasoning tier applied:**` line to `impl-verify/SKILL.md`'s report-metadata template carrying the verification's own resolved model and effort and whether that effort was per-agent or inherited, and cite `references/runtime-execution.md`'s record list rather than restating it — this is the third home its own Warnings section predicted, so the citation form matters more here than the field does. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-01` | Number of tracked non-`docs/` Markdown files stating the session-wide-effort check in full, versus the number carrying its single-tier exemption | `git ls-files -z -- '*.md' \| xargs -0 grep -ln "can express every tier in the round" \| grep -v '^docs/'` and the same command with `"single-tier round needs no check"` | 2 files (`references/runtime-execution.md`, `start-impl/SKILL.md`) versus 1 file (`references/runtime-execution.md`) |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-02` | A test in `tests/test_lightweight_contract.py` asserting Step 2's two-coordinate/per-card rule and the session-wide-effort check | Delete `references/runtime-execution.md:60-61` and `:69-72` (Probe 1) and run `python3 -m unittest discover -s tests -t .`; the fix has landed when that deletion reddens at least one test | no such test exists — the deletion leaves 232/232 OK, and an exhaustive grep of `tests/` for the eight distinctive phrases the card landed returns zero assertions |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-03` | Occurrences of a resolved-tier record field in `impl-verify/SKILL.md`'s report-metadata template | `grep -c "Reasoning tier" impl-verify/SKILL.md` | 0 |

## Probes specified for the integrator

Run serially in a clean tree, reverting each before the next. None was executed by this session.

**Probe 1 — does anything guard IMPL-32's two Step-2 rules? (settles IV-02)**

- File: `references/runtime-execution.md`
- Edit: delete lines 60-61 (the bullet beginning "**A call that accepts a per-agent effort resolves
  the effort from the card's tier**") and lines 69-72 (the bullet beginning "**One session-wide
  effort is a constraint to check, not a default to accept.**"). Six lines total. Leave the
  intervening "**An inherited effort is a resolution decision**" bullet in place — it is IMPL-28's.
- Command: `python3 -m unittest discover -s tests -t .`
- Predicted reddened set: **none — 0 tests.** Expected output `Ran 232 tests … OK`.
- Reading: a green run confirms IV-02. A red run falsifies it; report which test and treat IV-02 as
  withdrawn.

**Probe 2 — does anything guard the symmetric Step-2 table? (settles the other half of IV-02)**

- File: `references/runtime-execution.md`
- Edit: replace lines 32-43 (preamble, two-column table, and the "never to silence" line) with the
  pre-card form, available verbatim at `git show 0a822e5:references/runtime-execution.md` lines
  28-36 — the three-column table whose Claude Code row reads "the sub-agent launch call's model /
  reasoning parameter" and whose third column reads "run at the session's own setting and record it".
  Do **not** revert the whole file: `0a822e5` also predates IMPL-31's re-wrap, and restoring that
  wrap would redden `test_the_adapter_states_the_verification_tier_floor` for a reason unrelated to
  this card and muddy the probe.
- Command: `python3 -m unittest discover -s tests -t .`
- Predicted reddened set: **none — 0 tests.** `test_every_declared_runtime_gets_a_tier_mapping` only
  requires a `|`-prefixed row containing each runtime label, which the old table also satisfies.

**Probe 3 — is the single-tier exemption load-bearing anywhere? (settles IV-01's second half)**

- File: `references/runtime-execution.md`
- Edit: delete the clause `; a single-tier round needs no check` from line 70.
- Command: `python3 -m unittest discover -s tests -t .`
- Predicted reddened set: **none — 0 tests.** This shows the exemption survives only in prose, which
  is why `start-impl`'s copy could drop it without any signal.

**Probe 4 — non-vacuity check for whatever guard IV-02 produces (for the fix round, not this one)**

- After the new assertion exists, re-run Probes 1, 2 and 3. Each must redden **at least one** test,
  and the reddened set for Probe 1 must include the new assertion by name. A guard that only goes
  red on Probe 1 but not on Probe 2 covers half the card; the repository has shipped that shape
  before.

## Recommendation

⚠️ **Requires fixes.** The card itself is complete — `verified`, 6/6 DoD, 100% completion — but three
holistic findings remain, two of them medium. Run
`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md`
to turn them into cards. IV-01 and IV-02 belong to the same agent and the same two files and should
land in that order; IV-03 is independent and can go anywhere.

## Suggested CLAUDE.md Updates

### Known Issues Updates

None. No card failed and no regression was found.

### Pattern Clarifications

- **Lifecycle / one-home rule:** CLAUDE.md's "One tier rule, three homes" note describes the `max()`
  rule's statement-plus-two-citations shape but does not say the shape applies to *every* rule the
  adapter owns. IMPL-32 added a second home of a different adapter rule in the same round without
  tripping anything. Worth stating that a rule the adapter owns is stated there once and cited
  elsewhere, so the next card in that file does not have to re-derive the convention.

### New Patterns to Document

None.

## Suggested Memory Updates

None — nothing personal or preference-shaped surfaced.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md`

## Integrator probe execution

Executed by the integrating session (not by this report's author), serially against the full
232-test suite at `215988a`, each file restored and `git status`-verified between probes. Every
prediction below was written before execution and every one matched.

| Probe | Predicted | Measured | Match |
|---|---|---|---|
| 1 — delete both IMPL-32 effort rules from `references/runtime-execution.md` | 0 reddened | `Ran 232 tests … OK` | ✅ exact |
| 2 — restore the pre-card three-column Step 2 table | 0 reddened | `Ran 232 tests … OK` | ✅ exact |
| 3 — delete the `; a single-tier round needs no check` clause | 0 reddened | `Ran 232 tests … OK` | ✅ exact |

All three settle **IV-02 as confirmed**: every rule IMPL-32 landed can be deleted, and the
two-coordinate table reverted to its pre-card form, without a single test noticing. Probe 3 also
settles IV-01's second half — the clause that diverges between the two copies is itself unguarded,
so nothing would catch the divergence widening.

Probe 4 (the non-vacuity re-run) is deliberately not executed here: it belongs to the round that
builds the guard, and running it now would prove nothing that probes 1–3 have not already proven.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-impl-report-20260803-1531.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md#IMPL-32`, IV-01, IV-02, IV-03
- State: `verified`
- Evidence: `215988a`; `python3 -m unittest discover -s tests -t .` → 232 tests OK and `python3 tools/skill_payload_budget.py` → exit 0, both re-run this session; `git log cc3ca4d..HEAD -- references/runtime-execution.md start-impl/SKILL.md` empty, so the verified text is the text the card landed
- Next: `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md`
