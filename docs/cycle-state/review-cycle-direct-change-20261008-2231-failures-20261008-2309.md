# Failure register — routing binding repair continuous run

**Cycle plan:** `docs/impl-guides/review-cycle-direct-change-20261008-2231.md`
**Goal doc:** `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261008-2231.md`
**Severity floor:** medium
**Start profile:** default
**Generated:** 2026-10-08 23:09:00
**Record rules:** append-only; complete rows written when observed; an empty register is distinct from a missing file. Existing frozen evidence is not rewritten.

**Read back by the loop:** no — evidence for session-learnings only; no budget, threshold or authority is inferred from this register.

| # | Guard | Property it was meant to hold | Reading showing it silent | Artifact / commit |
|---|---|---|---|---|
| F-01 | `tests.test_wave_driver` and `tests.test_workflow_codex` (the generated-launch-script tests) inside the full gate | a Workflow launch script `tools/wave_driver.py` `render_launch_script` or `tools/workflow_codex.py` `render_workflow` generates is accepted by the Claude Code Workflow tool | the full gate at `c5707eb8` read `Ran 4835 tests in 3821.3s across 103 modules (0 failed)` while the Workflow tool refused a probe script containing `Date.now()` before any agent started ("Workflow scripts must be deterministic: Date.now()/Math.random()/new Date() are unavailable", 2026-10-08 about 23:26 CEST), and both generators emit `Date.now()` (`tools/wave_driver.py:980`, `tools/workflow_codex.py:575`; added by `c3193c79` and `bd653ac6`) | `c5707eb8246e4ab9adc01eb4bd9f5e96f9fe02db`; the wave 1 launch script prepared at `dc77397547b022ef1b984174fd788c873a8995e0` |
| F-02 | `tools/wave_driver.py close`'s `--skip STEP=REASON` declaration | a final-wave close that declares `--skip install=…` (and `--skip context=…`) omits that step | `wave_driver.py close 3 routing-a1-w3 … --final --skip "install=operator boundary: no live activation …"` exited 0 and its steps read `('context', 'ok', 0)` and `('install', 'ok', 0)` (2026-10-09 05:56 CEST): with `--final` both steps run unconditionally and the skip reason is consulted only for deferred steps; `install.sh` linked 0 skills only because every installed link resolves to another checkout | `6c5122cba66a0096108deefbe9e3df4ee1cbab76`; `<evidence>/records.noindex/routing-a1-w3/close.out` |
| F-03 | `tools/tier_honouring.py check` and the delegated wave close (`workflow_codex.close_receipts`) over a Claude Workflow pipeline | each Claude stage of a delegated pipeline runs at the effort its launch declares (launcher `claude-haiku-5-5`/`low`, integrator, reviewer and fix `claude-opus-5-5`/`xhigh`) | both delegated waves closed with exit 0 and `tier_honouring` read `agree` for the Codex executor, while every stage transcript records `"effort":"max"` (the session environment sets `CLAUDE_CODE_EFFORT_LEVEL=max`); a probe of `claude-sonnet-5-5` requested at `medium` also recorded `max`, and a headless `claude -p --effort medium` started without that variable recorded `medium` (2026-10-09 06:40 CEST) | Workflow runs `wf_edea26ae-43e` and `wf_0a96cf6b-dff` (waves 2 and 3); probe run `wf_6740a043-c20` |

No passing-guard/failed-property event was observed reaching this run before emission. The gaps the source report records (for example the Claude-only-parameter test whose oracle is the constant it checks) are already ordinary findings `OP-01` to `OP-10` and are not relabeled here. This empty register records zero qualifying events, not missing evidence.
