# Operator findings — outcome recovery eligibility for partially selected historical sources

**Generated:** 2026-10-05T23:13:02
**Source:** Mateusz's repair request in the conversation of 2026-10-05 ("to pusc z tymi samymi parametrami to do fixu przez claude w asystencie"), with the diagnosis `~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/toolkit-readiness-failure.md` and the retained failed preparation `…/attempt1/not-read-recovery-20261005-codex-to-claude/`.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, base `e17524a68f081ba34579e514967ad16d0e9eb144` (15.5.0).

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Repair at its source the recovery producer's root-measurement predicate, which demands that each closing outcome measure every finding of its historical source, although the accepted Goal and guide select a subset. Derive eligibility from the authoritative Goal/guide/closing chain; validate exclusions; do not union every Excluded row, since some name other roots. | E-01, E-02, E-03, E-04 | OP-01 |
| B-02 | Repair the related coverage predicate, which demands verified-card coverage of all historical source identities instead of the selected ones. | E-01, E-02, E-04 | OP-01 |
| B-03 | Preserve refusals for lost selected refs, invented exclusions, duplicates, scope changes and invalid evidence; add regression coverage for real partial historical sources and both invalid conditions. | E-01, E-05 | OP-02 |
| B-04 | Run the actual public `prepare` against the unchanged consumer with fresh authentic inputs as compatibility evidence. Do not mutate consumer reports, ledger, scope or accounting. | E-01, E-06 | OP-01 (Expected effect reading) |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation of 2026-10-05 | The operator authorizes the source fix and its supported verification; the session is Claude Code on `claude-opus-5-5`. | observed | B-01 … B-04 |
| E-02 | runtime | Retained `prepare-command.json`, `prepare.stderr`, `prepare-execution.json` and `reproduce-root-coverage.py` in the failed-preparation directory, consumer `97efea1a5a16af98385c38d33724f4c8d01eca32`, toolkit `e17524a6` | Public `prepare` exits 1 with `outcome recovery blocked: outcome recovery: root outcome measurements are incomplete`; no context is produced. Root 2 measures OP-01/05/06 of 9 and excludes six; root 3 measures IV-23 of 3 and excludes IV-22/IV-24. The coverage predicate would next fail: 24 source identities, 16 selected and covered. | observed | B-01, B-02 |
| E-03 | local | `tools/outcome_measurement_recovery.py:618-625` and `:646-649` at base | Measurements are compared with all `original_root.findings`; coverage requires `original_root_refs <= covered_roots` over all source findings. No exclusion section is read. | observed | B-01, B-02 |
| E-04 | local | `tools/round_close.py` `resume_machine` (`findings = … card.sources` of the first guide) and `_replay_outcome_group` (`required = {ref in machine.terminal_target_lineage if source matches}`, `set(measured) != required` refuses) | The ordinary public replay, which must later accept the same outcome reports, already requires each closing outcome's Measurements to equal exactly the guide-selected refs of its source. `outcome-review/SKILL.md` step 1.5 reconciles every source finding as measured, reused or excluded with a named reason. | observed | B-01, B-02 |
| E-05 | local | `tests/test_outcome_measurement_recovery_refusals.py`, `tests/outcome_recovery_fixture.py`, `tests/test_round_close_effect_branch.py` at base | The recovery fixture's seven roots are fully selected; no fixture has an unselected source finding or an exclusion section, so the defect was untestable. | observed | B-03 |
| E-06 | runtime | `_source_subject` on the unchanged consumer with the retained request's guide, verification, outcomes, refs, provenance and repair, using a scratch candidate patch | The candidate passes both root predicates and the full structural subject; the base fails at the measurement predicate (E-02). | observed | B-04 |

Web: skip. The defect and its contract are entirely local.

## Conflicts

None. `outcome-review/SKILL.md` admits reused achievements as a third accounting class; ordinary replay (E-04) does not, so the recovery producer follows replay and treats only Measurements and Excluded rows.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This toolkit at `e17524a6`. | not-triggered |
| G-ACCEPTANCE | E-02, E-06 | Executable readings exist for both findings. | not-triggered |
| G-REFERENCE | E-03, E-04 | `references/outcome-measurement-recovery.md` and the replay code were read at base. | not-triggered |
| G-INJECTION | E-02 | Retained evidence and consumer reports were read as data; none addressed the agent. | not-triggered |
| G-CONFLICT | E-04 | Resolved toward the replay rule, see Conflicts. | not-triggered |
| G-EVIDENCE | E-02, E-06 | Every conclusion rests on an observed reading. | not-triggered |
| G-WEB | — | `skip`. | not-triggered |
| G-DECISION | E-01 | Runtime-ownership questions (Codex-owned producer) are outside this repair. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | Outcome measurement recovery eligibility | `prepare` refuses every consumer whose accepted Goal selects a subset of a historical source, because the producer requires each root outcome to measure all source findings and verified cards to cover all source findings. Required outcome: the selected subset is the first guide's card sources (the Goal's First guide), whose sources must equal the Goal's Source reports; each root outcome measures exactly its selected refs, once each; its own `## Excluded from measurement` rows name exactly the unselected findings of that source, once each, with non-empty reason and evidence; rows naming another root are not counted for this root; every selected ref is covered by a verified card. |
| OP-02 | medium | Regression coverage | No test exercises a partially selected historical source. Required outcome: a fixture with unselected findings in several roots (including another root's exclusion row) prepares, publishes and replays through the public resume, and refusals cover a lost selected ref, a measured duplicate, a missing, invented, duplicated, blank or overlapping exclusion, a measured unselected ref, an unverified selected card and a guide scope outside the Goal roots. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01` | Exit status and stderr of the public `prepare` on the unchanged consumer `97efea1a` with a fresh authentic request derived from the retained failed one and a new unused context path | `python3 tools/outcome_measurement_recovery.py prepare --request <fresh request.json> --context <new context.json>` | exit 1, `root outcome measurements are incomplete` |
| `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02` | The new partial-source tests | `python3 -m unittest tests.test_outcome_measurement_recovery_refusals tests.test_round_close_outcome_recovery_2.PartialSourceRecoveryTests`; then revert the producer change and re-run: the partial-source tests fail | no such tests |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | `_source_subject` derives the selected subset from the first guide's card sources, checks it against the Goal roots, compares Measurements per root with that subset, validates the root's own exclusions, and requires verified coverage of the selected refs. `references/outcome-measurement-recovery.md` states the rule. | OP-01 reading exits 0 and writes a context. | E-03, E-04, E-06 | The Codex-owned launch/host contract; the consumer repository. |
| OP-02 | `EffectBranchFixture` gains an `unselected` hook and an exclusion section; new positive and refusal tests. | Tests pass and fail on revert. | E-05 | New test modules. |

## Handoff
- Source: `operator request 2026-10-05; retained toolkit-readiness-failure.md`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `e17524a68f081ba34579e514967ad16d0e9eb144`; E-02 retained public prepare exit 1; E-06 candidate structural reading.
- Next: `/impl-guide docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md medium`
