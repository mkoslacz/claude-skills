# Operator decisions — correction: where and how the operator gave G-479

**Generated:** 2026-12-23 19:41:13 CET
**Source:** transcript rows `3d861b7e` and `e0417d91` of the session `sessions-review`, read by this delivery session on 2026-12-23
**Target:** `docs/audits/operator-decisions-20261223-1936-codex-close-gate.md` (committed in `c34fc29e`)

That register says that the operator answered `G-479` in the delivery session (tmux `plumbrule-p1`). That is
wrong. A committed register is not edited, so this file corrects it.

- The operator's words are "5x tak", typed in the session `sessions-review` on 2026-12-23 at 19:36:04 CET
  (row `e0417d91`, origin human). They answer a list of five items, whose first reads "plumbrule: wydać
  pierwszą część bez poprawki dla Codexa".
- In the delivery session the option "Zakończ P1 bez tego" was selected by the `sessions-review` session, a
  Claude session, on the strength of that answer. The operator did not press it.

The decision itself does not change: P1 ends without the repair for Codex. The `discharged` row for
`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09` stands, with "Confirmed by" read as above.

This file closes no finding and records no new decision.
