# Implementation guide — legacy card grammar

**Toolkit version:** 16.4.0
**Source:** `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md`
**Generated:** 2026-10-20 22:40 CEST
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

The source report carries two findings and the severity filter is `low`, so both are carded. They are one mechanism — the legacy reading (OP-01) and the refusals that keep it safe (OP-02) live in the same two functions, and shipping the reading without its refusals would widen what closes a finding without the fail-closed half — so one card plans both, as `**Source:**` refs of IMPL-1. This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row.

Attempted cycles for the subject (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| A committed guide whose card grammar `_parse_cards` cannot read | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md` taught the guard the abbreviated continuation ref (`IMPL-01`, `IMPL-02`), the precedent `references/committed-artifact-repair.md` names | `verified`; a different grammar (a source ref's shape inside `**Source:**`, not the heading or the field label) — converged | 0 (converged) |
| The legacy `### IMPL-n — ` heading and `- Source:` bullet | none in this repository's guides | not attempted | 0 |

No subject reaches the non-converging gate, and no earlier cycle was paperwork-only. The card runs at `standard`: it repeats no `failed` or `partial` card and is not an architectural change (a second, narrower card grammar beside the first, inside one module). It is delegated to Codex `gpt-6-luna` at `max` under the operator's executor act `docs/audits/operator-decisions-20261020-0935-codex-delegation.md#X-03` (economy and standard).

`finding_guard.py open --root .` at `33d29ab1cfcddce851c193811f80f0937b97c227` prints `open findings: 85 / 1495` (exit 0), and `check --root . --base HEAD` prints `finding guard: ok (1495 findings, 1481 cards, 85 open); 1221 artifacts in scope, 1221 Git-visible, 0 changed since the base`. These are a baseline for the differential non-regression reading below, never a DoD target: the card holds the two outputs equal between the base guard and its own guard over the same tree, not at these counts.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md#OP-01` | `finding_guard.py open` / `check` → `analyze` → `parse_artifact` → `_parse_cards` (and the staged-blob path `_artifact_from_text` → `_parse_cards`), whose cards `_validate_scope` and the graph checks in `analyze` then read; IMPL-1, Agent 1 | OP-01 reading over the pinned consumer clone | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md#OP-02` | the same `_parse_cards` path; refusals travel on `artifact.errors`, which `analyze` prints and which make `main()` exit 1; IMPL-1, Agent 1 | OP-02 reading over fixture roots | Orchestrator integrator |

## Cards

### IMPL-1: The guard reads the legacy card grammar in a guide, and refuses it everywhere it is not exact

**Source:** `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md#OP-01`, `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — Legacy card grammar
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 5566 tests in 2587.3s across 110 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4cf8c382196da2a31089b4a8ea5d43e7307c6246` (the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1931.md`); the guide's base `33d29ab1` differs from it by the self-closing cycle's 28 cards, so the whole-tree count at the base is unmeasured here and the integration owner re-reads it. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`CARD_HEADING` (`references/finding_guard.py` line 134) admits only `### IMPL-n:` and `SOURCE_FIELD` (141) only `**Source:**`, so `_parse_cards` (1654) and `_card_source_groups` (1599) read no card from a guide written as `### IMPL-n — Title` with a `- Source: \`path#ID\`` bullet. Two committed `szallasappsource` guides are written that way (toolkit 12.0.1); with zero cards, `_validate_scope` (2624) compares their Handoff Scope against the decisions role and `open`/`check` exit 1 for the whole repository. Per `references/committed-artifact-repair.md` this is a grammar gap: the checker learns the shape, and the artifacts stay untouched. In that consumer 41 files carry the legacy heading, but 39 of them are verification or implementation reports, or Handoff-less documents, whose `### IMPL-n — ` headings are sections, not cards; in this repository 223 files carry it and none is a guide. Today a guide that mixes both grammars is read silently with the legacy card dropped.

#### Reading at guide time

`docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md#OP-01` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/litoralul-legacy/readings/legacy_card_grammar.py real` — from the repository root; creates the pinned clone under `…/litoralul-legacy/clones.noindex/` on first use, about 5 s; proxy: an error is counted by its `ERROR:` line prefix and attributed to a guide by a substring match on the guide's path, and the pairs are read from the open table's Finding and Evidence cells; negative control: `python3 -B …/legacy_card_grammar.py controls` — the 39 consumer files whose `### IMPL-n — ` headings are report or document sections → `cards-minted=0` (with the stand-in; at `33d29ab1` `cards` exits 1, so its 0 there is vacuous); positive control: `--guard /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/litoralul-legacy/readings/prototype/finding_guard.py` → `open-exit=0 errors=0 legacy-guide-errors=0 planned-by-legacy-cards=[operator-findings-20260831-1007-buildable-brands-and-account-surface-impl-guide-20260831-1055-verify-report-20260831-1810.md#IV-01<-neutral-account-IV-01-impl-guide-20260906-0010.md#IMPL-01, operator-findings-20260906-0010-production-composition.md#OP-01<-production-composition-impl-guide-20260906-0025.md#IMPL-01, operator-findings-20260906-0010-production-composition.md#OP-02<-production-composition-impl-guide-20260906-0025.md#IMPL-02]`

Value at emission: At `33d29ab1`: `open-exit=1 errors=2 legacy-guide-errors=2 planned-by-legacy-cards=[]`; after this finding: `open-exit=0 errors=0 legacy-guide-errors=0 planned-by-legacy-cards=[operator-findings-20260831-1007-buildable-brands-and-account-surface-impl-guide-20260831-1055-verify-report-20260831-1810.md#IV-01<-neutral-account-IV-01-impl-guide-20260906-0010.md#IMPL-01, operator-findings-20260906-0010-production-composition.md#OP-01<-production-composition-impl-guide-20260906-0025.md#IMPL-01, operator-findings-20260906-0010-production-composition.md#OP-02<-production-composition-impl-guide-20260906-0025.md#IMPL-02]`

`docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md#OP-02` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/litoralul-legacy/readings/legacy_card_grammar.py refusals` — from the repository root, about 5 s; proxy: an error names the card when the card ID matches as a whole word (`\bIMPL-0n\b`) anywhere in an `ERROR:` line, and the valid case's pairs are read from the open table's Finding and Evidence cells; negative control: `python3 -B …/legacy_card_grammar.py controls` — a source report carrying a `### IMPL-01 — ` section with a `- Source:` bullet, a Handoff-less document with the same section, and a current-grammar guide → `source-report-with-sections: exit=0 rows-planned-by-a-card=0; handoff-less-document: exit=0 rows-planned-by-a-card=0; current-grammar-guide: exit=0 rows-planned-by-a-card=2` (identical at `33d29ab1` and with the stand-in); positive control: `--guard /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/litoralul-legacy/readings/prototype/finding_guard.py` → `valid-legacy: exit=0 planned=[CR-01<-IMPL-01, CR-02<-IMPL-02]; mixed: exit=1 names-card=True; duplicate: exit=1 names-card=True; missing-source: exit=1 names-card=True; two-sources: exit=1 names-card=True; inexact-source: exit=1 names-card=True; contradicting-fields: exit=1 names-card=True; scope-disagrees: exit=1 names-card=True; unknown-finding: exit=1 names-card=True`

Value at emission: At `33d29ab1`: `valid-legacy: exit=1 planned=[]; mixed: exit=0 names-card=False; duplicate: exit=1 names-card=False; missing-source: exit=1 names-card=False; two-sources: exit=1 names-card=False; inexact-source: exit=1 names-card=False; contradicting-fields: exit=1 names-card=False; scope-disagrees: exit=1 names-card=False; unknown-finding: exit=1 names-card=False`; after this finding: `valid-legacy: exit=0 planned=[CR-01<-IMPL-01, CR-02<-IMPL-02]; mixed: exit=1 names-card=True; duplicate: exit=1 names-card=True; missing-source: exit=1 names-card=True; two-sources: exit=1 names-card=True; inexact-source: exit=1 names-card=True; contradicting-fields: exit=1 names-card=True; scope-disagrees: exit=1 names-card=True; unknown-finding: exit=1 names-card=True`

Both readings run `references/finding_guard.py` as a subprocess (`open`, and `cards` for the consumer control) — the production entry the consumer runs. The stand-in at `…/readings/prototype/finding_guard.py` only proves the after-values reachable; it is not the shape to copy.

#### What to do

1. In `references/finding_guard.py`, add a legacy card reading beside the current one, reached from `_parse_cards` so both `parse_artifact` and `_artifact_from_text` get it. A legacy card opens on `### IMPL-n — {title}` (the em dash; a card body ends where a current card's does, at the next `## ` or `### ` heading) and its sources come only from `- Source:` bullets inside that body. Keep `CARD_HEADING` and `SOURCE_FIELD` byte-identical: `tests/test_lightweight_contract.py` (2799, 2810) reads `GUARD.CARD_HEADING`, and `tools/round_evidence.py` (1780) calls `_parse_cards`; widen neither regex.
2. **The guard must not learn the shape for non-guide roles.** Read legacy cards only from a guide-shaped artifact, derived from its parsed shape: a `## Handoff`, and none of the shapes of another role (`## Card results`, `## Card verification`, `## Findings` rows, `## Finding decisions`, a finding projection, `## Expected effects`, a not-read recovery). Never decide it from the file name — a chained replan guide's name contains `-verify-report-` — and never from a path or a list of names: no allowlist, no exemption. Anywhere else a `### IMPL-n — ` heading stays a section and mints nothing.
3. **Refuse mixed grammar in one guide.** A guide-shaped artifact with both a `### IMPL-n:` card and a `### IMPL-n — ` heading is refused with an error naming the legacy card IDs; it never silently drops one side.
4. A legacy card's source is exactly one `- Source:` bullet whose value is exactly one backticked full `path#ID` finding ref. Refuse, naming the card: no bullet; more than one bullet; a value that is not exactly one such ref (a bare ID, an unbackticked path, several refs, the abbreviated or grouped forms); and a `**Source:**` field inside a legacy card (two contradicting source declarations). A refused card plans no finding — a refusal never doubles as the closure it refuses.
5. Duplicate legacy card IDs in one guide refuse through the existing `duplicate card headings` rule; a legacy card's source that disagrees with Handoff Scope, or names a finding that does not exist, refuses through the existing `_validate_scope` and `analyze` checks, which then name the card because the card now exists. Add no suppression: every error those checks raise for a legacy guide is printed, including any not foreseen here.
6. Write no Git call, cache, registry or state for this; the reading is pure parsing, like the rest of `_parse_cards`. No consumer artifact and no committed artifact in this repository is changed.
7. Add a test class in `tests/test_finding_guard.py` (a new `TestCase` over `_FindingGuardSupport`, declared with `gate_scope(...)` like its neighbours) covering the scenarios below with fixture text written inline; the two consumer guides' shapes are reproduced byte-faithfully in a fixture (headings, `- Source:` bullet, the `- Dependencies:` bullet that names a sibling card, the `## Implementation cards` heading of the first), never read from the consumer's path.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `references/committed-artifact-repair.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`; `references/finding_guard.py` is on no mandatory path, so no context figure moves.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `open-exit=0 errors=0 legacy-guide-errors=0 planned-by-legacy-cards=[…]` with exactly the three pairs of its after-clause at the round's result commit; if a further graph error surfaces instead, it is reported in the implementation report's deviations with its full text, never suppressed to reach the value.
- [ ] OP-02's reading prints its after-clause at the round's result commit.
- [ ] `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/litoralul-legacy/readings/legacy_card_grammar.py controls` prints `source-report-with-sections: exit=0 rows-planned-by-a-card=0; handoff-less-document: exit=0 rows-planned-by-a-card=0; current-grammar-guide: exit=0 rows-planned-by-a-card=2; litoralul-non-guide-legacy-files=39: cards-exit=0 cards-minted=0` at the round's result commit.
- [ ] Current-grammar behaviour is unchanged: `sh /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/litoralul-legacy/readings/current_grammar_diff.sh 33d29ab1cfcddce851c193811f80f0937b97c227` from the repository root prints `open-identical=True (exit 0/0) check-identical=True (exit 0/0)` at the round's result commit (it compares the base guard with the result's guard over the same tree, so no count is pinned).
- [ ] No committed artifact changes: `git diff --name-only 33d29ab1cfcddce851c193811f80f0937b97c227 -- docs/audits docs/impl-guides` lists only this round's own new lifecycle artifacts.
- [ ] The new tests pass at the round's result commit, and the valid-legacy, mixed, two-sources, inexact-source and contradicting-fields cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at `33d29ab1`).
- [ ] The `references/finding_guard.py` coverage floor (91) holds; existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A guide whose legacy cards are all exact yields one card per heading, each planning exactly the one finding its bullet names, and `open` attributes that finding to that card.
- A `- Dependencies:` bullet naming `IMPL-01` inside a legacy card plans nothing.
- A guide with one `### IMPL-01:` card and one `### IMPL-02 — ` card is refused with an error naming `IMPL-02`, and `open` exits 1.
- Two `### IMPL-01 — ` headings in one guide are refused as duplicates.
- A legacy card with no `- Source:` bullet, with two, with `- Source: CR-01 of the review`, with two refs in one bullet, or with a `**Source:**` field beside its bullet is refused naming the card, and plans no finding.
- A legacy card whose source disagrees with Handoff Scope, or names a finding its source report does not emit, is refused, and the error names the card.
- A verification report, an implementation report, a source report and a Handoff-less document carrying `### IMPL-01 — ` sections and `- Source:` bullets mint no card, and their `open`/`check` results equal the base guard's.
- A guide written only in the current grammar parses exactly as at `33d29ab1`, and so does every artifact of this repository (the differential reading).
- A committed legacy guide is never rewritten: the fix changes no byte under `docs/audits/` or `docs/impl-guides/` other than this round's own new artifacts.

#### Test scenarios
- **Unit:** `parse_artifact` over a fixture reproducing `production-composition-impl-guide-20260906-0025.md`'s shape returns cards `IMPL-01` and `IMPL-02` with sources `(…#OP-01,)` and `(…#OP-02,)` and no artifact error; over a fixture reproducing `neutral-account-IV-01-impl-guide-20260906-0010.md`'s shape returns `IMPL-01` with `(…#IV-01,)`. Against the base, both return no card.
- **Unit:** the mixed, duplicate, missing-source, two-sources, inexact-source, two-refs and contradicting-fields fixtures each return an artifact error containing the card ID and no source for the refused card; against the base, mixed returns no error and the others return no card-named error.
- **Unit:** a verification-report, implementation-report, source-report and Handoff-less fixture each carrying a `### IMPL-01 — ` section with a `- Source:` bullet return no card.
- **Integration:** `finding_guard.py open` (through `run_guard`) over a fixture root holding a source report and a valid legacy guide exits 0 and attributes both findings to the legacy cards; over the same root with the mixed guide it exits 1 and the error names `IMPL-02`; `check --base HEAD` over a committed fixture root with the valid legacy guide exits 0.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Triage notes

Not carded, and named so the absence is not read as completion: teaching `tools/round_close.py`, `progress` or `tools/wave_driver.py` the legacy grammar (not asked; those readers know a guide by `### IMPL-n:` and the consumer asked only for the guard's reading), and refusing the legacy grammar in a new, staged or untracked guide (a proposal awaiting the operator's answer in the planning notes, never planned here).

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. The `standard` agent runs through the delegated Codex pipeline on `gpt-6-luna` at `max` under the operator's executor act `docs/audits/operator-decisions-20261020-0935-codex-delegation.md#X-03` (economy and standard). `references/finding_guard.py` and `tests/test_finding_guard.py` are also files the running self-closing delivery cycle's verification reads; launch this wave only after that cycle's round is verified or on the branch the operator names, so no commit lands between that cycle's wave cut and its close.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: Legacy card grammar** — IMPL-1 — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: the card's three readings and the differential reading, plus `python3 -m unittest tests.test_finding_guard tests.test_finding_guard_2` and the nine corpus-sweep modules of the DoD. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`. No mandatory-path file changes, so no context figure is re-recorded.

## Handoff
- Source: `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md`
- Scope: `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md#{OP-01,OP-02}`
- State: `planned`
- Evidence: `uncommitted`; planned at `33d29ab1cfcddce851c193811f80f0937b97c227`, with the source read byte-for-byte from `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/litoralul-legacy/source-report.md`, which the orchestrator commits as `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md` before this guide
- Next: `/start-impl docs/impl-guides/operator-findings-20261020-2232-legacy-card-grammar-impl-guide-20261020-2240.md`
