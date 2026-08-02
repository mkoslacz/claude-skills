# Implementation Guide — runtime and contract closure

**Source:** `docs/audits/latest-changes-review-20260802-2226.md`,
`docs/audits/latest-changes-review-20260802-2229.md`,
`docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md`,
`docs/audits/latest-changes-review-20260802-2214.md`
**Generated:** 2026-08-02 23:11
**Severity filter:** none — all 9 open findings become cards
**Toolkit version:** 5.2.0
**Predecessor guide:** `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md`
(this guide plans what that round left open, plus the four findings its verification produced)

No merge report was produced. The four source reports are explicit and short, so a
presentation-only consolidation would add an artifact and a commit without changing what any card
cites. Every card below binds to the original `path#ID`.

Context for all cards: the derived finding graph is approved and stays. These cards close the
remaining *contract* gaps — cross-runtime execution, retry-artifact naming, behavioural evidence,
and the brain-memory data contract — plus four scope edges the independent verification found.
Respect the cost boundary in `references/review-lifecycle.md`: no persisted state, no new
dependency, no daemon, and keep additions to files that ship on every invocation tight.
`start-impl` is already 23,817 B and `vault-review` sits 67 B under target — put detail in
on-demand references, not in `SKILL.md`.

---

## Workstream A — guard semantics and tests

Owns exactly: `references/finding_guard.py`, `references/review-lifecycle.md`,
`tests/test_finding_guard.py`. Cards run sequentially in one agent; IMPL-6 first (pure test), then
IMPL-5.

### IMPL-5: `partial` is a downgrade too

**Source:** `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A
**Reasoning tier:** standard

#### Context
`_silent_downgrades()` in [finding_guard.py:474](references/finding_guard.py) reopens only on
`failed` and `blocked`. An independent verifier marking a committed-`verified` card `partial` is
making the same contradiction — the DoD is not met — and it vanishes: the verification passes
`check` and `open` reports the source finding closed. Reproduced end to end during the 2214
verification (`check` exit 0, `open` prints `0 / 1`).

#### What to do
1. Add `partial` to the outcome set that counts as a downgrade in `_silent_downgrades()`.
2. Do **not** add `not checked` — abstaining from a check is not a contradiction of it, and
   requiring an IV row there would punish an honest partial-coverage report.
3. Update the sentence in `references/review-lifecycle.md` that names `failed`/`blocked` so it
   names `partial` as well. One line; the file ships with every skill invocation.
4. Leave `open_findings()` untouched — closure stays an optimistic union and the mandatory IV row
   carries the regression forward.

#### Scope
- Files: `references/finding_guard.py`, `references/review-lifecycle.md`,
  `tests/test_finding_guard.py`

#### Definition of Done
- [ ] Committed `verified` + changed `partial` with no findings → error naming only the changed file
- [ ] The same report carrying an `IV-nn` row → no error
- [ ] Committed `partial` → new `verified` still produces no error (repair direction intact)
- [ ] `not checked` on a committed-verified card still produces no error, with a test pinning it
- [ ] Contract text names all three downgrade outcomes
- [ ] 47 existing tests, ruff, mypy pass

#### Test scenarios
- **Unit:** four Git fixtures — `partial` without findings (error), `partial` with findings (ok),
  `not checked` (ok), committed-`partial` → new `verified` (ok).

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-6: regression test for the diff-side `-z` parse

**Source:** `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** A
**Reasoning tier:** standard

#### Context
`_changed_paths()` passes `-z` to both `git diff --name-only` and `git status`, but only the status
side is tested. Measured: deleting `"-z"` from the diff call leaves all 47 tests green, while the
same deletion on the status side turns 5 red. The behaviour is correct today — an independent
fixture proved a committed non-ASCII path is caught — but unguarded, in the one defect class whose
defining property is that misses are silent.

#### What to do
1. Add one test to `tests/test_finding_guard.py`: commit a lifecycle artifact at a path containing
   both a space and a non-ASCII character (`docs/audits/przegląd raportu.md`), capture that commit,
   modify **and commit** the file again, then run `guard_changes` against the captured base.
2. The worktree must be clean at assertion time so `git status` reports nothing — only the diff
   side can produce the path. Assert the `committed lifecycle artifact is immutable` error and that
   the message contains the real path, not a `\304\205` escape.

#### Scope
- Files: `tests/test_finding_guard.py`

#### Definition of Done
- [ ] The new test fails when `"-z"` is removed from the `git diff` invocation and passes with it
      (state the measured before/after in the implementation report)
- [ ] Worktree is clean at assertion time, so the status side cannot satisfy the assertion
- [ ] Suite, ruff, mypy pass

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Workstream B — execution and artifact contract

Owns exactly: `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
`references/runtime-execution.md` (new), `tests/test_lightweight_contract.py`, `README.md`.
Three cards, sequential in one agent, in the order IMPL-8 → IMPL-2 → IMPL-1.

### IMPL-8: the verification template must pass the check it mandates

**Source:** `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md#IV-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** B
**Reasoning tier:** standard

#### Context
[impl-verify/SKILL.md:193](impl-verify/SKILL.md) prescribes `### IMPL-1: {title} — ✅/⚠️/❌/🔀/🗑️`
for each per-card detail section. `CARD_HEADING` in
[finding_guard.py:21](references/finding_guard.py) is `^###\s+(IMPL-\d+):`, so the parser reads
that heading as a **card definition** and the mandatory check rejects the report with
`IMPL-n has no exact source finding reference`, once per card. A verification report written
exactly as documented cannot pass the gate the same skill mandates. Isolated in a two-case fixture
where the only difference between a passing and a failing report is that heading.

#### What to do
1. Change the template heading in `impl-verify/SKILL.md` to a colon-free form —
   `### IMPL-1 — {title} ✅/⚠️/❌/🔀/🗑️`. Card identity must be created only by a guide.
2. Add a contract test that extracts every fenced report template from `impl-guide/SKILL.md`,
   `start-impl/SKILL.md`, and `impl-verify/SKILL.md`, materializes each into a temporary
   `docs/impl-guides/` tree with placeholders filled by a minimal valid substitution, and asserts
   `finding_guard.analyze()` returns no errors. This is the mechanism that would have caught IV-04;
   without it the template and the parser drift apart again silently.
3. Where a template placeholder cannot be mechanically filled, keep the substitution table in the
   test and comment why — do not weaken the assertion to a substring check.

#### Scope
- Files: `impl-verify/SKILL.md`, `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] `impl-verify`'s per-card heading no longer matches `^###\s+IMPL-\d+:`
- [ ] A test proves the documented templates parse clean; reverting the heading turns it red
      (state the measured before/after in the implementation report)
- [ ] Payload budget, suite, ruff, mypy pass

#### Edge cases
- `impl-guide/SKILL.md:126` (`### IMPL-{NR}: {Title}`) is the **legitimate** card definition and
  must keep its colon — the test must accept it as a card, not reject it.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-2: every repeatable producer writes a new artifact, never over the old one

**Source:** `docs/audits/latest-changes-review-20260802-2226.md#LCR-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B
**Reasoning tier:** standard

#### Context
[impl-guide/SKILL.md:101-106](impl-guide/SKILL.md),
[start-impl/SKILL.md:350-353](start-impl/SKILL.md), and
[impl-verify/SKILL.md:137](impl-verify/SKILL.md) each prescribe one deterministic output path
(`*-impl-guide.md`, `*-impl-report.md`, `*-verify-report.md`). Once the first result is committed, a
retry, a partial reimplementation, or a re-verification rewrites that path and the immutability
guard rejects it. The self-deadlock LCR-03 fixed for `open-threads` is a workflow-wide naming
class, not one filename. This guide and its verification report already use the target convention;
the skills do not yet prescribe it.

#### What to do
1. Give all three producers a minute-stamped output path:
   `docs/impl-guides/{stem}-impl-guide-YYYYMMDD-HHMM.md`,
   `…-impl-report-YYYYMMDD-HHMM.md`, `…-verify-report-YYYYMMDD-HHMM.md`.
2. State in each of the three skills that the artifact's `## Handoff` `Source:` field names the
   **exact predecessor path** — the guide a report answers, the report a verification checks, and,
   for a re-run of the same role, the previous attempt's exact path. A second attempt is a new file
   linked to the first, never an edit of it.
3. Update the artifact table in `README.md` for all three names.
4. Add to `tests/test_lightweight_contract.py` a two-consecutive-runs test **per role**: build a
   temporary repo, write and commit artifact #1 for the role, write artifact #2 at the next minute
   stamp, and assert `guard_changes` reports no `immutable` error and that both files exist. Three
   roles → three assertions; add `open-threads` as a fourth if it costs nothing, since it is the
   same class.

#### Scope
- Files: `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `README.md`,
  `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] All three skills document a minute-stamped output path and the exact-predecessor `Source:`
      rule
- [ ] `README.md`'s artifact table matches
- [ ] Two consecutive runs per role pass the guard in a real Git fixture; the day-only/fixed-name
      variant of the same fixture still fails, proving the test is non-vacuous
- [ ] No active-skill reference to a fixed `*-impl-guide.md` / `*-impl-report.md` /
      `*-verify-report.md` output path remains (committed artifacts under `docs/` stay untouched)
- [ ] Payload budget, suite, ruff, mypy pass

#### Edge cases
- Selection flows that name an artifact (`/start-impl <guide>`, `/impl-verify <guide>`) take an
  explicit path and keep working; only *output* naming changes. The automatic-selection rule stays
  "explicit path preferred, automatic only when unambiguous" — with minute stamps, several
  same-stem candidates now mean ambiguous, which is the correct answer, not a regression.
- Two runs inside the same minute still collide. That fails closed with the immutability error
  rather than overwriting; document it as the accepted residual, do not add a counter.

#### Dependencies
- Blocked by: none. Blocks: nothing (IMPL-1 edits different sections of the same files; run it
  after this card inside the same agent).

### IMPL-1: runtime-neutral execution contract for Claude Code and Codex

**Source:** `docs/audits/latest-changes-review-20260802-2226.md#LCR-01`
**Severity/Priority:** ❌ high
**Workstream:** B
**Reasoning tier:** high

#### Context
[impl-guide/SKILL.md:123-225](impl-guide/SKILL.md) and
[start-impl/SKILL.md:51-144](start-impl/SKILL.md) hard-code Claude-only model names
(`**Model:** opus` / `sonnet`) and an `Agent` call with `isolation: "worktree"`. The repository
declares support for both Claude Code and Codex, but the Codex collaboration API exposed to the
installed skill has neither that parameter nor those model names. A guide generated exactly as
instructed cannot be executed exactly as instructed in Codex; the only fallback is a single
workstream or a user override. `start-impl`'s 23,817 B already include a long runtime-specific
worktree recovery protocol that belongs in an adapter, not in universal prompt text.

The 2214 implementation report records a live instance of the failure this card must prevent: two
of three agents were provisioned worktrees checked out at `8c86eae`, a lineage-era commit
predating the entire pipeline, in which the guide and `references/finding_guard.py` do not exist.
Both detected it only because they thought to look. A silent stale base is very hard to notice and
must become a mandatory precondition rather than a lucky catch.

#### What to do
1. **Card vocabulary becomes runtime-neutral.** In `impl-guide/SKILL.md`, replace
   `**Model:** opus|sonnet` with a neutral reasoning tier — `**Reasoning:** high | standard` — plus
   an explicit capability requirement line where a card actually needs one (for example
   `**Requires:** isolated workspace` when parallel agents would otherwise write the same file).
   Update the execution-plan table columns to match. A card states what the work needs; it never
   names a vendor model.
2. **Create `references/runtime-execution.md`** as the single on-demand adapter, and have
   `start-impl` read it instead of carrying the detail inline. It must contain:
   - a **detection** step: what to inspect to decide the active runtime, and the instruction to ask
     the user rather than guess when detection is ambiguous;
   - a **tier mapping** table per runtime, resolved against the models and agent APIs the
     environment actually exposes at run time — never a hardcoded list that ages badly. State that
     a tier which cannot be mapped degrades to the strongest available option and is recorded in
     the implementation report, rather than failing the round;
   - the **isolated-workspace path**, used only when the runtime actually provides isolation;
   - the **shared-directory path** for runtimes that do not: disjoint file ownership declared per
     agent before launch, no two agents owning one path, and serialized integration by the
     orchestrator. This is the safe Codex variant and it must be described as a first-class path,
     not a degraded one;
   - the **mandatory HEAD precondition**: before any agent does work it reports the commit it
     started from, the orchestrator compares it with the expected base, and a mismatch stops that
     agent's work until it is resolved. Cite the `8c86eae` incident as the reason.
3. **Do not fake isolation.** State explicitly that an agent must not be told it has an isolated
   workspace when the runtime does not provide one, and that the implementation report records
   which path was used.
4. **Contract fixture per runtime.** Add to `tests/test_lightweight_contract.py` one assertion per
   declared runtime proving the guide/execution contract is expressible there: the neutral tier
   vocabulary is present and no vendor model name remains in the card template or execution plan;
   `references/runtime-execution.md` exists, is referenced by `start-impl`, and names both the
   isolated and the shared-directory path plus the HEAD precondition. Assert on structure, not on
   one literal sentence.

#### Scope
- Files: `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `references/runtime-execution.md` (new),
  `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] No `**Model:** opus|sonnet` (or equivalent vendor model name) remains in the card template,
      the card examples, or the execution-plan table of `impl-guide/SKILL.md`
- [ ] Neutral reasoning tiers and an explicit capability-requirement line are documented and used
      in the examples
- [ ] `references/runtime-execution.md` exists and covers detection, tier mapping resolved against
      the live environment, isolated path, shared-directory path with disjoint file ownership and
      serialized integration, and the mandatory HEAD precondition citing the stale-base incident
- [ ] `start-impl/SKILL.md` delegates the runtime detail to that reference and does not grow; report
      its byte delta in the implementation report
- [ ] Contract assertions pass for both declared runtimes
- [ ] `start-impl` stays under the 30,000 B target; payload budget, suite, ruff, mypy pass

#### Edge cases
- A runtime exposing neither parallel agents nor isolation must still be able to execute a guide:
  document the single-agent sequential fallback and require the implementation report to say the
  round ran that way.
- Do not invent capabilities for a runtime this repository cannot verify. Where a mapping is
  unknown, the reference says how to resolve it at run time; it does not guess.

#### Test scenarios
- **Contract:** one fixture per runtime as described above; each must fail if the corresponding
  path is deleted from the reference.

#### Dependencies
- Blocked by: IMPL-2 (same files, sequential inside the agent). Blocks: nothing.

---

## Workstream C — brain-memory data contract

Owns exactly: `brain-memory/SKILL.md`, `brain-memory/setup/doctor.sh`,
`brain-memory/setup/README.md`, `tests/fixtures/brain-memory/**` (new),
`tests/test_brain_memory_contract.py` (new).

### IMPL-4: negotiate the session contract from the vault manifest

**Source:** `docs/audits/latest-changes-review-20260802-2229.md#LCR-01`
**Severity/Priority:** ❌ high
**Workstream:** C
**Reasoning tier:** high

#### Context
The lightweight reset restored the repository's older `session_contract: 2` writer guidance
([brain-memory/SKILL.md:137](brain-memory/SKILL.md)) and validator
([doctor.sh:117-198](brain-memory/setup/doctor.sh)) while the configured vault's authoritative
`AI/Sessions/__manifest.md` declares `session_contract: 3` with cutover `2026-07-24-1720`.
Reproduced: `brain-memory/setup/doctor.sh --session-quality --since 2026-08-02-2228` exits 1 with
`sesja 2026-08-02-2228-codex-lightweight-graph-runtime-review.md: po 2026-08-02-2228 oczekiwany
jest session_contract: 2` and warns `manifest nie deklaruje session_contract: 2`.

The same run exposes the second half of the regression: `validate_v2_session` is applied to **every**
note labelled v2 regardless of `--since`, so historical pre-cutover notes fail on requirements that
did not exist when they were written (`2026-07-19-1815-…: brak ## Routing pamięci`;
`2026-07-19-0943-…: brak … ^artifacts:`). The manifest is explicit that a contract binds only new
notes from its cutover and that historical files must not be retrofitted. Both halves are one fix.

#### What to do
1. **Read the contract, do not hardcode it.** Parse `session_contract:` and
   `session_contract_cutover:` from the vault's `AI/Sessions/__manifest.md` and validate against
   the declared values. An unknown or unparseable contract warns and skips validation rather than
   asserting a number this repository happens to know.
2. **Historical notes stay append-only.** A note whose filename stamp precedes the declared cutover
   is never failed against the current contract; report it as historical. Combined with `--since`,
   the effective validation window is `max(cutover, --since)`.
3. **Validate v3 for new notes.** Add v3's required frontmatter — `session_contract: 3`,
   `record_type`, `delivery_state`, `semantic_summary`, `provenance_refs` — on top of the v2 set,
   the mandatory `## Routing pamięci` table with at least one row, `## Stan wykonania i provenance`
   for the record types the manifest lists as requiring it
   (`implementation-guide`, `implementation-report`, `implementation`, `verification`, `release`,
   `configuration`), and `## Co powstało` when `artifacts:` is non-empty. Enforce the manifest's
   allowed `record_type` → `delivery_state` pairs.
4. **Update the writer guidance** in `brain-memory/SKILL.md` and `brain-memory/setup/README.md` so
   they describe reading the contract from the manifest and the v3 fields and sections, instead of
   naming v2 as the contract. Keep it tight — `brain-memory` is 15,455 B and ships on every
   invocation of that skill.
5. **Fixtures and a test.** Add `tests/fixtures/brain-memory/` with a manifest declaring contract 3
   and a cutover, plus three session notes: a historical pre-cutover v2 note, a correct
   post-cutover v3 note, and an invalid post-cutover note (wrong contract number **and**, in a
   second fixture, a v3 note missing `## Routing pamięci`). Add
   `tests/test_brain_memory_contract.py` running `doctor.sh --session-quality` against that fixture
   vault and asserting: the historical note is not failed, the valid v3 note passes, and each
   invalid note fails with a message naming it.

#### Scope
- Files: `brain-memory/SKILL.md`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/README.md`,
  `tests/fixtures/brain-memory/**`, `tests/test_brain_memory_contract.py`

#### Definition of Done
- [ ] The validator reads contract number and cutover from the vault manifest; no hardcoded `2`
      or `3` decides validation
- [ ] Pre-cutover notes are never failed against the current contract
- [ ] v3 frontmatter, required sections, and the `record_type`/`delivery_state` pairing are enforced
      for post-cutover notes
- [ ] Fixture vault covers historical-v2 / valid-v3 / invalid-post-cutover and the test asserts one
      outcome per case
- [ ] `brain-memory/setup/doctor.sh --session-quality --since 2026-08-02-2228` against the **real**
      configured vault no longer fails the existing v3 note, and the pre-existing historical FAILs
      are gone; report the exact before/after output in the implementation report
- [ ] Writer guidance in both files describes contract negotiation, not a fixed version
- [ ] Payload budget, suite, ruff, mypy pass

#### Edge cases
- The vault path comes only from `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json`; the test
  must point the doctor at the fixture vault without touching that file or the real vault. If the
  script offers no such override today, add a narrow one (an env var or an explicit flag) and
  document it — do not make the test write to the user's config.
- Never modify anything inside the real vault while implementing or testing this card.
- A vault whose manifest declares a contract this validator does not implement must warn and skip,
  not fail — the repository must not block on a vault that moved ahead of it.

#### Test scenarios
- **Integration:** the fixture-vault run above, one assertion per note.
- **Live smoke:** the real-vault command in the DoD, output pasted into the implementation report.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Workstream D — recurrence marker in the remaining producers

Owns exactly: `ux-review/SKILL.md`, `legal-review/SKILL.md`.

### IMPL-7: producers that preserve IDs must mark persistence

**Source:** `docs/audits/latest-changes-review-20260802-2214.md#LCR-06`
**Source:** `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md#IV-03`
**Severity/Priority:** 💡 low
**Workstream:** D
**Reasoning tier:** standard

#### Context
LCR-06 is still open: its card was verified `partial` because the fix covered the consumer
(`impl-guide/SKILL.md:73-74`) and one producer (`redo-code-review/SKILL.md:237`). The consumer-side
instruction is conditional — it fires only when *"a source row is persisting/worsened/regression
vs. an earlier audit"* — so it needs the source report to carry that mark.
[ux-review/SKILL.md:29](ux-review/SKILL.md) (*"keep matching `UX-nn` IDs"*) and
[legal-review/SKILL.md:33](legal-review/SKILL.md) (*"a rerun preserves matching `LEG-nn` IDs"*)
preserve identity across reruns without instructing the report to mark persistence, so a guide
author reading their v2 report has nothing to key the trigger on and older identities accumulate as
`unplanned`. `conversion-review` already marks it through
`references/conversion-review-modes.md:37`; these two do not. This card carries both the original
finding and the verification finding that reopened its class.

#### What to do
1. Add one line to `ux-review/SKILL.md` and one to `legal-review/SKILL.md`, in the same spirit and
   roughly the same words as `redo-code-review/SKILL.md:237`: a preserved label is still a new
   identity per report version, so the row must be marked as persisting and a downstream card must
   cite every open recurrence (`finding_guard.py open`) as an additional `**Source:**` ref, never
   one already closed by verification.
2. Keep each addition to one or two lines. Both skills are small (4,459 B and 4,899 B) but every
   line costs context on each invocation.
3. Do not touch `impl-guide`, `redo-code-review`, or `conversion-review` — they already carry it,
   and they belong to another workstream this round.

#### Scope
- Files: `ux-review/SKILL.md`, `legal-review/SKILL.md`

#### Definition of Done
- [ ] Both skills carry the instruction, naming the multi-source `**Source:**` mechanism and the
      `finding_guard.py open` enumeration
- [ ] The already-closed exclusion is stated
- [ ] Payload budget and contract tests pass

#### Edge cases
- `product-review`, `vault-review`, and `extended-code-review` write versioned reports without any
  preserve-matching-IDs instruction, so they do not yet exhibit the defect. Do not add the line
  there speculatively; note in the implementation report that they are the next candidates if they
  ever gain preserve-across-rerun language.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Workstream E — behavioural evaluation tier

Owns exactly: `tests/test_skill_behaviour.py` (new), `tests/fixtures/skill-behaviour/**` (new).
Read-only everywhere else.

### IMPL-3: a small measured evaluation layer for skill output quality

**Source:** `docs/audits/latest-changes-review-20260802-2226.md#LCR-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** E
**Reasoning tier:** high

#### Context
[test_lightweight_contract.py:35-98](tests/test_lightweight_contract.py) and
[test_finding_guard.py:93-215](tests/test_finding_guard.py) prove parser mechanics, symlinks,
literal reference presence, and a few required strings. Nothing measures whether the review,
planning, implementation, verification, UX, conversion, legal, or vault skills produce complete and
useful results on representative tasks. This is the still-current substance of legacy
`code-review-report-v9.md#CR-07`.

#### What to do
Build one small versioned golden set under `tests/fixtures/skill-behaviour/` and one test module
that measures four objective properties across the five families named in the finding — review,
delivery, UX/product/legal, design, memory. Real attempts against fixtures, not literal phrase
checks of a single skill.

1. **Routing (omission and false positives).** Fixture: 10–14 short task briefs, each with the one
   skill that should own it and the skills that must *not* claim it. Resolve each brief against the
   `description:` frontmatter of all 18 installed skills using a documented deterministic matcher,
   and assert the expected skill matches (omission = 0) and that competing skills do not
   (false positives under a stated ceiling). Record the matcher in the module docstring; when a
   brief is genuinely ambiguous between two skills, encode that as an allowed set rather than
   loosening the whole assertion.
2. **Required evidence.** For each family, assert the skill's documented report template carries
   what the lifecycle actually requires: a `## Findings` (or projection/results/verification) table
   with stable IDs, the five-field `## Handoff`, and an outcome vocabulary drawn from
   `finding_guard`'s allowed sets. Parse it out of `SKILL.md`; do not hardcode a copy.
3. **Context cost.** For each family, measure `SKILL.md` plus every reference it names on the
   mandatory (non-conditional) path, and assert a per-family ceiling recorded in the fixture. This
   turns the payload budget from a per-file byte cap into a per-invocation cost gate, which is what
   the finding asked for.
4. **Omission on a real fixture.** Feed a small multi-finding review report through the Scope rule
   every producer declares and assert every source ID survives into the downstream artifact's
   Handoff Scope — a mechanical proof that no row is dropped between roles.

Record explicitly, in the module docstring and in the implementation report, what this tier does
**not** measure: it cannot judge whether a review finds the right defects, because that needs a
model in the loop. Overstating it would be worse than not having it.

#### Scope
- Files: `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/**`

#### Definition of Done
- [ ] All five families covered by at least one case each in all four property groups where the
      property applies; gaps stated in the fixture, not silently skipped
- [ ] Routing measured with a documented deterministic matcher; expected-skill omission is 0 and
      the false-positive ceiling is explicit
- [ ] Evidence and context-cost assertions read the skills, never a hardcoded duplicate
- [ ] The module docstring states the evidence boundary
- [ ] Stdlib only; no new dependency; the new tier adds well under a second to the suite — report
      the measured delta
- [ ] Suite, ruff, mypy pass

#### Edge cases
- Do not rebuild the retired graph test matrix. If a property needs more than a few dozen fixture
  rows to be meaningful, it is out of scope for this tier — say so instead of growing it.
- `design-prototype` already has 69 Node behaviour tests; the design family case here covers
  routing and context cost only, and must say so rather than duplicating that suite.

#### Test scenarios
- **Evaluation:** the four property groups above, all in `tests/test_skill_behaviour.py`.

#### Dependencies
- Blocked by: none in code. Its evidence assertion will pass only after IMPL-8 lands; integration
  order below accounts for that.

---

## Execution plan

Runtime for this round: Claude Code, **shared working directory, no isolation**. Agents receive
disjoint file ownership as listed per workstream and must not write outside it; the orchestrator
integrates serially and runs the gates. Every agent reports the commit it started from before doing
work, and the orchestrator compares it with `6ff1a09` — this is the precondition IMPL-1 makes
permanent, applied to its own round.

### Round 1 (parallel, disjoint file ownership)
- **Agent A — guard semantics and tests** — IMPL-6, IMPL-5 (in that order) — complexity S — standard
- **Agent B — execution and artifact contract** — IMPL-8, IMPL-2, IMPL-1 (in that order) —
  complexity L — high
- **Agent C — brain-memory data contract** — IMPL-4 — complexity M — high
- **Agent D — recurrence marker** — IMPL-7 — complexity S — standard
- **Agent E — behavioural evaluation tier** — IMPL-3 — complexity M — high

### Round 2 (sequential) — Integration
Integrate in the order B → A → C → D → E so IMPL-3's evidence assertion sees the fixed template.
Then run the full gate suite from CLAUDE.md, `./install.sh`, and
`brain-memory/setup/doctor.sh --session-quality --since 2026-08-02-2228`. Bump `version.txt`,
`CLAUDE.md`, `AGENTS.md`, and `CHANGELOG.md` as orchestrator-owned files — no agent touches them.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 5 parallel | 8 | S + L + M + S + M | standard, high, high, standard, high | none |
| 2 | 1 sequential | integration | M | high | Round 1 |

## Handoff
- Source: `docs/audits/latest-changes-review-20260802-2226.md`, `docs/audits/latest-changes-review-20260802-2229.md`, `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md`, `docs/audits/latest-changes-review-20260802-2214.md`
- Scope: `docs/audits/latest-changes-review-20260802-2226.md#{LCR-01,LCR-02,LCR-03}`, `docs/audits/latest-changes-review-20260802-2229.md#LCR-01`, `docs/audits/latest-changes-review-20260802-2214.md#LCR-06`, `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md#{IV-01,IV-02,IV-03,IV-04}`
- State: `planned`
- Evidence: `planned at 6ff1a09; lossless check passed`
- Next: `/start-impl docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md`
