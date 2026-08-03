# Implementation Verification Report — the four tier-rule gaps found at launch

## Verification moment

- **Date:** 2026-08-03 21:06:22
- **Branch:** `main`
- **Commit:** `215988a` — docs: independent verification of the 1740 and 1741 rounds [IV-01]
- **Impl guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-impl-report-20260803-1531.md`
  (shared by four guides; read here for `IMPL-28`..`IMPL-31` only)
- **Source reports:** `docs/audits/operator-findings-20260803-1440.md` (OP-01, OP-02),
  `docs/audits/operator-findings-20260803-1435.md` (OP-01, OP-02)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.8.0

**Verification tier.** `high` — at least as strong as the strongest tier any card here was
implemented at (`IMPL-28`, `IMPL-29`, `IMPL-30` are `high`; `IMPL-31` is `standard`), per
`references/runtime-execution.md:53-54`, which is now real text rather than a hollow citation —
that being `IMPL-31`'s whole subject.

**Working-directory constraint.** A sibling verification ran concurrently in this same tree. No file
was modified, reverted, stashed, staged or committed by this round. Every probe that would require a
mutation is specified, not executed, under `## Probes specified for the integrator` — the repository's
own rule that the probe belongs to whoever integrates the round.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 4 (100%) |
| ⚠️ Partial | 0 |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 18 |
| DoD points met | 18 (100%) |
| Tests required by the cards | 0 (no card carries a Test-scenarios section) |
| Tests guarding the shipped rules | 2 of 4 cards (`IMPL-30`, `IMPL-31`); 0 for `IMPL-28`, `IMPL-29` |
| Tests passing | 232 / 232 (`python3 -m unittest discover -s tests -t .`) |
| Branch coverage (changed files) | N/A — all four cards changed Markdown only |
| Mutation score (changed files) | N/A — no mutation tool configured |
| New findings (holistic audit) | 2 (1 medium, 1 low) |

## Completion score: 100%

`(4 × 1.0 + 0 × 0.5) / (4 − 0) × 100`. Every DoD bullet in all four cards is met on the tree at
`215988a`. The findings below are about what happens **after** this round, not about unmet DoD.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-28` | verified | `cc3ca4d`; `references/runtime-execution.md:62-68` reframes the inherited effort and carries the effort-rejecting-model carve-out; `start-impl/SKILL.md:66-72` demands the orchestrator's own model and effort pre-launch; template field at `start-impl/SKILL.md:308` forbids bare "inherited"; `python3 tools/skill_payload_budget.py` exit 0; delivery family 65,983 B / 71,000 B. No regression guard — see `IV-01` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-29` | verified | `cc3ca4d`; `references/runtime-execution.md:13-20` enumerates every launch call, states why the choice is a lever, and keeps the one-call case to a line; `:36-43` keeps the Step 2 table single-valued; `:202` and `start-impl/SKILL.md:307` require recording which call was used and why; diff at `cc3ca4d` introduces no tool/API/vendor name and `test_the_adapter_resolves_tiers_against_the_live_environment` passes. No regression guard — see `IV-01` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-30` | verified | `cc3ca4d`; the `max()` wording is gone from `start-impl/SKILL.md:79-85`, replaced by two citations; independently re-run repo-wide grep finds it in `references/runtime-execution.md` alone outside `docs/`, `tests/` and `CHANGELOG.md`; `test_the_uplift_rule_has_exactly_one_home` is a derived sweep over 59 tracked instruction files (all 19 `SKILL.md`, 33 `references/*.md`) and is two-sided by construction |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-31` | verified | `0a822e5`; `references/runtime-execution.md:53-54` states the rule; `impl-verify/SKILL.md:21-23` untouched by this card and its citation now resolves; `test_the_adapter_states_the_verification_tier_floor` fails if the line goes. The line survived Round 3's edits to the same file (`git diff 0a822e5..HEAD` on that hunk: re-wrapped, wording unchanged). Guard is wrap-coupled — see `IV-02` |

---

## Per-card verification

### IMPL-28 — The orchestrating session's effort is a resolution decision ✅

**Status:** Implemented as planned, in `cc3ca4d`, across both files in Scope. Every DoD bullet holds
on the tree at `215988a`; nothing in the 5.8.0 round touched either file
(`git diff 41eb391..HEAD -- references/runtime-execution.md start-impl/SKILL.md` is empty).

**DoD checklist:**

- [x] The adapter no longer calls the inherited effort a degradation, and states the consequence —
      `references/runtime-execution.md:62-68`. The retired sentence ("the effort half degrades to
      the session's own setting and is recorded as degradation") is gone from `:109-114`, verified
      against the `cc3ca4d` diff, and a grep for `degrad` in the file now hits only the tier-mapping
      fallback (`:73-74`), the advisory table's generic record rule (`:87`) and the report list
      (`:208`) — none of them about the inherited effort.
- [x] `start-impl` requires the orchestrating session's own model **and** effort pre-launch —
      `start-impl/SKILL.md:66-72`, a new paragraph sitting beside the runtime and workspace-mode
      resolution, exactly where the source finding asked for it.
- [x] The impl-report template's tier field asks for a named effort value —
      `start-impl/SKILL.md:308`: "the model and effort it resolved to — both named, never the word
      \"inherited\" on its own — and whether that effort was per-agent or came from the orchestrating
      session". The card says "per agent"; the template says "per workstream", which is the same
      population because `start-impl` launches exactly one agent per workstream (`:79`).
- [x] No vendor tool or API name introduced, and "enumerate at run time" not weakened — read the
      whole `cc3ca4d` hunk: the added text names only parameters ("workspace-isolation",
      "per-agent model", "per-agent reasoning-effort") and costs ("an explicit user opt-in, a
      different execution model, a different failure mode"). `:47` still reads "Enumerate the accepted
      values at run time; do not carry a list in this file", and
      `test_the_adapter_resolves_tiers_against_the_live_environment` still passes.
- [x] Payload budget green; delivery family under its ceiling — `python3 tools/skill_payload_budget.py`
      exits 0 (`start-impl` 22,027 B); `tests/fixtures/skill-behaviour/context-budget.json` records
      delivery at 65,983 B against a 71,000 B ceiling and `test_no_invocation_exceeds_its_family_ceiling`
      passes. The ceiling was re-floored 64,000 → 71,000 at integration under the fixture's own
      measured × 1.10 headroom rule; noted in the holistic audit.

**Edge cases:**

- ✅ A model that rejects `effort` acquires no implied value — `:67-68`, "It applies only to models
  that accept an effort — one that rejects `effort` never acquires an implied value from this rule."
- ✅ A call that *does* take effort is unaffected — the inherited rule is scoped ("Where the chosen
  call carries no effort parameter"), and the per-agent case is its own bullet at `:60-61`.

**Tests:** none required by the card, and none exist. No phrase from this card appears anywhere in
`tests/`; see `IV-01`.

**Architecture:** ✅ Both files are in Scope; no third file was touched by this card.

**Notes:** the round applied the rule to itself — the implementation report's `## Runtime resolution`
section names "Opus 5 at `xhigh`, operator-set" for the orchestrating session and resolves each tier
to a named model and a named effort. That is evidence the rule is usable, not evidence it is guarded.

### IMPL-29 — Detect tier selectors per launch call, not per runtime ✅

**Status:** Implemented as planned, in `cc3ca4d`, in the single file in Scope.

**DoD checklist:**

- [x] Step 1 asks the selector question per launch call and says why the choice matters —
      `references/runtime-execution.md:13-20`. The old binary "The agent API… Two questions decide
      everything below" is replaced by "**Every call that launches a sub-agent** — not \"the agent
      API\"", with the lever stated explicitly: "the weaker call silently drops a coordinate from
      every tier in the round".
- [x] Step 2's table still resolves a single tier unambiguously once a call is chosen — `:36-43`.
      The old "If no selector exists" column is gone, replaced by one sentence ("A coordinate the
      chosen call cannot carry falls to the rules below, never to silence") that routes to the
      rules; `test_every_declared_runtime_gets_a_tier_mapping` still finds a row for both declared
      runtimes.
- [x] No tool, API or vendor name that did not appear before — the `cc3ca4d` hunk adds none, and the
      pre-existing generic phrase "agent API" survives only in the Step 2 table rows it was already in.
- [x] The report must record which call was used and why — `:202` ("which sub-agent launch call was
      used, and why, when the session offered more than one") and the template field
      `start-impl/SKILL.md:307`.
- [x] Payload budget green — as above.

**Edge cases:**

- ✅ A one-call runtime is not made to write a paragraph — `:20`, "One call is the common case and
  answers all of this in a line."

**Tests:** none required, none exist. The implementation report's evidence cell for this card reads
"Step 1 enumerates every launch call; vendor-neutrality test still green" — the second clause names a
test that passes identically with this card reverted, so it is not evidence about this card. See `IV-01`.

**Architecture:** ✅ Single file, in Scope.

### IMPL-30 — Close the third home of the `max()` rule ✅

**Status:** Implemented as planned, in `cc3ca4d`, in the same commit and by the same agent as the
`IMPL-25` it depends on. This is the strongest-guarded card of the four.

**DoD checklist:**

- [x] `start-impl` no longer presents `max()` as a free, unrecorded resolution — the `cc3ca4d` diff
      removes "at the resolved tier (mixed cards take the highest; a card with no tier defaults to
      `high`)" and replaces it with `start-impl/SKILL.md:79-85`, which states the record obligation
      ("the `Reasoning tier applied` field must then name the uplifted cards and the round boundary
      the split would have cost: the uplift is recorded, never free").
- [x] The three homes agree, one statement and two citations — planner `impl-guide/SKILL.md:118-125`
      (forbids the bare range, then "How such a bundle resolves at execution is the adapter's rule
      (`references/runtime-execution.md` Step 2)"); adapter `references/runtime-execution.md:55-59`
      (the only statement, self-declared: "This is the only home of that rule; planner and executor
      cite it"); executor `start-impl/SKILL.md:82-85` (cites the same section). Pinned by
      `test_the_adapter_owns_the_kept_bundle_resolution` and
      `test_planner_and_executor_cite_the_adapter_for_a_kept_bundle`.
- [x] A grep finds the wording in one place — re-run independently, not taken from the report:
      `grep -rl "max()\|take the highest"` over the repository returns
      `references/runtime-execution.md` plus `CHANGELOG.md`, six files under `docs/`, and
      `tests/test_lightweight_contract.py`. Those three groups are the sweep's declared historical /
      fixture exemption class, so the active-instruction answer is exactly one file.
- [x] Payload budget green; delivery family under its ceiling — as above.

**Edge cases:**

- ✅ "a card with no tier defaults to `high`" survives as its own rule — `start-impl/SKILL.md:80`.

**Tests:** `tests/test_lightweight_contract.py:898-914`
(`ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`). Adversarially checked:

- **Breadth is real, not a curated list.** Re-ran the helper in-process:
  `tracked_markdown_records()` yields 398 tracked `*.md`; `active_instruction_markdown()` keeps 59,
  including all 19 `SKILL.md` and 33 `references/*.md`. The `assertGreater(len(paths), 20)` guard
  makes a silently-narrowed sweep fail rather than pass vacuously.
- **Two-sided by construction.** The assertion is `assertEqual(homes, ["references/runtime-execution.md"])`,
  so deleting the rule yields `[]` and planting a fourth home yields two entries; both fail. This is
  the derivation-from-the-invariant shape CLAUDE.md demands, not a list of already-clean files.
- **The exemption is a class with a stated reason**, and it was widened *at integration* after the
  5.7.0 CHANGELOG entry tripped it — the deviation is recorded (impl report, Deviation 8) and the
  docstring now explains the class instead of enumerating directories.
- **Known limit, not a defect:** the sweep matches wording (`max()`, "take the highest"), so a fourth
  home phrased differently escapes it. The DoD asks for exactly that grep, so this is in-scope
  behaviour, not a gap.

Probes D and E below prove both directions; they are specified, not run.

**Architecture:** ✅ Single file in Scope (`start-impl/SKILL.md`); the ownership widening the source
finding asked for at launch was honoured — Agent 14's file list gained exactly that one path.

### IMPL-31 — Put the verification-tier rule where its citation points ✅

**Status:** Implemented as planned, in `0a822e5` (Round 2, one round ahead of the Round-3 cards that
edit the same file — the dependency the guide declares).

**DoD checklist:**

- [x] The adapter states the verification-tier rule once — `references/runtime-execution.md:53-54`,
      immediately below the "Never use it for planning or verification cards" bullet, which is where
      the source finding said it belonged.
- [x] `impl-verify/SKILL.md` is unchanged and its citation now resolves — the citing sentence at
      `impl-verify/SKILL.md:21-23` is byte-identical to its pre-round text. The file's only change
      inside the round was `0faf8af` (Round 1, `IMPL-15`, removing a duplicated trigger phrase from
      the frontmatter description) — a different card, landing before this one, nowhere near the
      citation.
- [x] The rule appears in exactly one non-historical place — met on the reading the card's own
      "What to do" fixes: one **home** (the adapter) plus one **citing line** (`impl-verify`), which
      step 2 explicitly orders preserved. Read literally, the bullet and step 2 contradict each
      other, because the citing line necessarily restates the rule. Both texts agree today and both
      halves are pinned (`test_the_adapter_states_the_verification_tier_floor` and
      `test_delivery_skills_speak_the_three_tier_vocabulary`), so the drift the bullet guards against
      is covered. Recording the tension rather than downgrading the card.
- [x] Payload budget green — as above.

**Edge cases:**

- ✅ Not generalised into a pointer-hygiene checker. Nothing in the round adds one; the source
  finding's "only if a second instance is measured" condition was respected. I looked for a second
  instance while verifying and found none.

**Tests:** `tests/test_lightweight_contract.py:811-819`. It fails if the sentence is removed (Probe F)
— and also if the sentence is merely re-wrapped (Probe G), which is `IV-02`.

**Architecture:** ✅ Single file in Scope; the round's cross-file check ("IMPL-31's line survived
Round 3's edits to the same file") is independently confirmed at `215988a`.

---

## Holistic audit

### Consistency across cards — ✅

The four cards land one coherent rule set. Step 1 enumerates calls (`IMPL-29`), Step 2 resolves both
coordinates and names the inherited-effort case a decision (`IMPL-28`), the executor stops maxing
silently and cites instead of restating (`IMPL-30`), and the adapter now carries the one tier rule a
whole skill was citing it for (`IMPL-31`). No card contradicts another, and the Round-2 line survived
Round 3.

Two observations, neither a finding:

- **The "what the report must record" list now has two homes** — `references/runtime-execution.md:200-209`
  and `start-impl/SKILL.md:307-308` — and both were deepened this round. I compared them clause by
  clause: they agree, except the adapter also asks *how* the runtime was detected, which the template
  compresses to "{detected runtime}". At two occurrences the Rule of Three says leave it; the
  implementation report already flags it as the 2-occurrence mark.
- **The implementation report does not carry a field literally named `Reasoning tier applied`** — it
  replaces the Summary field with a fuller `## Runtime resolution` section that satisfies every clause
  the field asks for (launch call chosen and why, per-tier model and effort by name, session effort
  named, no uplift and that stated, no off-table card, every agent's HEAD). `start-impl/SKILL.md:83`
  refers to that field by name, so a reader searching the report for it finds nothing — but the
  substance is present and strictly richer, so this is a shape divergence, not a gap.

### Regressions — ✅

- `python3 -m unittest discover -s tests -t .` → **232 tests, OK** at `215988a`.
- `python3 tools/skill_payload_budget.py` → exit 0; largest `design-prototype` 39,579 B under its one
  reviewed exemption; `start-impl` 22,027 B.
- Neither `references/runtime-execution.md` nor `start-impl/SKILL.md` changed after the round's
  version-bump commit `41eb391`, so nothing in the 5.8.0 expected-effects round can have eroded these
  four cards.
- No earlier committed verification report marked any of these four cards `verified`. The only prior
  round that could have — `…-1430-verify-report-20260803-1721.md` — explicitly scopes them out and
  emitted `IV-04` naming them unverified. This report contains no downgrade, so no `IV-nn` regression
  row is owed under the optimistic-closure rule.

### Missed aspects — ⚠️

Both source reports' fixes are fully reflected in the cards, and the cards are fully reflected in the
artifacts. What is missed is one level down: `docs/audits/operator-findings-20260803-1440.md`'s two
rows are the *silent* half of tier resolution — the previous round produced a compliant-looking record
while every agent ran a coordinate low, and nothing detected it. The fix for that is a rule; the fix
for the rule's own erosion is a guard, and the two cards carrying those rules got none. That is `IV-01`.

`docs/audits/operator-findings-20260803-1435.md`'s two rows are fully addressed, both with guards.

### Implementation cleanliness — ✅

Markdown-only round for these four cards. No debug residue, no commented-out text, no TODO. The
retired wording was removed rather than left beside the replacement — checked in the `cc3ca4d` diff
for all three replaced passages (Step 1's binary question, Step 2's "If no selector exists" column,
the advisory table's effort-degradation bullet, and `start-impl`'s `max()` clause). Documentation
handoffs (CLAUDE.md, README, AGENTS) were applied by the orchestrator at integration.

### Quality metrics — N/A

All four cards changed Markdown only, so branch coverage and mutation score do not apply to their
changed files. The repository-level floors (`references/finding_guard.py` 82%, `tools/*` 47%) are
unaffected by this round's Markdown edits and the full suite is green.

### Security & performance of new code — N/A

No executable code changed under these four cards.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Unguarded rule | ⚠️ med. | IMPL-28, IMPL-29 | `references/runtime-execution.md:13-20`, `:62-72`, `:202`; `start-impl/SKILL.md:66-72`, `:307-308`; `tests/test_lightweight_contract.py` | Every rule these two cards add is unguarded: an exhaustive grep of `tests/` for nine distinctive phrases from them — `launch call`, `per-agent`, `choice of call`, `resolution decision`, `State your own`, `Reasoning tier applied`, `Runtime and workspace mode`, `off-table`, `session-wide` — returns **zero hits**, so deleting any of them leaves all 232 tests green. Their two siblings in the same commit both got guards (`IMPL-30` a derived 59-file sweep, `IMPL-31` a literal assertion), which makes this a gap in the round rather than a house style. The defect class being fixed is silent by definition — a round that records a compliant-looking model list while every agent ran one coordinate below its calibrated combination — so an eroded rule reproduces the original finding with no signal. The implementation report's own evidence cell for `IMPL-29` ("vendor-neutrality test still green") names a test that passes identically with the card reverted: evidence that cannot fail. | Add assertions to `RuntimeExecutionContractTests` in `tests/test_lightweight_contract.py`, whitespace-normalized via `" ".join(text.split())` like `test_the_adapter_owns_the_kept_bundle_resolution`: (a) Step 1 enumerates every call that launches a sub-agent and names the choice of call a tier-resolution lever; (b) the adapter calls an inherited effort a resolution decision, not a degradation, and carves out models that reject `effort`; (c) `start-impl` requires the orchestrator's own resolved model and effort before launching; (d) the report-record list demands which launch call was used and forbids bare "inherited". Settle each with Probes A–C — a guard whose reverted rule leaves it green is the failure this repository has now shipped four times. |
| IV-02 | Brittle guard | 💡 low | IMPL-31 | `tests/test_lightweight_contract.py:811-819`; `references/runtime-execution.md:53-54` | The guard for `IMPL-31`'s rule is a raw `assertIn` over unnormalized file text, so it pins the sentence's **physical line break**, not its wording: `references/runtime-execution.md:53` must stay one 112-character line. To keep it that way the reference carries an in-band instruction to its own editors — "(`impl-verify/SKILL.md` cites this line; keep the sentence unbroken.)" — i.e. a content file on the delivery family's mandatory path now carries a formatting constraint that exists only to serve a test's implementation detail. This already cost one re-wrap during the round (impl report, Deviation 6). A purely cosmetic re-wrap is indistinguishable from a deletion, and the standing risk is that the next person to see the redness relaxes the assertion instead of restoring the wrap. The sibling assertion 100 lines later already normalizes whitespace. | Normalize before matching — `self.assertIn("A verification card resolves at a tier at least as strong as the tier the card it verifies was implemented at", " ".join(reference.split()))` — then delete the in-band "keep the sentence unbroken" clause from `references/runtime-execution.md:54` and re-wrap the sentence to the file's prose margin. Confirm with Probe G that the re-wrap no longer reddens the suite while Probe F (deleting the rule) still does. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md#IV-01` | a test in `tests/test_lightweight_contract.py` that fails when `references/runtime-execution.md:62-68` (the inherited-effort rule), `:13-20` (Step 1's per-call enumeration) or `start-impl/SKILL.md:66-72` (the pre-launch effort statement) is reverted to its `1acf2c3` text | run Probes A, B and C from `## Probes specified for the integrator`; each reverts one rule and runs `python3 -m unittest discover -s tests -t .` | no such test exists — `grep -rn "launch call\|per-agent\|choice of call\|resolution decision\|State your own\|Reasoning tier applied\|off-table\|session-wide" tests/` returns 0 hits at `215988a` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md#IV-02` | whether `tests/test_lightweight_contract.py::RuntimeExecutionContractTests::test_the_adapter_states_the_verification_tier_floor` survives a word-preserving re-wrap of `references/runtime-execution.md:53-54` | run Probe G — re-wrap the two lines without changing a word, then `python3 -m unittest tests.test_lightweight_contract.RuntimeExecutionContractTests` | fails on the re-wrap: the assertion at `tests/test_lightweight_contract.py:815-819` matches raw file text and line 53 is a single 112-character line; `references/runtime-execution.md:54` carries the in-band instruction that exists to prevent exactly this |

---

## Probes specified for the integrator

Not executed here — a sibling verification shared this working directory. Run them **serially**, on a
clean tree, restoring with `git checkout --` (or `git stash pop`) between each. Baseline for every
prediction: 232 tests, OK at `215988a`.

**Probe A — `IMPL-28`'s adapter rule is unguarded (expected: no guard fires).**

```
edit:    references/runtime-execution.md — delete lines 62-68, the whole bullet beginning
         "- **An inherited effort is a resolution decision, not a degradation.**" through
         "…never acquires an implied value from this rule."
command: python3 -m unittest discover -s tests -t .
predict: 232 tests run, 0 failures. The rule's deletion is invisible to the suite.
         Any failure at all falsifies IV-01 for this half — record which test fired.
restore: git checkout -- references/runtime-execution.md
```

**Probe B — `IMPL-28`'s executor rules are unguarded (expected: no guard fires).**

```
edit:    start-impl/SKILL.md — delete lines 66-72 (the paragraph beginning
         "**State your own resolved model and effort before launching**"), and replace line 308 with
         "- **Reasoning tier applied:** {per workstream, plus any tier that degraded and to what}"
         (its pre-card text, from `git show 1acf2c3:start-impl/SKILL.md`).
command: python3 -m unittest discover -s tests -t .
predict: 232 tests run, 0 failures.
restore: git checkout -- start-impl/SKILL.md
```

**Probe C — `IMPL-29` is unguarded (expected: no guard fires).**

```
edit:    references/runtime-execution.md — replace lines 13-20 with Step 1 item 1 as it stood at
         1acf2c3 ("1. **The agent API.** Is there a call that launches a sub-agent at all? …"),
         and delete line 202 ("- which sub-agent launch call was used, and why, …").
command: python3 -m unittest discover -s tests -t .
predict: 232 tests run, 0 failures — including
         test_the_adapter_resolves_tiers_against_the_live_environment, the test the implementation
         report cites as this card's evidence.
restore: git checkout -- references/runtime-execution.md
```

**Probe D — `IMPL-30`'s sweep fires on a planted fourth home (expected: it reddens).**

```
edit:    ux-review/SKILL.md — append one line at end of file: "Mixed cards take the highest."
command: python3 -m unittest discover -s tests -t . 2>&1 | tail -20
predict: exactly 1 failure of 232 —
         ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home, with
         AssertionError: Lists differ: ['references/runtime-execution.md', 'ux-review/SKILL.md']
         != ['references/runtime-execution.md'].
         The ~30-byte delta cannot move the payload budget (ux-review 29,554 B of 30,000 B) or the
         experience-family ceiling (105,515 B of 117,000 B), both of which assert a cap, not equality.
restore: git checkout -- ux-review/SKILL.md
```

**Probe E — `IMPL-30`'s sweep fires when the home itself goes (expected: it reddens).**

```
edit:    references/runtime-execution.md line 57 — change "the `max()` a bare tier range hides"
         to "the uplift a bare tier range hides". Change nothing else; the rest of the rule stays.
command: python3 -m unittest discover -s tests -t . 2>&1 | tail -20
predict: exactly 1 failure of 232 — test_the_uplift_rule_has_exactly_one_home, with homes == []
         against ['references/runtime-execution.md'].
         test_the_adapter_owns_the_kept_bundle_resolution stays green, because the clauses it pins
         ("runs at the strongest tier among its cards", "the round boundary the split would have
         cost") are untouched — which is the point: the two assertions guard different halves.
restore: git checkout -- references/runtime-execution.md
```

**Probe F — `IMPL-31`'s guard fires when the rule goes (expected: it reddens).**

```
edit:    references/runtime-execution.md — delete lines 53-54 (the verification-card bullet).
command: python3 -m unittest discover -s tests -t . 2>&1 | tail -20
predict: exactly 1 failure of 232 —
         RuntimeExecutionContractTests.test_the_adapter_states_the_verification_tier_floor.
restore: git checkout -- references/runtime-execution.md
```

**Probe G — `IV-02`: the same guard also fires on a word-preserving re-wrap (expected: it reddens,
which is the defect).**

```
edit:    references/runtime-execution.md — re-wrap lines 53-54 without changing a single word:
         line 53 -> "- A verification card resolves at a tier at least as strong as the tier the card it verifies was"
         line 54 -> "  implemented at, and never at `economy`. (`impl-verify/SKILL.md` cites this line; keep the sentence unbroken.)"
command: python3 -m unittest tests.test_lightweight_contract.RuntimeExecutionContractTests -v
predict: exactly 1 failure —
         test_the_adapter_states_the_verification_tier_floor — with the rule's wording fully intact.
         A cosmetic re-wrap is indistinguishable from Probe F's deletion; that is IV-02.
         After IV-02's fix, this probe must go green while Probe F must still redden.
restore: git checkout -- references/runtime-execution.md
```

---

## Recommendation

⚠️ **Requires fixes** — 2 findings. All four cards are implemented to their Definition of Done and
none needs re-implementation; what is missing is a regression guard for the two cards that shipped
without one, and one brittle assertion. Run
`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md`
in a fresh session to turn `IV-01` and `IV-02` into cards. Both are `standard`-tier, single-file,
test-only work.

## Suggested CLAUDE.md Updates

None. The conventions this round exercised are already recorded: the derived-guard rule, the
revert-probe rule, and the "probe belongs to whoever integrates the round" rule are all in Gotchas,
and `IV-01` is an instance of them rather than a new pattern. The one candidate — "a rule shipped in
a skill or reference needs an assertion that fails when it is deleted" — is better carried by the
`IV-01` card than by a fifth restatement in CLAUDE.md.

## Suggested Memory Updates

None.

## Next step

`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md`

## Integrator probe execution

Executed by the integrating session (not by this report's author), serially against the full
232-test suite at `215988a`, each file restored and `git status`-verified between probes. Every
prediction below was written before execution and every one matched.

| Probe | Predicted | Measured | Match |
|---|---|---|---|
| A — delete the inherited-effort bullet (`references/runtime-execution.md`) | 0 of 232 | `Ran 232 tests … OK` | ✅ exact |
| B — delete `start-impl/SKILL.md`'s resolved-model-and-effort paragraph | 0 of 232 | `Ran 232 tests … OK` | ✅ exact |
| C — restore the pre-card Step 1 item 1 and drop the launch-call record line | 0 of 232 | `Ran 232 tests … OK` | ✅ exact |
| D — plant `Mixed cards take the highest.` in `ux-review/SKILL.md` | exactly 1: `test_the_uplift_rule_has_exactly_one_home` | `failures=1`, exactly that test | ✅ exact |
| E — reword the uplift rule's only home | exactly 1: same test, `homes == []` | `failures=1`, exactly that test | ✅ exact |
| F — delete the verification-tier rule | exactly 1: `test_the_adapter_states_the_verification_tier_floor` | `failures=1`, exactly that test | ✅ exact |
| G — re-wrap the verification-tier rule, no word changed | exactly 1: the same test, rule intact | `failures=1`, exactly that test | ✅ exact |

A, B and C settle **IV-01 as confirmed**: every rule IMPL-28 and IMPL-29 added is deletable in
silence. C is the sharpest — it also reverts the artifact the implementation report cited as
IMPL-29's evidence, and the suite stays green, so that evidence cell names a test that cannot fail
for this card.

D and E prove IMPL-30's guard is genuinely two-sided: it reddens both when a second home appears and
when the only home is reworded away. That is the strongest guard of the four cards, and it is the
shape the other three should have had.

F and G together settle **IV-02 as confirmed**: the same single test reddens whether the rule is
deleted (F) or merely re-wrapped with every word intact (G). The assertion pins the physical line
break, which is why the file carries an in-band "keep the sentence unbroken" instruction on the
delivery family's mandatory path.

## Handoff

- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-impl-report-20260803-1531.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#{IMPL-28,IMPL-29,IMPL-30,IMPL-31}`, IV-01, IV-02
- State: `verified`
- Evidence: `cc3ca4d` and `0a822e5` read directly (not via the implementation report); `python3 -m unittest discover -s tests -t .` → 232 tests OK at `215988a`; `python3 tools/skill_payload_budget.py` → exit 0; independent repo-wide grep puts the `max()` wording in one active-instruction file; the `IMPL-30` sweep measured in-process at 59 files including all 19 `SKILL.md`
- Next: `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md`
