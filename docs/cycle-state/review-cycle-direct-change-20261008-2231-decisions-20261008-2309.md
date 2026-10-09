# Decision register — routing binding repair continuous run

**Cycle plan:** `docs/impl-guides/review-cycle-direct-change-20261008-2231.md`
**Goal doc:** `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261008-2231.md`
**Severity floor:** medium
**Start profile:** default
**Generated:** 2026-10-08 23:09:00
**Record rules:** append-only; complete rows written when observed; an empty register is distinct from a missing file. Existing frozen evidence is not rewritten.

**Read back by the loop:** yes — run each entry's exact re-test at every round boundary; append an answer/result instead of rewriting prior entries.
**Guide-me threshold:** 1 unresolved entry; emit the concrete walkthrough when the entry is recorded and at the terminal step, continuing every piece of work that does not depend on the answer.

| # | Gate / card ref | The exact question | Conservative default held while unanswered | Re-test command | Status |
|---|---|---|---|---|---|
| D-01 | scope change, queued by `add-to-cycle` (index empty, phase `implement`, 2026-10-09 01:40 CEST) | Admit into this cycle three defects of this branch's Claude → Codex delegated route that the Litoralul cycle-2 session reported and this branch's code still carries at `7c1feb447caee12f13df97629dfacb731c20a265`: (a) the launcher record `tools/workflow_codex.py` builds has no `installed_cli`, so `round_evidence.py declare` refuses `CODEX_LAUNCHER_IDENTITY` whenever `codex` resolves to npm's `codex.js` (this host's `/usr/local/bin/codex`); (b) `run()`'s single post-exec `_rollout` binding turns a transient `CODEX_RUNTIME_DISCONNECTED` into `WRAPPER-EXIT=1` and a refused collection although `codex exec` exited 0; (c) the launcher stage's bounded waits end before a 30–40 minute Luna `max` executor finishes — as a new source report carded by a guide after this round, or leave them outside this cycle for a separate one? | Outside this cycle's target lineage and carded by nothing; this cycle's delegated waves route around (a) with the documented `PLUMBRULE_CODEX_BINARY` pin (`references/runtime-execution.md`), around (b) by re-reading the same binding without relaunching the executor, and around (c) by resuming the same Workflow run, each recorded as a deviation in the implementation report. | `python3 -c "import pathlib;t=pathlib.Path('tools/workflow_codex.py').read_text();print({'launcher_records_installed_cli':'installed_cli' in t,'rollout_retries':'for attempt in' in t.split('def _rollout',1)[1].split('\ndef ',1)[0]})"` (both `False` while the defects stand), then the `add-to-cycle` condition read again at the round boundary | open — queued; default held |
| D-02 | decision-needed card `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231.md#IMPL-7` (verification `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231-verify-report-20261009-0912.md`: `partial`) | IMPL-7's open DoD 3 and 4 need changes outside its `#### Scope` files: `tools/report_preflight.py:953` must pass `root` and `artifact_path` to `implementation_authorship.errors`, and a signed record must carry its contract identity for repositories whose history holds no contract. Admit that scope here, or move the remainder elsewhere? | IMPL-7 is parked unimplemented; round 2 repairs IMPL-3 only, and OP-09 and OP-10 stay open | `python3 -c "import pathlib;t=pathlib.Path('tools/report_preflight.py').read_text();print({'preflight_call_without_root':'implementation_authorship.errors(text, require_signer=False)' in t})"` (`True` while the gap stands: the exact call at `tools/report_preflight.py:953` passes neither `root` nor `artifact_path`) | answered 2026-10-09 — remainder moved to the follow-up defect cycle (see the answer below) |
| D-03 | decision-needed repair selection `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231.md#IMPL-3` with `#IMPL-7` (verification `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231-verify-report-20261009-0912.md`) | `round_evidence.py repair-preflight --cards IMPL-3` refuses: "implementation attempt must equal the repair selection; expected [IMPL-3, IMPL-7]". IMPL-7 is parked under D-02, so a repair of IMPL-3 alone is not admissible. Run attempt 2 with both cards (IMPL-7's writer returning blocked), or end this cycle and move IMPL-3's remainder to the follow-up cycle too? | no delivery round 2; IMPL-3 and IMPL-7 stay dirty, and OP-03, OP-04, OP-09 and OP-10 stay open | `python3 tools/round_evidence.py repair-preflight --root . --guide docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231.md --verification docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231-verify-report-20261009-0912.md --ledger <absolute live ledger path> --cards IMPL-3` (exit 1 with the refusal above while the selection rule stands) | answered 2026-10-09 — end this cycle; IMPL-3's remainder also moves to the follow-up defect cycle |

No operator gate fired at package emission. The operator's answers given before emission are recorded where they bind, not here: the execution-runtime act is `docs/impl-guides/review-cycle-direct-change-20261008-2231.md#X-01`, and the removal of the round limit is the plan's `**Budget decision:**`. Neither answers a later gate, and no finding-decision row, version bump, scope change or release act is inferred from the continuous-mode instruction.

## D-01 operator answer — 2026-10-09

Mateusz answered at about 08:25 CEST, through the session's operator question, choosing the two recommended options:

- **Scope:** a separate Review Cycle on this branch, opened right after this cycle ends. Its single source report consolidates D-01 with the toolkit defects that two sibling sessions reported and paused their cycles on: Litoralul API cycle 2 (#1–#17) and spacz_web code-review (#1–#21, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/spacz_web-code-review-v1-20261008/TOOLKIT-ISSUES.md`). This cycle stays on `OP-01`..`OP-10`, and D-01's three defects stay outside its target lineage.
- **Activation:** once that follow-up cycle reaches SUCCESS at the protected terminal owner, its result is merged into `codex/round12-toolkit-repairs` and `./install.sh` is run from the live checkout. The ban on live activation still applies to this cycle.

This answer resolves D-01's question; the default held until now (outside this cycle, routed around with recorded deviations) stays in force for this cycle.

## D-02 operator answer — 2026-10-09

Mateusz answered at about 08:55 CEST, through the session's operator question, choosing the recommended option: IMPL-7's remainder moves to the separate follow-up defect cycle already approved under D-01. That cycle's single source report carries the `tools/report_preflight.py` preflight path and the consumer contract identity as findings, and its card cites this cycle's still-open `OP-09` and `OP-10` as additional `**Source:**` refs, so the follow-up cycle closes them. Here, delivery round 2 repairs `IMPL-3` alone and `IMPL-7` stays parked. This cycle then ends after IMPL-3's verification and outcome review with `OP-09` and `OP-10` open: `BLOCKED` on this decision, with a handover to the follow-up cycle. No finding-decision row closes `OP-09` or `OP-10`.

## D-03 operator answer — 2026-10-09

Mateusz answered at about 09:10 CEST, through the session's operator question, choosing the recommended option. There is no delivery round 2. IMPL-3's remainder (binding a top-level Codex thread to the dispatching Claude session through the launcher stage's own Workflow record, plus its test over that record form) moves to the follow-up defect cycle, together with IMPL-7's remainder under D-02. That cycle's source report cites this cycle's still-open `OP-03`, `OP-04`, `OP-09` and `OP-10` as additional `**Source:**` refs. This cycle ends after a scoped outcome review of the verified subset (`OP-01`, `OP-02`, `OP-05` to `OP-08`) and the protected terminal owner: `BLOCKED` on D-02 and D-03, with a handover to the follow-up cycle.

## Closing state after D-03 — 2026-10-09

The scoped outcome review `docs/audits/outcome-review-operator-findings-20261008-2231-routing-binding-repair-20261009-1035.md` (commit `a8389114`) measured `OP-01`, `OP-02` and `OP-05` to `OP-08` `achieved`, with no EFF finding.

Read-only `round_close.py resume` over the committed history reports phase `verify dirty`, `stop_reason` none, next attempt 2 of 10, and repair selection `IMPL-3`, `IMPL-7`. The protected terminal owner (`tools/terminal_owner.py` `_subject`) derives only three kinds of state:
- a replayed stop (a stall);
- `BOUND`, when the spent rounds reach the bound with dirty cards or open targets;
- an operator gate evidenced as `consumed-measurement-authorization-v1`.

An operator decision that moves dirty work to another cycle has no supported evidence route there, so no protected terminal attestation can be minted for this state. No hand-written terminal ledger stands in for one. This cycle therefore stays at `verify dirty`; its next action is held by D-02 and D-03. Its remaining work (`IMPL-3`, `IMPL-7`; `OP-03`, `OP-04`, `OP-09`, `OP-10`) continues in the follow-up defect cycle, whose source report also records this missing terminal route as a finding.

