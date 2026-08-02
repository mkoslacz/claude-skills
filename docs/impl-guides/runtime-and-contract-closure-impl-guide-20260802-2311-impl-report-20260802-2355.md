# Implementation Report — runtime and contract closure

## Summary
- **Source guide:** `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md`
- **Source reports:** `docs/audits/latest-changes-review-20260802-2226.md`,
  `docs/audits/latest-changes-review-20260802-2229.md`,
  `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md`,
  `docs/audits/latest-changes-review-20260802-2214.md`
- **Result commit:** `ffdec2b`
- **Base commit:** `98c4f3f` (every agent reported this HEAD before starting)
- **Toolkit version:** 5.3.0 (bumped from 5.2.0 this round)
- **Baseline tests:** 47 Python, 69 Node
- **Final tests:** 94 Python (+47), 69 Node (unchanged)
- **Branch coverage (changed files):** N/A — no Python coverage tooling is configured and none was
  added. The Node coverage ratchet passed with its receipt.
- **Mutation score (changed files):** N/A — no mutation tooling configured. 25 ad-hoc mutations
  were planted and measured by hand this round; all 25 were killed. Detail per card below.
- **Total cards:** 8 | ✅ 8 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. IMPL-7 already carried two source refs by design —
  the original finding and the verification finding that reopened its class.

## Runtime and workspace

- **Runtime:** Claude Code.
- **Workspace mode:** shared directory, **no isolation**. This is the path IMPL-1 makes
  first-class, applied to its own round. Five agents received disjoint file ownership declared
  before launch; no agent ran a Git write command; the orchestrator integrated serially and made
  every commit.
- **Reasoning tier applied:** as planned, no degradation. No tier could not be mapped.
- **HEAD precondition:** all five agents reported `98c4f3fd7ad667cf72f7b814324404497269ab1c`
  before doing work, matching the expected base. No stale base this round — which is the point:
  the previous round only caught `8c86eae` because two agents happened to look.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-1` | implemented | `ffdec2b`; `references/runtime-execution.md` (7,718 B, on-demand) + neutral tier vocabulary; 12 planted mutations all caught; `start-impl` 23,817 → 20,204 B |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-2` | implemented | `ffdec2b`; four roles × two consecutive runs against a real temp repo, plus a permanent inverse test proving the fixed-name variant still deadlocks |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-3` | implemented | `ffdec2b`; `tests/test_skill_behaviour.py`, 16 tests in 0.22–0.25 s; 6 planted mutations all caught; boundary stated in the module docstring |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-4` | implemented | `ffdec2b`; contract negotiated from the vault manifest; 12 tests over three fixture vaults; the real-vault DoD command went exit 1 (7 FAILs) → exit 0 |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-5` | implemented | `ffdec2b`; downgrade set is `{failed, partial, blocked}`, `not checked` excluded and pinned by its own test; both directions measured non-vacuous |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-6` | implemented | `ffdec2b`; removing `-z` from the diff call turns the new test red and left the suite green before it |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-7` | implemented | `ffdec2b`; one sentence added to each of `ux-review` and `legal-review`, placed on the ID-preservation rule itself; +455 B total |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-8` | implemented | `ffdec2b`; colon-free heading + a template test that materializes the documented templates and runs `finding_guard.analyze()`; reverting the heading turns 3 tests red |

Fix level: IMPL-1, IMPL-2, IMPL-8 are **inline + class fix** (they changed the contract for all
producers of their kind, not one file); the rest are inline.

### Per-card notes

**IMPL-1 — runtime-neutral execution contract.** Root cause: the planning and execution contract
encoded one vendor's model names and one runtime's isolation parameter as if they were universal.
`**Model:** {opus OR sonnet}` became `**Reasoning tier:** {high OR standard}` plus an explicit
`**Requires:**` capability line, and the execution-plan column moved with it. The new
`references/runtime-execution.md` carries detection (inspect the agent API's actual parameters; ask
rather than guess), tier mapping resolved against what the session exposes at run time with an
explicit prohibition on carrying a model list in the file, the isolated-workspace path, the
shared-directory path as a first-class option, a single-agent sequential fallback, a "never fake
isolation" rule, and the mandatory HEAD precondition citing the `8c86eae` incident by name.
`start-impl` **shrank** by 3,613 B because the inline worktree protocol moved into the adapter, so
the per-invocation cost fell while capability rose. Twelve mutations were planted and all caught:
deleting each of the seven adapter sections, removing the incident citation, weakening `disjoint`
to `separate`, hardcoding a model name into the tier mapping, restoring the vendor model field, and
making `start-impl` stop naming the reference. DoD 6/6.

**IMPL-2 — immutable retry artifacts.** Root cause: an output filename less granular than the
workflow's retry frequency deadlocks against the immutability guard — the class LCR-03 fixed for
one filename. All three delivery producers now emit minute-stamped paths and must name the exact
predecessor in `Source:`. The test builds a real temporary repo, commits artifact #1 and writes #2
at the next minute for four roles (guide, implementation report, verification report, open-thread
snapshot). The non-vacuity check is permanent rather than a one-off measurement:
`test_a_fixed_name_still_deadlocks_every_role` asserts the guard *does* raise `immutable` for all
four roles under a fixed name, so the positive test cannot go green for a workflow that overwrites.
DoD 5/5, including the sweep item — see Deviations for the three files outside agent ownership.

**IMPL-3 — behavioural evaluation tier.** Root cause: every existing test proved wiring, none
proved behaviour. Four property groups: routing by inverse-description-frequency token overlap over
all 18 skill descriptions (0 omissions across 15 briefs, 0 false claims, strongest competitor at
0.377 against a 0.5 claim threshold); required evidence, where the outcome vocabularies are read
out of `finding_guard.py` **through its AST** rather than copied, and each family's documented
template is fed through `GUARD.parse_artifact`; per-invocation context cost against per-family
ceilings; and finding survival across a six-file lifecycle chain, with an inverse test proving a
dropped Scope ref is rejected rather than silently accepted. Ceilings are measured max × 1.10
rounded up, and the 10% is argued from repo history — across the last 40 `SKILL.md` commits the
median growth event is +263 B, so 10% absorbs several ordinary rounds while the structural rewrites
in that same history (+3.0 to +15.4 kB) still stop the gate and force a deliberate re-measure. DoD
6/6.

**IMPL-4 — brain-memory contract negotiation.** Root cause: the rollback boundary was drawn around
graph machinery and took the current session-contract support with it, leaving the repository
asserting v2 against a vault declaring v3. Both halves of the regression were one fix: the
validator now reads `session_contract` and `session_contract_cutover` out of the vault manifest,
validates against the declared version, and never validates a note stamped before the cutover —
which is why the seven pre-existing FAILs on *historical* notes disappeared along with the v3 one.
An unknown contract warns and skips, so a vault that moves ahead of this repository does not block
it. No new flag was needed for the fixture: the existing `--target-home` /
`BRAIN_MEMORY_TARGET_HOME` redirect already isolates the test from the user's config and vault.
Measured non-vacuity: the pre-change script against the same fixture vault produces 3 FAILs on the
historical note and silently ignores all five invalid post-cutover notes. DoD 7/7.

**IMPL-5 — `partial` is a downgrade.** Root cause: the rule enumerated outcome values instead of
the property they share. An independent verifier writing `partial` is contradicting a committed
`verified` exactly as `failed` does. `not checked` stays out on purpose and now has its own test,
because the reason is not obvious: abstaining from a check contradicts nothing, and demanding an
`IV-nn` row there would punish an honest partial-coverage report. Both directions measured:
reverting the set fails exactly the `partial` test; wrongly adding `not checked` fails exactly the
abstention test. `open_findings()` untouched. DoD 6/6.

**IMPL-6 — diff-side regression test.** Root cause: the 2214 round fixed both path sources but
tested one. The new test commits `docs/audits/przegląd raportu.md` (space + non-ASCII), commits a
mutation, and asserts against a **clean** worktree so `git status` provably cannot contribute the
path. The measured failure mode is the silent one: without `-z`, `guard_changes` returns `[]`
rather than a wrong error, because Git emits the octal-escaped quoted form, that record resolves
against no file, and the rewrite passes unnoticed. DoD 3/3.

**IMPL-7 — producers mark persistence.** Root cause: a conditional consumer-side rule with no
producer emitting the condition. One sentence added to each of `ux-review` step 4 and
`legal-review` step 6, placed directly on the sentence that creates the defect — the
ID-preservation rule for reruns — so the mark is stated where the author decides identity. DoD 3/3.

**IMPL-8 — the template must pass its own gate.** Root cause: `impl-verify` and `finding_guard`
share the `IMPL-nn` vocabulary but disagreed on who may create identity with it. The heading is now
colon-free, with a short rule below the template explaining why, so a future editor does not tidy
it back. The new template test found a **second** defect that inspection had missed: the same
template's Handoff Scope line wrapped card refs and IV IDs inside one backtick pair, a form
`GROUPED_REF` never matches, so the checker read zero exact refs and treated `IMPL-01/02` as
finding IDs. That is precisely the drift this test exists to catch, found on its first run. DoD
3/3.

## Architectural changes

One new shared reference, `references/runtime-execution.md`, loaded on demand and off the
per-invocation path. No new dependency, no persisted state, no daemon, no second state store — the
cost boundary in `references/review-lifecycle.md` was respected in full. Two new test modules
(`test_skill_behaviour.py`, `test_brain_memory_contract.py`), both stdlib-only.

Total skill payload moved 239,219 B → 239,309 B (+90 B, +0.04%) despite four skills gaining
substantial capability, because `start-impl` shed 3,613 B into the on-demand adapter. No skill is
near the 50,000 B hard cap; `design-prototype` at 38,729 B remains the single documented
over-target waiver.

## Warnings

- **A real vault data defect, surfaced but not fixed.**
  `AI/Sessions/2026-07-29-1812-claude-litro-sticky-search-pinned-card.md` is a v3 note with no
  `capture:` field. A *bare* `--session-quality` run (window = cutover) now fails on it; the old
  validator skipped it silently because it was not labelled v2. This is the user's live vault data,
  the card forbids modifying the vault, and it is outside this repository's scope — but it is now
  visible, which is the intended effect of the fix. The DoD command
  (`--since 2026-08-02-2228`) is unaffected and exits 0.
- **The evaluation tier's ceilings were measured against an in-flight tree.** Agent E measured
  per-family context cost while agents B, C and D still had uncommitted edits. All five recorded
  values matched the tree at its last check and the full suite passes at `ffdec2b`, so the numbers
  are current — but they are a snapshot and the 10% headroom is what absorbs the next ordinary
  edits.
- **`conversion-review` passes the per-file target and still reads ~100 KB per invocation** through
  its area files. That is not a regression; it is the concrete case that justifies a
  per-invocation ceiling existing at all alongside the per-file budget.
- **One test has an environment sensitivity.** IMPL-6's fixture compares an NFC-precomposed
  filename literal. On a macOS checkout with `core.precomposeunicode` forced off, the on-disk name
  would be NFD and the test would fail without the guard actually regressing. Not worth guarding
  today; recorded so a future failure is diagnosed in seconds instead of hours.

## CLAUDE.md Changes Made

- **Structure** — added `references/runtime-execution.md` to the file map.
- **Gotchas** — added four: the `### IMPL-nn:` colon rule and why only a guide may use it; the
  three downgrade outcomes and why `not checked` is excluded; the per-file budget versus
  per-invocation ceiling distinction with the `conversion-review` case; and the prohibition on
  hardcoding the vault session-contract version.
- **Current state** — version `5.2.0` → `5.3.0`. `AGENTS.md` version line updated to match and
  gained a short paragraph on runtime-neutral execution.

## Deviations from plan

- **`**Reasoning tier:**` instead of the card's `**Reasoning:**`.** Matches the vocabulary the
  guide already uses in its own cards and the `Reasoning` execution-plan column, keeping the
  template and the artifact of record consistent.
- **Three stale globs fixed outside agent ownership.** IMPL-2's DoD required no active-skill
  reference to a fixed output path to remain, and three lay in files no agent owned:
  `redo-code-review/SKILL.md:64` and `references/goal-loop.md:65` and `:98` all matched
  `*-verify-report.md`, which no longer matches a minute-stamped name — a silent lookup miss, not
  cosmetics. The orchestrator patched them during integration.
- **`brain-memory/setup/PROMPT-OTHER-MACHINE.md:64` corrected by the orchestrator.** It still said
  "dla v2" after IMPL-4 made the contract negotiated; the surrounding clause was already correct.
  One-line correction, outside every agent's ownership.
- **`references/review-lifecycle.md` gained ~1 line beyond the "one line" instruction**, to state
  that `not checked` is not a downgrade. The exclusion is the non-obvious half of the rule and is
  what a DoD item is pinned to; ~70 B on a file that ships with every invocation was judged worth
  it.
- **No merge report was produced.** The guide argued this at the time: four short explicit reports,
  and every card binds to the original `path#ID` regardless.
- No existing test was relaxed, weakened, or deleted.

## Failed / skipped cards

None. All eight cards were implemented.

## Out-of-scope findings observed

- `product-review`, `vault-review`, and `extended-code-review` write versioned reports but carry no
  preserve-across-rerun language, so they do not exhibit IMPL-7's defect today. They become
  candidates only if they ever gain it. Checked independently by two parties this round; not
  changed, per the card's edge case.
- The vault note defect above.

## Suggested Memory Updates

The cost-benefit reasoning behind the 10% ceiling headroom (argued from 40 commits of measured
growth rather than picked as a round number) is a direct application of the existing
`question-arbitrary-defaults` memory, not new information about the user.

## Follow-up
- Run `/impl-verify docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md` with
  an agent that did not implement these changes.

## Handoff
- Source: `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md`
- Scope: `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8}`
- State: `implemented`
- Evidence: `ffdec2b; 94 Python tests and 69 Node tests pass, finding_guard check --base HEAD ok, skill payload budget ok, ruff format/check and mypy clean, ./install.sh 36 links, doctor.sh --session-quality --since 2026-08-02-2228 exit 0`
- Next: `/impl-verify docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md`
