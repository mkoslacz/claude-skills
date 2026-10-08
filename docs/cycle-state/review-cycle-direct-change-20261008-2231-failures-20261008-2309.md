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

No passing-guard/failed-property event was observed reaching this run before emission. The gaps the source report records (for example the Claude-only-parameter test whose oracle is the constant it checks) are already ordinary findings `OP-01` to `OP-10` and are not relabeled here. This empty register records zero qualifying events, not missing evidence.
