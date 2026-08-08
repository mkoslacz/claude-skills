# Outcome Review — operator-findings-20260808-2014-probe-runner-command-group

## Review moment

- **Date:** 2026-08-09 01:30:56
- **Branch:** `main`
- **Commit:** `9625bb75e1a488f041b68c1966a916baa8975402` — `docs: verify probe runner command group repair`
- **Source report:** `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-verify-report-20260809-0118.md`
- **Guide:** `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md`
- **Findings:** 1 in source — 1 measured, 0 excluded
- **Reviewer:** Codex (`outcome-review` skill; fresh independent session)
- **Toolkit version:** 7.2.0

## Closure reconciliation

| Closed finding | Card | Closure evidence |
|---|---|---|
| `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md#OP-01` | `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01` | `verified` in the closing report |

`python3 outcome-review/references/finding_guard.py open --root .` reports
`open findings: 202 / 509` and does not list the source ref. The source's only finding is therefore
closed and measurable.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md#OP-01` | achieved | The signal-during-close regression test completes its restore/process-group invariant without parsing an external `ps` output. | The fixture may write an empty `command-group`; parsing it raises `ValueError: invalid literal for int() with base 10: ''`. | At exact pre-fix commit `bedb6f458871f7c01bdbe13cb823bbf7bf1388b6`, the test errors after 0.064 s with the stated empty-file `ValueError`. On the current tree the exact command passes 10/10; each run reports one passing test and `OK`. A supplemental observation records `OBSERVED_COMMAND_PID=21305 OBSERVED_PGID=21305 VALID_POSITIVE_PGID=True`, then the same test reports `OK` after 1.065 s. | `python3 -m unittest tests.test_probe_runner.SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore` |

The source report's exact `Read how` command was run ten times in this session. The emission-side
control used the same command in an isolated local clone at the exact pre-fix commit; it reproduced
the source report's failure without touching the shared checkout. The supplemental current-tree run
wrapped `os.getpgid` only to print its input and returned value, then delegated to the real function;
the positive live PID/PGID reading and passing invariant show that success is not an empty parse path.
No value was taken from the implementation guide, implementation report, or closing report.

## Excluded from measurement

None. The source contains one finding; it is closed by a verified card and was measured.

## Findings

No `EFF-nn` finding is emitted. `OP-01` achieved its expected effect.

## Expected effects

No rows. This report emits no finding identity.

## Phase snapshot and queue accounting

| Pointer / queue | Exact value after this outcome measurement |
|---|---|
| entry projection | `none` |
| ordered root sources | [`docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`] |
| work source | `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md` |
| effect source / current effect source | `none` / `none` |
| closure guide / current guide | `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md` / `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md` |
| latest implementation report | `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md` |
| verification-chain head | `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-verify-report-20260809-0118.md` |
| outcome pending | `[]` |
| effect queue | `[]` |
| repair cards / invocation-interface cards | `[]` / `[]` |
| target open refs / target subset | `[]` / `[]` |
| source count | 1 ordered root source; 1 source finding; 1 measured; 0 excluded |
| delivery round | `0/5`; the guide is outside Review Cycle and outcome measurement consumes no round |

The closing report projected global `O(n-1)=202` after `OP-01` left its target subset. The fresh
pre-report observation reproduces `O(n-1)=202`; because this achieved outcome emits no finding, the
post-report derivation is `O(n)=202`:

- `left(n) = []`
- `entered(n) = []`
- exact target subset = `[]`

The full global set remains the 202 exact refs printed by
`python3 outcome-review/references/finding_guard.py open --root .`; none belongs to this source.

| Entering ref | Subject | Prior cycles | Current-cycle cost | Delivery round |
|---|---|---:|---:|---:|
| none | no ref entered during outcome measurement | 0 | 0 | 0/5 |

## Next step

None. The measured finding achieved its expected effect and the effect queue is empty.

## Handoff

- Source: `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`, `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-verify-report-20260809-0118.md`
- Scope: none
- State: `reviewed`
- Evidence: commit `9625bb75e1a488f041b68c1966a916baa8975402`; exact pre-fix command reproduced the empty `command-group` `ValueError`; exact current `Read how` passed 10/10; supplemental live observation returned positive PID/PGID and passed; `python3 outcome-review/references/finding_guard.py open --root .` reports 202/509 open and excludes `OP-01`; lifecycle guard and whitespace diff check pass
- Next: none
