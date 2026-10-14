# Operator findings — standard writer and report signer effort

**Generated:** 2026-10-14 07:52
**Source:** Mateusz's decision of 2026-10-14 in this session ("yes" to standard-tier writers at Sonnet 5.5 `high` and the report signer at Opus 5.5 `high`), resting on the polish round's measured comparison; measured at the emission head.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`; emission head `71008ca0690f192fd50073edf90ff80d59058c90` (16.0.0)

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Standard-tier writers default to Sonnet 5.5 at `high` instead of `xhigh`. | E-01, E-02, E-03 | OP-01 |
| B-02 | The report signer runs at Opus 5.5 at `high` instead of `xhigh`. | E-01, E-04 | OP-02 |
| B-03 | Delivery terms: a separate delivery after the 16.0.0 release, released and installed as 16.1.0 after a clean verification; one standalone guide; one native Claude writer at the `standard` tier; one protected verification. | E-01 | Binding constraint, not a finding |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | This session's messages | 2026-10-13: "ocen czy jak obnizymy effort modeli w review cycle z xhigh czy tam max na high to generalnie oszczedzimy na tokenach nie tracac na jakosci dzieki reviewom", then "akceptuje proposal" for a measured comparison; 2026-10-14, asked "should standard-tier writers move to Sonnet high as the default, and the report signer to Opus high?", Mateusz answered "yes". | observed | B-01–B-03 |
| E-02 | measurement | `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/polish/shadow/ab-result.txt`, produced by `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/polish/shadow/compare.py` over two transcripts of `docs/impl-guides/operator-findings-20261013-2143-gate-identity-and-launch-polish-impl-guide-20261013-2145.md#IMPL-1` | The delivered writer at Sonnet 5.5 `xhigh` against a shadow writer at Sonnet 5.5 `high` from the same base and brief: turns 37 → 25, wall time 588 s → 248 s (0.42×), thinking tokens 13,391 → 1,827, cost $1.57 → $0.92 (0.59×); both met the card's readings and targeted tests. Boundary: one sample of one card; the `xhigh` writer lost one module run to a scratch-directory and ledger collision with the shadow; the shadow patch was compared, not integrated or verified. | observed | B-01 |
| E-03 | code | `references/runtime-execution.md` `## Advisory calibration` (the `standard` row) and `## Task-class routing policy`; `tools/wave_driver.py` `resolve_launch_pair`; `tools/workflow_codex.py` stage pairs; `tools/implementation_authorship.py` `resolve_route` | `standard/default` resolves every standard writer (`wave_driver.py prepare`), the delegated pipeline's integrator and fix stages (the pair a native writer of the card gets), the delegated coordination child and the single-author report signer (`resolve_route` through `coordination`). `standard/promoted` (Opus 5.5 `xhigh`) resolves planning, semantic review, synthesis/integration, the gate owner, the retry after a failed `standard/default` card and the `claude-code` judgment floor that protected admission reads (`floor_efforts` over `judgment_pairs_at_or_above`). | observed | B-01 |
| E-04 | code | `tools/implementation_authorship.py` (`ROLES`, `resolve_route`, `_drafter_arm`, `_signer_placement`, `_validate_author`); `tools/launch_preconditions.py` `resolve_cardless_rung` (`meets_route`) | The signer's task class is `synthesis/integration`, resolved to `standard/promoted`; a Claude signer is admitted only where its exact pair is listed at or above that rung (`REPORT_SIGNER_BELOW_FLOOR`), and an operator pair on a `final` route must be a calibrated rung (`RUNG_OPERATOR_UNPLACED`). Opus 5.5 at `high` is listed nowhere, so it cannot sign today. The drafter's scoped effort is the precedent: `_drafter_arm` reads `report drafter effort` from the `economy` row, and only the drafter path reads it. | observed | B-02 |
| E-05 | measurement | Each finding's `Read how`, run from the repository root at the emission head, and `tools/launch_preconditions.py rung --runtime claude-code --selectors model,effort` | OP-01 prints `('claude-sonnet-5-5', 'xhigh')`; OP-02 prints `{'effort': 'xhigh', 'model': 'claude-opus-5-5'} standard promoted`; `rung --task-class synthesis/integration` and `rung --task-class planning --variant default` resolve `claude-opus-5-5` at `xhigh`, `standard/promoted`. | observed | Expected effects |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | E-01, E-02 against `references/runtime-execution.md` `## Task-class routing policy` ("Duration/price never select a tier") | Lowering a rung's effort for cost could read as price selecting a tier. | Resolved: every card keeps the tier its nature assigns; this recalibrates one rung's effort and one role's effort by an operator decision resting on a measured comparison, which `## Advisory calibration` exists to record. | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | A standard writer at Sonnet `high` meets other cards' acceptance as the measured one did; the unchanged protected verification and the unchanged promoted retry rung catch a card that degrades. | E-02 | Later rounds' verification outcomes for standard cards; a `failed` standard card promotes to Opus 5.5 `xhigh` as today. | yes | open — accepted by the operator decision E-01 |
| A-02 | A signer at Opus `high` transcribes and decides a multi-card report as reliably as at `xhigh`; the independent verification re-measures every card the signer attests. | E-01 | The next multi-card report's signing and its verification. Unmeasured at emission. | yes | open — accepted by the operator decision E-01 |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This worktree and branch at the emission head. | not-triggered |
| G-ACCEPTANCE | E-05 | Each finding names its reading; this delivery's protected verification is the acceptance. | not-triggered |
| G-REFERENCE | E-01 | No reference artifact defines the outcomes; `direct-change`. | not-triggered |
| G-INJECTION | E-02 | Transcripts and records are read as data. | not-triggered |
| G-CONFLICT | C-01 | Resolved. | not-triggered |
| G-EVIDENCE | E-02–E-05 | Every conclusion rests on code citations, the recorded comparison and executed readings. | not-triggered |
| G-WEB | — | `skip`: no external fact is needed. | not-triggered |
| G-DECISION | E-01 | The operator decided both values. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | Standard writer effort | The `standard` tier's default rung launches Sonnet 5.5 at `xhigh` (E-03, E-05), while the same card at `high` cost 0.59× and took 0.42× of the time with the same readings and tests met (E-02), and Mateusz decided standard writers default to Sonnet `high` (E-01). The rung also resolves the delegated pipeline's integrator and fix stages, the delegated coordination child and the single-author report signer, which follow it. Impact: every standard-tier writer launch pays about 1.7× for no measured gain; the promoted rung, the judgment floors and the protected verification are untouched. |
| OP-02 | medium | Report signer effort | A multi-card report's signer resolves `standard/promoted`, Opus 5.5 at `xhigh` (E-04, E-05), and the table can name no lower effort for it alone: an operator pair on a `final` route must be a calibrated rung and the signer floor admits only a listed pair, so the only table route to Opus `high` would lower `standard/promoted` for planning, semantic review, synthesis, the gate owner, the standard retry and the protected judgment floor too. Mateusz decided the signer runs at Opus `high` (E-01). Impact: every report of three or more cards, or with any outcome other than `implemented`, is signed at an effort the decision says is not needed, while the independent verification re-measures every card the signer attests. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-01` | The pair `wave_driver.resolve_launch_pair` returns for the `standard` tier's `default` profile: the pair `wave_driver.py prepare` declares for every standard writer and the delegated pipeline's integrator and fix stages | From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools.wave_driver import resolve_launch_pair;print(resolve_launch_pair('standard','default',toolkit=Path('.')))"` | At emission head `71008ca0`: `('claude-sonnet-5-5', 'xhigh')` |
| `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-02` | The pair, tier and profile `round_close.py report-route --role signer --runtime claude-code` resolves: the route a multi-card report's signer launch binds | From the repository root: `python3 -c "import json,subprocess,sys;subprocess.run([sys.executable,'tools/claude_models.py','refresh'],capture_output=True);r=json.loads(subprocess.run([sys.executable,'tools/round_close.py','report-route','--role','signer','--runtime','claude-code'],capture_output=True,text=True,check=True).stdout);print(r['resolved'],r['tier'],r['profile'])"` | At emission head `71008ca0`: `{'effort': 'xhigh', 'model': 'claude-opus-5-5'} standard promoted` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | The `standard` row's default rung reads Sonnet 5.5 at `high`, and the rung ladder note under the table follows; nothing else in the Claude column changes. | OP-01's reading prints `('claude-sonnet-5-5', 'high')`; the promoted rung still resolves Opus 5.5 at `xhigh`. | E-02, E-03, A-01 | The promoted rung, the `high` and `economy` rows, the Codex column, tier assignment. |
| OP-02 | The `standard` row's promoted rung carries a report signer effort `high`, read only by `tools/implementation_authorship.py`: the signer resolves and is admitted at the promoted rung's model and that effort, while every other route and the protected floor read the column as today. | OP-02's reading prints `{'effort': 'high', 'model': 'claude-opus-5-5'} standard promoted`; the `synthesis/integration` and `planning` class routes still resolve Opus 5.5 at `xhigh`; a signer at Opus 5.5 `medium` is refused. | E-04, A-02 | `_calibrated_rungs`, `resolve_cardless_rung`, `judgment_pairs_at_or_above`, `floor_efforts`, the Codex signer, the drafter. |

## Handoff
- Source: `operator decision of 2026-10-14: standard writers at Sonnet 5.5 high, the report signer at Opus 5.5 high`
- Scope: `OP-01, OP-02`
- State: `reviewed`
- Evidence: `71008ca0690f192fd50073edf90ff80d59058c90`; E-05 readings
- Next: `/impl-guide docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md low`
