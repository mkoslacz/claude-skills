# Independent validation — corrected toolkit repair

**Verdict: PASS for the three authorized code/behavior scopes.** No remaining actionable defect was found in the inspected repair. This verdict is scoped to the production code and independently exercised fixtures; it is not a consumer terminal attestation or product SUCCESS.

Tested commit: `c8170aa05c96e9387d7744798c13985a366f6e6d`.
Comparison baseline: `174b506bfe7df45c4dbf3455d9af2bea0c2c1f24`.
Original candidate independently rejected: `1bd87c5ee7eb17a0d4b81443ac1ccc6c31130171`.
Validation checkout: `/Users/botmateusz/.codex/worktrees/measurement-eff-validation/claude-skills`.
Original requirements: `validation-scope.md` beside this report.

The reviewer read the production changes, relevant callers/contracts and tests independently. Writer conclusions were not substituted for evidence. The parent advanced the previously clean checkout to the exact corrected commit; the final HEAD remained that commit and `git status --short` was empty.

## Scope results

| Scope | Verdict | Evidence |
|---|---|---|
| 1: real child capture and cleanup | PASS | Public broker tests preserve distinct stdout/stderr, exact native argv and observed positive status through cleanup refusal; timeout/output-limit/interruption stay separate from cleanup failures. The independent inherited-pipe probe now retains the genuine cleanup-time exit 23 with `returncode=null`, `timed_out=true` and invalid measurement. A real SIGTERM plus failed group stop no longer calls the previous handler. Native write boundaries, snapshot-invalidity, ordinary group cleanup and peer/resource retention controls pass. |
| 2: authentic history and outcome replay | PASS | Public resume keeps historical ledger bytes, original snapshots/digests/deltas and cost 1/2; the remaining root is lawful and precedes EFF work. Draining roots reaches EFFECT_PLAN with the EFF still open. Corrupt/missing original provenance, rewritten digest, omitted or duplicate outcome, missing accounting/admission, wrong closing head, wrong EFF mapping and unaccounted current ref refuse. Cumulative subject/prior-cycle/current-cost accounting and its exact provenance now survive later root completion independently of transition-local pointers. |
| 3: evidence-bound protected BLOCKED | PASS | Public account-free native protocol fixtures produce BLOCKED with the true EFF and consumed one-measurement gate while budget remains. They refuse arbitrary stop text, changed/denied native messages, unstarted or wrong-owner/command measurement, omitted EFF, false SUCCESS, missing/contradictory semantic gate adjudication and stale accounting in context/envelope. Exact accounting and field provenance reach instruction, envelope and published terminal evidence. Existing clean SUCCESS, native recovery/substitution refusal, terminal evidence mismatch refusal and actual-stall refusal controls remain green. |

## Independently reproduced defects, now corrected

The original report remains intact at `independent-validation-1bd87c5.md`; original raw capture evidence remains in `independent-capture/` and original accounting output in `independent-accounting-binding-original.log`.

1. **Signal-handler ordering:** the original real SIGTERM probe observed a previous callback after the live child's active marker was cleared and its checkout removed. At the corrected commit the same cleanup failure records two group-cleanup attempts and **no previous-handler callback**. Broker exit remains 143; streams remain exact and the measurement remains invalid. The probe finally kills/reaps its deliberately retained child (`-15`).
2. **Cleanup-time observed status:** the original real `waitid` observation of exit 23 was lost. The corrected probe records `capture_supplied=true`, observed status 23 in broker evidence, both exact streams, timeout as the primary error and `MeasurementGroupCleanupError` with actual PGID/status diagnostic separately. Completed `returncode` remains unknown. Recovery reaps the child with 23.
3. **Accounting binding after roots drain:** the original adapter produced the same bound task after changing the pending EFF's subject and prior-cycle count to 987. The corrected adapter retains both typed values and provenance in cumulative accounting, and those inputs yield different native instruction hashes. The final output is `different_accounting_has_identical_bound_task=False`. Public terminal tests additionally refuse changed context/envelope accounting at collection and verify the persisted terminal JSON equals the bound accounting.

Final adversarial evidence is in `independent-capture-final/`. Both workspace recovery audits are clean. A separate actual `/bin/ps -axo pgid=,stat=` audit returned no rows for either fixture process group; retained result: `independent-capture-final/post-recovery-process-audit.json`.

The final probe copies preserve the original reproducers. `independent-capture-probes-final.py` only updates the output destination, passes the newly optional capture argument through its cleanup fault injection and adds assertions for the required corrected behavior. `independent-accounting-binding-final.py` passes the new cumulative accounting argument into the native instruction and checks that materially different input changes the bound task.

## Exact final commands and statuses

All commands ran from the validation checkout with the existing dependency environment. Python was `/usr/local/opt/python@3.14/bin/python3.14`, version 3.14.5; the inherited `PYTHONPATH` supplies the actual toolkit dependencies.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-measurement-eff-repair-20261002/independent-capture-probes-final.py > /Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-measurement-eff-repair-20261002/independent-capture-final.log 2>&1
```

Exit **0**; both independent real-child cleanup/signal probes satisfied their assertions. Fixture recovery occurred after each observation, never by fabricating a broker result.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-measurement-eff-repair-20261002/independent-accounting-binding-final.py /Users/botmateusz/.codex/worktrees/measurement-eff-validation/claude-skills > /Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-measurement-eff-repair-20261002/independent-accounting-binding-final.log 2>&1
```

Exit **0**; cumulative accounting is retained and materially different values change the protected task.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v tests.test_protected_measurement tests.test_round_close_outcome_resume tests.test_terminal_effect_gate tests.test_terminal_owner.TerminalOwnerTests.test_clean_closing_outcome_uses_same_real_transport_to_mint_success tests.test_terminal_owner.TerminalOwnerTests.test_native_recovery_and_substituted_dispatch_refusals tests.test_terminal_owner.TerminalOwnerTests.test_the_public_consumer_refuses_mismatched_terminal_evidence tests.test_terminal_owner.TerminalOwnerStallTests.test_a_stall_cannot_consume_closing_outcomes > /Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-measurement-eff-repair-20261002/independent-final-selected-tests.log 2>&1
```

Exit **0**; **44 tests in 634.822 seconds, OK**, with no skipped tests. This was the original final selected command, not a selective retry after failure.

`git diff --check 174b506bfe7df45c4dbf3455d9af2bea0c2c1f24..HEAD` also exited 0. Final `git rev-parse HEAD` returned the exact tested commit, and `git status --short` emitted nothing.

The final corrective diff also qualifies two toolkit recipe paths, shortens table labels, replaces prose-presence assertions with exact CLI/parsed JSON values, and updates one legacy stall test to prove its actual stall before expecting the earlier original-O(0) provenance refusal. Inspection found no weakening of historical validation or change to version/budget limits in those integration fixes.

## Limits and delivery boundary

- This reviewer did not run another full published gate. The parent owns the separate serialized gate at this same commit; this report does not infer its result from the selected tests.
- Native terminal fixtures run real account-free protocol processes with fixture model returns. They verify transport, owner/admission/task binding, refusal and artifact behavior; they do not replace an actual fresh owner's semantic adjudication of a real consumer's evidence. Production instructions explicitly require that adjudication for both permission and accounting.
- The reviewer authored only external probes/evidence/reports, never target implementation files or commits. No installation, push, release/tag, version change or deployment was performed by this reviewer.
- No Asystent measurement, sweep, check.sh, product/pin/metadata/cycle update or terminal attestation was performed. Fixture histories and records are not Asystent evidence. Original lost O6 output remains unrecoverable; no claim about its unproved cause is added.
- Shared local memory was readable; no `openclaw_memory` tool was exposed, so network availability remains unverified. Memory was not used as implementation proof and no session note was written by this subreviewer; the parent owns the one top-level record.
