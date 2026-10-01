# Observation admission, confirmed zero and historical metadata correction

## Scope and baseline

Directly authorized toolkit repair from `673158feb3928bf809853aee6f112b39ff0359b6`
(`version.txt`: 15.3.0). Implementation was isolated on `codex/observation-ledger-repair`.
The four pre-existing untracked files in the primary checkout were outside this work.
This is not a release or a new Asystent product finding.

The consumer evidence was read-only: its acceptance reconciliation/current notes, live ledger,
resume refusal and proposed diff. The original orchestration mistake omitted sixteen required
targets from O1. The toolkit admitted the row, then rejected it on resume. Appending O2 supplied
metadata but counted as another unchanged observation. At baseline, STALL after filling O1 was a
code prediction, not the recorded result of the consumer's failed resume.

## Delivered behavior

- `observe` validates target retention before writing the ledger or snapshot. The shared oracle
  rule also serves resume; completed evidence replays in memory, preserving held IVs, typed
  decision timing, preceding guide lineage and spent cost. Unrelated global findings do not
  become target scope. Malformed, duplicate and incomplete target arguments refuse.
- Observe and resume use one strict counted guard reader. Successful `open findings: 0 / N`
  with existing sources is a real empty set. A failed command, missing sources, malformed
  table, inconsistent counts, duplicate rows or impossible footer is an error.
- `correct-observation` appends one proof block inside the existing Markdown ledger. Original
  rows and snapshots remain byte-identical, including their physical iteration numbers.
  The in-memory projection corrects the missing subset and, only with separate evidence,
  excludes an adjacent metadata-only duplicate from progress accounting. No attempt is refunded,
  no verdict changes, and genuine no-progress observations still cause STALL.
- The package Goal metadata-successor route remains a cost bootstrap. It does not supersede
  observations and is not used by this repair.

The correction admits only a completely omitted subset in an unchanged open set, same guide,
no departures or entries, and an exact nonempty predecessor subset. Original commits, ledger,
raw rows, snapshots and provenance are hashed. Suppression additionally requires a direct
parent-child pair whose only changed paths are the ledger and duplicate snapshot, identical
remaining row fields, retained original provenance, and a bound original operator message
confirming no separate attempt, measurement or state change. A boolean or equal finding sets
alone is insufficient. No Git reader can prove absence of undocumented transient execution;
the operator must resolve that factual question against the retained evidence.

## Validation

The source repair is commit `26943a53422020273cd54bb4ff6cc8cb59d68e0e`. The primary checkout
was fast-forwarded on its existing `codex/round12-toolkit-repairs` branch and `./install.sh`
completed successfully there. Version 15.3.0 is unchanged. The unrelated untracked files were
preserved. There was no push, release, remote publication or deployment.

Full command streams and the original combined coverage dataset are retained under
`~/.local/share/plumbrule/delivery-evidence/toolkit-observation-repair-20261001/`.
`measurement-context.json` records the measured source hashes and interpreter dependencies;
`results.json` records all twelve published gate stages, including their original failures.

The full published local block ran once under the host gate lock: **4,531 tests across 87
modules in 780.6 seconds**. Two modules failed on integration details: the ownership table did
not yet claim the new helper/CLI route, a mechanical progress-cell fixture lacked the now-required
guide admission setup, and the skill exceeded its byte target. All production code and new
regression modules passed. The fixes changed only skill documentation and that mechanical
fixture; production code did not change after the full measurement. The affected four modules
then passed **511 tests in 44.741 seconds**:

```bash
python3 -m unittest tests.test_continuous_mode_contract tests.test_skill_payload_budget tests.test_skill_behaviour tests.test_lightweight_contract
```

This is a full measurement plus a passing affected-test recheck, not a second all-green full
suite run. The retained failing logs remain part of the evidence. All remaining published
checks passed; the payload check and final lossless check were rerun successfully after repair.

| Published check | Result |
|---|---|
| `finding_guard.py` coverage, floor 91% | 93% |
| `tools/*` coverage, floor 83% | 87% |
| `scratch_workspace.py` coverage, floor 83% | 87% |
| phase contract coverage, floor 85% | 88% |
| learning report guard coverage, floor 95% | 98% |
| Lossless lifecycle check | PASS |
| Skill payload | PASS; review-cycle 47,991 B, target 48,000 B, hard cap 50,000 B |
| Ruff formatting and lint, mypy, shellcheck | PASS |

The payload tool still warns about the existing nine-byte headroom; no target or waiver was
changed. Host execution used Python 3.14.5, markdown-it-py 4.2.0, coverage 7.15.4, Ruff 0.16.2
and mypy 2.3.0. The inherited skills-runtime `PYTHONPATH` was retained after the prescribed
clean-environment probe showed that `markdown_it` was otherwise unavailable.

Independent subagent review exercised malformed guard output, repeated observe idempotence,
uncommitted first-verifier closure and a denial that mentions the authorization IDs. Those
findings were fixed before the full measurement. This was code review and executable regression
coverage, not a fresh protected `impl-verify` delivery report.

The public regression constructs sixteen actual source findings, commits an implementation
that leaves them open, then commits a separate clean verification. Public `observe` records
16→0, public `resume` retains one spent attempt and reaches the clean verification phase, and
ordinary outcome admission succeeds. Original source bytes remain unchanged. Runtime-record
signature validation alone is a fixture, as in existing resume tests; guard, Git, CLI parsing,
finding closure and phase replay are real. This does not claim a live protected verifier run.

## Applying the procedure to the current consumer — not executed

1. Review the existing pending decision in Asystent. Keep its seven clean cards, sixteen closed
   findings, cost 1/2 and seven outstanding outcomes. This toolkit task does not approve a
   consumer correction or another acceptance sweep.
2. For suppression of O2, retain an original native user message explicitly confirming no
   separate attempt, measurement or state change between O1 and O2. It must name the ledger
   below and both full original commits:
   `f730d6bab0cf61a70cbd46d96aefe29a5c1ca049` and
   `ad627da29324f72f91ea196128ab1b6c36d5fad5`.
   The complete required message is below. Whitespace may vary; a generic approval or a denial
   mentioning the same IDs is not accepted. The correction embeds this single message and
   minimum session provenance; replay does not need the host-local transcript.

```text
Authorize observation metadata correction: docs/cycle-state/review-cycle-direct-change-20261001-1628-ledger-20261001-1637.md; original f730d6bab0cf61a70cbd46d96aefe29a5c1ca049; redundant ad627da29324f72f91ea196128ab1b6c36d5fad5. I confirm no separate implementation attempt, measurement, or state change occurred between these observations.
```

3. Use a checkout of tested toolkit repair commit `26943a53422020273cd54bb4ff6cc8cb59d68e0e`,
   with any consumer pin change separately
   authorized. Invoke the following supported writer only after that decision:

```bash
python3 <tested-toolkit-checkout>/tools/round_close.py correct-observation \
  --root /Users/botmateusz/workspaces/asystent-2 \
  --ledger /Users/botmateusz/workspaces/asystent-2/docs/cycle-state/review-cycle-direct-change-20261001-1628-ledger-20261001-1637.md \
  --guide docs/plumbrule/impl-guides/alpha-acceptance-impl-guide-20261001-1628.md \
  --verification docs/plumbrule/impl-guides/alpha-acceptance-impl-guide-20261001-1628-verify-report-20261001-2127.md \
  --iter 1 --redundant-iter 2 --confirm-no-execution \
  --native <absolute-original-native-record> --message <original-user-message-id> \
  --reason 'Restore O1 target metadata; O2 only supplied that omitted metadata, with no separate execution.'
```

4. Inspect the appended proof block, stage exactly the ledger, run its ordinary staged-role
   gate and commit it. Then call public `resume` with the same root/guide/verification/ledger.
   O1/O2/O3 and all snapshots retain their original bytes. O3 remains raw O3; only replay
   projects it to effective O2. Use `next_observation_iteration` for a later raw append.
5. Resume must preserve cost 1/2 and the clean chain. It does not perform any outcome or
   authorize the separately unresolved question about repeating a strict sweep. If original
   evidence cannot establish the metadata-only nature of O2, do not suppress it or rewrite
   history manually.

No correction, resume, sweep, source/report edit, pin update, push or deployment was performed
in `/Users/botmateusz/workspaces/asystent-2` by this task.
