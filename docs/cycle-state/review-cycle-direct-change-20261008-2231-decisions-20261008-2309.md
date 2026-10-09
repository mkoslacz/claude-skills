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

No operator gate fired at package emission. The operator's answers given before emission are recorded where they bind, not here: the execution-runtime act is `docs/impl-guides/review-cycle-direct-change-20261008-2231.md#X-01`, and the removal of the round limit is the plan's `**Budget decision:**`. Neither answers a later gate, and no finding-decision row, version bump, scope change or release act is inferred from the continuous-mode instruction.
