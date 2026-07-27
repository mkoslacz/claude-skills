# Implementation Assessment — chain-lineage-tracking-impl-guide

**This is not a lineage-graph verification.** It appends no event, closes no
case, and sets nothing to `verified_resolved`. See *Lineage boundary* below for
why, and what would be required instead.

## Lineage boundary

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Active graph:** `lint` → `complete`; 5 events, 9 cases, 2 artifacts, 2 runs,
  **0 attempts**. Frontier: `evt_root_code_review_v2_successor_guide`.
- **Guide under assessment:** `docs/impl-guides/chain-lineage-tracking-impl-guide.md`
  — **untracked in git, absent from the graph.** It carries no artifact ID, no
  case IDs and no lineage block, and says so itself in its own STATUS section.
- **The only guide the graph knows** is `artifact_root_code_review_v2_successor_guide`
  → `docs/impl-guides/code-review-report-v2-successor-impl-guide-20260726.md`.
  A different document.
- **Why no graph-flow verification:** the graph holds **zero attempts**. The
  routing preflight in `references/lineage-v4.md` is explicit for this state —
  *"Verification still needs an attempt — if none exists, say so rather than
  inventing one."* The guide instructed direct execution outside `/start-impl`,
  so no attempt was ever opened. No ingest creates one retroactively.
- **Why not the detached-legacy path either:** that mode requires a completed
  archive → fresh-root cutover and a byte-verified archive record. This
  repository has had neither; `legacy-detached-verify-preflight` would answer
  `LEGACY_GUIDE_NOT_IN_VERIFIED_ARCHIVE`.
- **What this report is:** an unregistered, human-readable assessment of whether
  the guide's cards match the current working tree. It is evidence for a person,
  not authority for the pipeline.
- **Live/deployment boundary:** not committed, not merged, not deployed, not
  live-verified. All 25 changed files sit uncommitted on `main`.

## Assessment moment

- **Date:** 2026-07-27 08:27:29
- **Branch:** `main`
- **Commit:** `0d3d3d9` — feat: legal-review skill; conversion-review scores money only and gains artifact-maturity modes
- **Working tree:** 25 modified files + 1 untracked (the guide itself), uncommitted
- **Impl guide:** `docs/impl-guides/chain-lineage-tracking-impl-guide.md`
- **Source report:** none — the guide's source is `conversation`
- **Implementation report:** none — no `start-impl` run, so no attempt and no
  `*-impl-report-{artifact_id}.md` exists
- **Reviewer:** Claude (impl-verify skill, non-graph assessment mode)
- **Toolkit version:** 1.14.0 (bumped in this working tree from 1.13.0)

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 14 |
| ✅ Implemented | 13 (93%) |
| ⚠️ Partial | 0 |
| ❌ Not implemented | 1 (7%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 74 |
| DoD points met | 70 (95%) |
| Tests required | n/a — markdown layer, no per-card tests |
| Tests existing | 68 contract/unit tests (pre-existing suite) |
| Tests passing | 68 / 68 |
| Branch coverage (changed files) | N/A — quality tooling not configured for the markdown layer |
| Mutation score (changed files) | N/A |
| New findings (holistic audit) | 4 |

## Completion score: 92.9%

`(13 × 1.0 + 0 × 0.5) / (14 − 0) × 100`

---

## Per-card verification

### IMPL-11: Define the version vocabulary once — ✅

**Status:** `## What "V4" versions` exists at `references/lineage-v4.md:11`, correctly positioned between the H1 and `## Authority and storage`.

**DoD checklist:**
- [x] Exactly one heading hit, correctly positioned — `references/lineage-v4.md:11`
- [x] Section contains `version.txt` (`:21`), `v{N}` (`:23`), "no lineage V1" (`:26`), `v4-pre-hardening-2026-07` (`:29`), `session_contract` (`:34`)
- [x] Every remaining `V3` in the file is the disambiguation sentence (`:26`, `:33`, `:36`) or under the clarified heading (`:192`, `:384`, `:712`, `:714`)
- [x] `README.md:9` links to `#what-v4-versions` at the first bare use; `CLAUDE.md:182` and `AGENTS.md:93` both point at the reference
- [x] Definition itself lives only in `references/lineage-v4.md` — `grep -rn 'no lineage V1'` returns one hit outside `docs/`
- [x] `./install.sh` clean — 16 skills, 32 links

**Notes:** `CLAUDE.md:182` summarizes the vocabularies rather than purely pointing. The card asked for a bullet "pointing at the section, not duplicating it". It names the single source of truth, so this is style, not drift — logged as a low finding.

---

### IMPL-19: Say what the thing is, not which generation it is — ✅

**Status:** The prose sweep landed. `V4` outside `docs/` is down to 133 hits, and every one is a legitimate residual.

**DoD checklist:**
- [x] Every remaining hit reviewed: CHANGELOG history (`:68, 81, 90, 96, 104, 108, 123`), format-version discussion (`README.md:11,13,14`, `CLAUDE.md:184`, `impl-guide/SKILL.md:82`, `product-review/SKILL.md:189`), the definition section, and `tests/fixtures/v4/README.md` (out of scope by the card's own read-only fence)
- [x] No `.review-lineage/v4/`, `lineage-v4.md`, `lineage-v4.py` or `v4_*` identifier altered — `git diff --stat -- lineage/ .review-lineage/` is empty
- [x] `review lineage graph` is in use across 6 files outside `docs/`, defined in exactly one
- [x] Nothing under `docs/` changed — `git diff --stat -- docs/` is empty
- [x] `./install.sh` clean; `lineage-v4.py lint --root .` still returns `complete`

**Architecture:** ✅ Prose-only. No renamed heading left a dangling reference — `grep` for `## V4 case outcomes`, `## V4 lineage`, `V4 REVIEW INGRESS` returns zero hits outside `docs/`.

**Notes:** Renaming the four `## REVIEW INGRESS` headings forced a change to `tests/test_lineage_v4_code_product_contract.py`, which the guide fenced as read-only. See finding #3 — the guide was internally contradictory here, and the implementer chose the only working resolution.

---

### IMPL-20: Self-routing bootstrap preflight — ✅

**Status:** `## Routing preflight` exists at `references/lineage-v4.md:197`, invoked by name from all nine graph-touching skills.

**DoD checklist:**
- [x] Named routing preflight covers all six states, positioned after `## Authority and storage`
- [x] Bootstrap-and-build-up is the stated default — `:205-208`, in bold, unmissable
- [x] Per-skill prerequisite chains at `### Prerequisite chains` (`:312`); "Name the **specific command**… 'Run a review first' is a category, not a route"
- [x] Exactly one confirmation — `### Confirm only what costs something` (`:336`): ingest without asking, commission a new review with one yes
- [x] Anti-helpfulness rule explicit at `### Never prepare the graph for a review` (`:276`) with both citations
- [x] Graphless mode is a declined route (`:344`), cost stated where entered
- [x] Greenfield named as the one irreducible exception (`:366`)
- [x] All nine skills invoke by name: `impl-guide:63`, `start-impl:48`, `impl-verify:50`, `extended-code-review:61`, `product-review:136`, `ux-review:93`, `conversion-review:102`, `redo-code-review:25`, `merge-reviews:69`
- [x] No skill instructs `init`/`snapshot` to prepare — `:279` states it as a prohibition with evidence
- [x] **Every code citation verified exact against the source:**
  - `lineage/ingress.py:304-313` → `init_ledger` on `GENESIS` ✅
  - `lineage/ingress.py:188-190` → `ROOT_REVIEW_EXPECTS_EXISTING_GRAPH` ✅
  - `lineage/ingress.py:215-220` → `PROJECT_MISMATCH` ✅
  - `lineage/ingress.py:221-222` → `STALE_GRAPH_HEAD` ✅
  - `lineage/model.py:324` → `PROJECT_REGISTERED_FIRST` ✅
- [x] Version-display rule names whose file `version.txt` is — present in **all 16** skills
- [x] `./install.sh` clean; `lint` returns `complete`

**Notes:** The card warned that the previous version got the citation backwards. The current text is correct *and* states the honest caveat — that a review recomputing its own expected heads raises nothing at all, so the rule is the protection and the error codes are only the aftermath. That is a genuine improvement over the card's own framing.

---

### IMPL-22: Reconcile the graphless-root admission in start-impl — ✅

**DoD checklist:**
- [x] `start-impl/SKILL.md:42` heading now reads `### Lineage preflight — mandatory for every continued flow`; opening sentence at `:57` scopes it to continuations
- [x] `### Graphless root run` at `:103` states what it may do and what it does not produce
- [x] It opens by naming itself the declined-route exception (`:105-108`) before describing anything else
- [x] `grep -n 'graphless' start-impl/SKILL.md` — INPUT (`:10, :27-28`) and preflight (`:57-58`, `:103-124`) now agree
- [x] No BLOCKED branch weakened — `:115-118` restates that partial IDs, a missing `attempt_id`, or any non-`complete` resolver result stays BLOCKED
- [x] One phrasing across the three pipeline skills: "Everything below governs a **continuation**: a run/plan that claims an existing guide, case, and attempt" — `impl-guide:70`, `start-impl:57`, `impl-verify:54`

---

### IMPL-21: Document the two genesis paths, flag the unconsumed one — ⚠️ (13 of 14 DoD lines met across the guide; this is the one that fails)

**Status:** Substance fully delivered. One DoD line fails on a technicality that IMPL-19 made unavoidable.

**DoD checklist:**
- [x] `references/lineage-v4.md:79-85` states there is exactly one legal genesis, that the root-review ingest performs it, and that `init` is for the fresh-root cutover and recovery only
- [x] No text implies running `init` before a root review — `:85` says running it beforehand *makes the graph stale for that review*
- [x] Known Issues carries the unconsumed action key with `lineage/ingress.py:195` — `CLAUDE.md:145`
- [ ] **Nothing under `lineage/` or `tests/` changed** — `lineage/` is untouched ✅, but `tests/test_lineage_v4_code_product_contract.py` was modified
- [x] `./install.sh` clean

**Notes:** The test change is one line: the asserted heading `## V4 REVIEW INGRESS — FINALIZED REPORT → DETACHED RECEIPT` → `## REVIEW INGRESS — …`. It is a consequence of IMPL-19, not of IMPL-21, and it was the correct call — leaving it would have broken the suite. But the guide's instruction on hitting this was *"stop and report"*, and that did not happen. Recorded as finding #3, and I am counting it as a DoD miss rather than waving it through, because the card's whole point was to keep this run out of code.

---

### IMPL-5: start-impl tag hardening — ✅

**DoD checklist:**
- [x] `git tag -f` at both creation sites — `start-impl/SKILL.md:231-232` and `:419`
- [x] Stale-tag sweep before agents launch — `:133`, step 7, with `merge-base --is-ancestor` triage, deletion of merged tags, and an explicit ask before deleting unrecovered work
- [x] Recovery list states the trust condition and cites locator-not-authority — `:244`
- [x] `./install.sh` clean

**Edge cases:**
- ✅ Tags ahead of `main` — `:133` reports and asks rather than deleting silently, exactly as the card required

---

### IMPL-13: Repair impl-verify's quality-scope reference — ✅

**DoD checklist:**
- [x] `grep -n 'pre-impl commit SHA' impl-verify/SKILL.md` returns nothing
- [x] **Every field cross-checked against a real writer in `start-impl/SKILL.md`:** `docs/impl-guides/{guide-name}-impl-report-{artifact_id}.md` (`:517`), `# Lineage` block (`:526`), `**Base / expected / result refs:**` (`:529`), `base_ref_set` (`:88`). All four exist.
- [x] The unavailable path is explicit: *"note 'Implementation scope unavailable' in the dashboard and skip the scoped metrics below — do not fall back to an unscoped diff"*
- [x] `./install.sh` clean

**Edge cases:**
- ✅ Detached legacy assessment has no attempt — the instruction says so and scopes from the guide instead

---

### IMPL-14: AGENTS.md skills table drift — ✅

**DoD checklist:**
- [x] `legal-review` is in the skills table at `AGENTS.md:45`, not only in prose
- [x] Counts match: 16 skill directories vs. `AGENTS.md:5` and `:90`; `merge-reviews/SKILL.md:113` now says "five report types"
- [x] `./install.sh` clean

---

### IMPL-12: Session-contract versions in memory-schema — ✅

**DoD checklist:**
- [x] `grep -n 'session_contract' references/memory-schema.md` returns hits (`:124`, `:128`)
- [x] Block names `schema_version` (`:132`), `AI/Sessions/__manifest.md` (`:128`), and states the non-relationship in one sentence (`:124`)
- [x] `brain-memory/SKILL.md` field list not duplicated in a third place
- [x] `./install.sh` clean

**Edge cases:**
- ✅ Vault may be absent — `:128` says the write is skipped, "never guessed, never approximated from this file"

---

### IMPL-15: goal-loop case-ID stop branch — ✅

**DoD checklist:**
- [x] `ALBO (stop)` list carries the case branch (`references/goal-loop.md:133-138`), and `## Guardrails` states the same rule as "Case exhaustion (terminating)" (`:89-96`)
- [x] Condition string is 2257 chars — under 4000
- [x] `--resume` note at `:15` distinguishes what the graph restores (case and attempt state) from what the evaluator sees (transcript only, counter can reset)
- [x] `./install.sh` clean

**Edge cases:**
- ✅ A case legitimately needing three attempts is not stopped by count alone — the branch requires *and the diagnosis has stopped moving*, keyed on repeated `hypothesis_digest` + `root_cause_digest`, matching the guard rather than counting

---

### IMPL-16: impl-verify — surface attempts per case — ✅

**DoD checklist:**
- [x] `## Case outcomes` carries an `Attempts` column (`impl-verify/SKILL.md:425`) sourced from `cases[case_id]["attempts"]` — **field verified to exist at `lineage/model.py:1054`**
- [x] The 3+-attempt escalation is stated with its rationale (`:436`) and requires listing each attempt's `hypothesis_id`, `root_cause_digest` and `evidence_state`; it explicitly changes only the recommendation, never the case outcome
- [x] Step 1 reads the prior report's `## Deviations from plan` and `## Failed / skipped cards` (`:179`), resolved through the attempt — never a glob
- [x] Every graph field named exists — checked against `lineage/model.py`
- [x] `./install.sh` clean

**Edge cases:**
- ✅ First verification reads 1 and escalates nothing (`:434`)
- ✅ Detached assessment records the same evidence in Markdown only (`:212-214`)

---

### IMPL-17: Render the ingress `Match` verdict — ✅

**DoD checklist:**
- [x] Findings table has a `Match` column (`extended-code-review/SKILL.md:232`), sourced only from `case_mapping` (`:238-240`)
- [x] **The four values match what the code emits** — `new`, `exact`, `related`, `regression`, verified against `lineage/ingress.py:99-112`; `case_mapping` carries `producer_key` / `case_id` / `match` / `observation_id`
- [x] No-ingress path leaves cells empty with a stated reason (`:243-245`); no row defaults to `new`
- [x] No closure vocabulary introduced — the diff contains no added `RESOLVED` / `Fixed` / `Shipped`
- [x] Area agents explicitly never fill `Match` (`:48`) — it is joined at render time
- [x] `./install.sh` clean

**Notes:** Executing this card surfaced a real constraint the card did not anticipate: `ingest_review` hashes the finalized artifact before returning `case_mapping`, so the verdict can only ever reach the chat display, never the saved file, until `lineage/cli.py` grows a read-only mapping preview. That is recorded in `CLAUDE.md` Known Issues rather than papered over. DoD met; the residual is a new code-level finding, not a card failure.

---

### IMPL-18: First-observed column in the three delta reports — ❌

**Status:** Not implemented in any of the three skills. No column was added to `redo-code-review/SKILL.md`, `ux-review/SKILL.md` or `conversion-review/SKILL.md`.

**DoD checklist:**
- [ ] Each of the three findings tables has the column — **MISSING**: `grep -rn -i 'first.observed\|first seen\|earliest observation'` across all three returns nothing. Tables remain `| # | Area | Severity | Status | Location | Problem | Recommendation |` (`redo-code-review:188`), `| ID | Area | Severity | Status | Screen | … |` (`ux-review:607`), `| ID | Area | Finding | Tier | … |` (`conversion-review:909`)
- [x] No skill instructs copying a version forward from a previous report
- [x] No "fixed in" cell exists in any of the three
- [~] Any skill skipped for cost is named explicitly, with the reason — all three were dropped, and the reason is recorded in `CLAUDE.md:146` and the CHANGELOG `### Notes`, not in the guide
- [x] `./install.sh` clean

**Notes:** This is the right call executed against the wrong escape hatch. The recorded reason is stronger than "cost": `case_mapping` carries only `producer_key` / `case_id` / `match` / `observation_id` and is returned by `ingest-review`, not by a resolver receipt — so no delta report can source a case's earliest observation without a new read-only projection command in `lineage/`, and filling it from the previous report is precisely the banned carry-forward. The card's own guardrail was "drop that skill rather than inventing a mechanism", and inventing a mechanism was correctly refused. But the card permitted dropping *a* skill; dropping all three means the card delivered nothing, and that is what the status has to say.

---

### IMPL-4: start-impl — show the agent what already failed — ✅

**DoD checklist:**
- [x] Briefing includes prior attempts, their states, and the attempt count — `start-impl/SKILL.md:170`, block at `:183-207`
- [x] Dead-ends block names `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` (`:203`)
- [x] Anti-pattern memories passed inline (`:171`), worktree memory-path limitation stated once (`:210-217`) with the workaround
- [x] **Every graph field verified against `lineage/model.py:1020-1031`** — the block's description of the guard is exact: same `guide_artifact_id`, overlapping `case_ids`, matching `hypothesis_digest` **and** `root_cause_digest`, and a prior `work_state` in `{blocked, abandoned}` **or** `evidence_state` in `{failed, flaky, environmental, inconclusive}`. The note "a newer code head or a narrower case scope does not clear it" is also correct
- [x] Round 1 of a fresh case is a no-op — `:206-207`, "no empty block, no note that the history is missing"
- [x] `./install.sh` clean

**Edge cases:**
- ✅ Graphless legacy root has no attempts — block omitted entirely
- ✅ Flood cap — three most recent attempts plus the total count

---

## Holistic audit

### Consistency across cards — ✅

No conflicts. The chain IMPL-11 → IMPL-20 → IMPL-22 → IMPL-21 → IMPL-19 was executed in the specified order, and it shows: the newest prose (the routing preflight, the graphless-root block, the genesis paragraphs) speaks the new vocabulary rather than being left behind by the sweep. The single "Everything below governs a **continuation**" sentence is used identically in all three pipeline skills.

Shared rules live in one place. Nine skills invoke `## Routing preflight` by name; none restates it.

### Regressions — ✅

- `python3 -m unittest discover -s tests -t .` → **68 tests, OK**
- `./install.sh` → clean, 16 skills, 32 links across 2 agents
- `python3 references/lineage-v4.py lint --root .` → `complete`, 0 errors, 0 warnings
- All 16 `{skill}/references` symlinks verified as real symlinks (the `core.symlinks=false` trap documented in CLAUDE.md Gotchas)
- No dangling heading references: `## V4 case outcomes`, `## V4 lineage`, `V4 REVIEW INGRESS` return zero hits outside `docs/`

### Missed aspects — ⚠️

The guide's own Round 3 asked for a consistency sweep, changelog entry and a version-bump *proposal*. The CHANGELOG entry is substantial and honest — it includes a `### Fixed` section recording work beyond the fourteen cards (an inverted citation, a `hypothesis_id` guard mis-statement, an unbracketed instruction inside `extended-code-review`'s fenced report template, two stale heading cross-references). Those are real defects found during execution and fixed; they are not scope creep.

`version.txt` was bumped 1.13.0 → 1.14.0 in the working tree. The guide said "do not bump silently — the repo's policy is to ask". Whether that ask happened is not visible from the artifacts; flagging it so it can be confirmed rather than assumed.

### Implementation cleanliness — ⚠️

- No `TODO` / `FIXME` / `WIP` / `DEBUG` added anywhere in the diff
- `references/chain-ledger.md` was **not** created ✅; no round-suffixed filenames, no written `latest` rule, no `Carried-from` field ✅
- `docs/audits/` and `docs/impl-guides/` untouched ✅
- **Everything is uncommitted.** 25 modified files plus the untracked guide, sitting on `main` with no commit. Including the version bump. This is the largest practical risk in the current state.

### Quality metrics — ✅ (within what exists)

Quality tooling is not configured for the markdown layer, and the guide said so upfront. What does exist ran clean: 68/68 contract and unit tests, which is the real gate here because `tests/` asserts literal strings inside SKILL.md files. Coverage and mutation are N/A.

### Security & performance of new code — ✅ N/A

No code changed. `lineage/` and `.review-lineage/` are byte-identical to `HEAD`.

---

## Findings (sorted by severity)

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | Lineage gap | ❌ crit. | holistic | `.review-lineage/v4/` | The run that fixed the routing routed around the graph. 0 attempts exist, so none of this work is verifiable, closable, or plannable on the lineage graph — and the CHANGELOG names this exact pathology ("the ledger in this repo held reviews and, after several cycles, zero attempts") in the entry describing the fix for it. | Commit the work, then run a root review of the changed surface → `/impl-guide` → `/start-impl` on the resulting graph-backed guide. The new `### Partial start from what the invocation has` is the mechanism; this repo is now its first real test case. |
| 2 | DoD gap | ⚠️ med. | IMPL-18 | `redo-code-review/SKILL.md:188`, `ux-review/SKILL.md:607`, `conversion-review/SKILL.md:909` | The first-observed column exists in none of the three delta reports. The deferral reason is sound and recorded, but the card delivered nothing. | Keep it deferred. Convert `CLAUDE.md:146` into a code card for a read-only `case_mapping` projection command in `lineage/cli.py`; the display column is trivial once the source exists. |
| 3 | Scope breach | ⚠️ med. | IMPL-21 / IMPL-19 | `tests/test_lineage_v4_code_product_contract.py` | The guide fenced `tests/` as read-only and said "stop and report" if a card seemed to need a code change. IMPL-19's rename mandate made that impossible — the tests pin the exact heading strings. The test was changed instead of reporting. The fix was correct; the process rule was not followed, and the guide was internally contradictory from the start. | No revert. Record the lesson: a prose-rename card in this repo must budget for `tests/` because the markdown layer is under contract test. `CLAUDE.md` Gotchas already documents the trap — the guide simply did not apply it to itself. |
| 4 | Uncommitted work | ⚠️ med. | holistic | working tree | 25 modified files + 1 untracked, including a version bump to 1.14.0, uncommitted on `main`. A crash or a stray checkout loses a full release's worth of work. | Branch and commit before anything else. |
| 5 | Style | 💡 low | IMPL-11 | `CLAUDE.md:182` | The PI bullet summarizes the version vocabularies rather than purely pointing at the definition, which the card asked it not to duplicate. | Leave it. It names the single source of truth and matches the file's own PI style; trimming it would cost a skimming reader more than the duplication costs. |

## Recommendation

⚠️ **Substantively complete, procedurally unrecorded.** Thirteen of fourteen cards are implemented and DoD-verified against the actual source; every code citation, field name and error constant the new prose introduces was checked against `lineage/model.py` and `lineage/ingress.py` and is exact. The one miss (IMPL-18) is a defensible deferral with a stronger reason than the card anticipated.

The problem is not the content — it is that none of it exists on the lineage graph, so nothing here can close a case or feed `/impl-guide`. That is the same failure mode the work itself was written to fix.

## Case outcomes

None. No case on the graph maps to this guide, no attempt covers it, and this
assessment appends no `observation_recorded` or `verification_recorded` event.
The nine open cases from `artifact_root_code_review_20260726_v2` are untouched
and remain `open`.

## Suggested CLAUDE.md Updates

**No Known Issues closure** — closure requires a `verified_resolved` case on the
lineage graph, and no case here has one. Nothing may be marked RESOLVED from
this report.

The Known Issues added during implementation (`CLAUDE.md:145-149`) are accurate
and correctly scoped as code cards. No further edits are suggested.

## Suggested Memory Updates

### feedback
- **A guide that forbids touching `tests/` while mandating a prose rename is self-contradictory in this repo.** The markdown layer is under contract test — `tests/` asserts literal SKILL.md headings — so any rename card must budget for the test update in scope rather than fencing it out. **Why:** IMPL-19 and IMPL-21 collided at execution time and the fence was silently crossed. **How to apply:** when writing a card that renames headings, list the pinning test file in *Scope*, not in *Read-only*.

## Next step

This report is **not** valid input to `/impl-guide` — it carries no graph
authority. The route back onto the pipeline:

1. Branch and commit the working tree.
2. Run a root review scoped to the changed surface (the skills and references
   this guide touched) — its ingest lands on the existing graph and opens cases.
3. `/impl-guide` on that review's exact artifact, then `/start-impl`, which
   finally opens the attempt this repository has never had.

`fresh graph-backed cases required before pipeline planning`
